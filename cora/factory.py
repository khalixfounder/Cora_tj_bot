"""Rejim tanlash: kalit bo'lsa Jarvis (Claude) + shablon zaxira; kalitsiz — shablon rejimi."""
from __future__ import annotations

from .brain import Brain
from .config import Settings
from .knowledge import AdminKB
from .store import Store
from .template_brain import TemplateBrain


def build_brain(settings: Settings, store: Store, kb: AdminKB):
    template = TemplateBrain(settings, store, kb)
    if settings.mode == "template" or (settings.mode != "llm" and not settings.anthropic_key):
        return template
    return Brain(settings, store, kb, fallback=template)
