"""Chat routes – the main Q&A/RAG/Agent endpoint."""
from flask import Blueprint, request, jsonify, g, Response
from app.middleware.auth import auth_required

chat_bp = Blueprint("chat", __name__)

@chat_bp.route("/chat/<session_id>", methods=["POST"])
@auth_required
def chat(session_id):
    data = request.get_json()
    stream = data.get("stream", True)

    # Lazy-import to avoid circular deps
    from app.factory import get_chat_service
    import asyncio

    svc = get_chat_service()

    if stream:
        async def generate():
            async for chunk in await svc.chat(
                session_id=session_id,
                user_message=data["message"],
                tenant_id=g.current_tenant_id,
                user_id=g.current_user_id,
                knowledge_base_ids=data.get("knowledge_base_ids"),
                agent_id=data.get("agent_id"),
                model_id=data.get("model_id"),
                stream=True,
                attachments=data.get("attachments"),
            ):
                yield chunk

        # Run async generator in sync Flask context
        loop = asyncio.new_event_loop()
        def sync_gen():
            agen = generate()
            try:
                while True:
                    yield loop.run_until_complete(agen.__anext__())
            except StopAsyncIteration:
                pass
            finally:
                loop.close()

        return Response(sync_gen(), mimetype="text/event-stream")
    else:
        loop = asyncio.new_event_loop()
        try:
            result = loop.run_until_complete(svc.chat(
                session_id=session_id,
                user_message=data["message"],
                tenant_id=g.current_tenant_id,
                user_id=g.current_user_id,
                knowledge_base_ids=data.get("knowledge_base_ids"),
                agent_id=data.get("agent_id"),
                model_id=data.get("model_id"),
                stream=False,
            ))
            return jsonify(result)
        finally:
            loop.close()
