"""Load YAML prompt templates from config/prompt_templates/."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Dict

import yaml


CONFIG_DIR = Path(os.getenv("WEKNORA_CONFIG_DIR", "config"))


@lru_cache(maxsize=1)
def _load_all() -> Dict[str, dict]:
    templates: Dict[str, dict] = {}
    tpl_dir = CONFIG_DIR / "prompt_templates"
    if not tpl_dir.is_dir():
        return templates
    for f in tpl_dir.glob("*.yaml"):
        with open(f) as fh:
            data = yaml.safe_load(fh) or {}
            for k, v in data.items():
                templates[k] = v
    return templates


class PromptTemplates:
    @staticmethod
    def get(template_id: str) -> dict | None:
        return _load_all().get(template_id)

    @staticmethod
    def get_content(template_id: str) -> str:
        t = _load_all().get(template_id)
        if t and isinstance(t, dict):
            return t.get("content", "")
        return str(t) if t else ""
