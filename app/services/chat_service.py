"""
Chat pipeline service – the RAG/Agent core.

Mirrors internal/application/service/chat_pipeline in Go.
Handles: query rewriting, retrieval, reranking, context assembly, LLM call, streaming.
"""
from __future__ import annotations

import json
import uuid
from typing import AsyncIterator, Optional

from app.config.settings import get_settings
from app.config.prompts import PromptTemplates
from app.models.base import db
from app.models.session import Session
from app.models.message import Message
from app.services.retrieval_service import RetrievalService
from app.services.rerank_service import RerankService
from app.services.embedding_service import EmbeddingService
from app.services.model_service import ModelService
from app.services.memory_service import MemoryService
from app.utils.logger import get_logger

log = get_logger("chat_service")


class ChatService:
    def __init__(
        self,
        retrieval_service: RetrievalService,
        rerank_service: RerankService,
        embedding_service: EmbeddingService,
        model_service: ModelService,
        memory_service: MemoryService | None = None,
    ):
        self.retrieval = retrieval_service
        self.rerank = rerank_service
        self.embedding = embedding_service
        self.model = model_service
        self.memory = memory_service

    async def chat(
        self,
        session_id: str,
        user_message: str,
        tenant_id: int,
        user_id: str,
        knowledge_base_ids: list[str] | None = None,
        agent_id: str | None = None,
        model_id: str | None = None,
        stream: bool = True,
        attachments: list | None = None,
    ) -> AsyncIterator[str] | dict:
        """Execute the full RAG/Agent chat pipeline."""
        settings = get_settings()
        conv = settings.conversation

        # 1. Save user message
        msg_id = str(uuid.uuid4())
        user_msg = Message(
            id=msg_id, session_id=session_id, tenant_id=tenant_id,
            role="user", content=user_message,
            attachments=attachments or [],
        )
        db.session.add(user_msg)
        db.session.commit()

        # 2. Query rewriting (optional)
        query = user_message
        if conv.enable_rewrite:
            query = await self._rewrite_query(user_message, session_id, model_id)

        # 3. Embedding
        query_vector = await self.embedding.embed_query(query, tenant_id)

        # 4. Retrieval
        contexts = []
        if knowledge_base_ids:
            contexts = await self.retrieval.search(
                query_vector=query_vector,
                knowledge_base_ids=knowledge_base_ids,
                tenant_id=tenant_id,
                top_k=conv.embedding_top_k,
                score_threshold=conv.vector_threshold,
            )

        # 5. Reranking (optional)
        if conv.enable_rerank and contexts:
            contexts = await self.rerank.rerank(
                query=query, contexts=contexts,
                top_k=conv.rerank_top_k,
                threshold=conv.rerank_threshold,
                tenant_id=tenant_id,
            )

        # 6. Memory retrieval (optional)
        memory_context = ""
        if self.memory:
            memory_items = await self.memory.recall(tenant_id, user_id, query)
            if memory_items:
                memory_context = "\n".join(f"- {item.content}" for item in memory_items)

        # 7. Build prompt
        context_text = "\n\n".join(
            f"[Source: {c.metadata.get('source', 'unknown')}]\n{c.content}"
            for c in contexts
        )

        # 8. Chat history
        history = self._get_history(session_id, conv.max_rounds)

        # 9. LLM call
        system_prompt = self._build_system_prompt(context_text, memory_context)

        if stream:
            return self._stream_response(
                session_id, tenant_id, system_prompt, history,
                user_message, contexts, model_id,
            )
        else:
            return await self._sync_response(
                session_id, tenant_id, system_prompt, history,
                user_message, contexts, model_id,
            )

    async def _rewrite_query(self, query: str, session_id: str, model_id: str | None) -> str:
        """Rewrite user query for better retrieval."""
        tpl = PromptTemplates.get_content("default_rewrite")
        if not tpl:
            return query
        try:
            response = await self.model.complete(
                messages=[
                    {"role": "system", "content": tpl},
                    {"role": "user", "content": query},
                ],
                model_id=model_id,
            )
            return response.get("content", query)
        except Exception as e:
            log.warning(f"Query rewrite failed: {e}")
            return query

    def _get_history(self, session_id: str, max_rounds: int) -> list[dict]:
        messages = (
            db.session.query(Message)
            .filter_by(session_id=session_id)
            .order_by(Message.created_at.desc())
            .limit(max_rounds * 2)
            .all()
        )
        messages.reverse()
        return [{"role": m.role, "content": m.content} for m in messages]

    def _build_system_prompt(self, context: str, memory: str) -> str:
        tpl = PromptTemplates.get_content("default_kb") or (
            "You are a helpful assistant. Use the following context to answer questions.\n"
            "If you cannot find the answer in the context, say so.\n\n"
            "Context:\n{context}"
        )
        prompt = tpl.replace("{context}", context)
        if memory:
            prompt += f"\n\nUser preferences and memory:\n{memory}"
        return prompt

    async def _stream_response(
        self, session_id, tenant_id, system_prompt, history, user_message, contexts, model_id
    ) -> AsyncIterator[str]:
        messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": user_message}]
        full_content = ""
        async for chunk in self.model.stream(messages=messages, model_id=model_id):
            full_content += chunk
            yield f"data: {json.dumps({'content': chunk})}\n\n"

        # Save assistant message
        assistant_msg = Message(
            id=str(uuid.uuid4()), session_id=session_id, tenant_id=tenant_id,
            role="assistant", content=full_content,
            citations=[{"chunk_id": c.chunk_id, "content": c.content[:200]} for c in contexts[:5]],
        )
        db.session.add(assistant_msg)
        db.session.commit()
        yield f"data: {json.dumps({'done': True, 'message_id': assistant_msg.id})}\n\n"

    async def _sync_response(
        self, session_id, tenant_id, system_prompt, history, user_message, contexts, model_id
    ) -> dict:
        messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": user_message}]
        response = await self.model.complete(messages=messages, model_id=model_id)
        content = response.get("content", "")
        assistant_msg = Message(
            id=str(uuid.uuid4()), session_id=session_id, tenant_id=tenant_id,
            role="assistant", content=content,
            citations=[{"chunk_id": c.chunk_id, "content": c.content[:200]} for c in contexts[:5]],
        )
        db.session.add(assistant_msg)
        db.session.commit()
        return {"message_id": assistant_msg.id, "content": content, "citations": assistant_msg.citations}
