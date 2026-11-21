"""Ovozli xabar → matn (TZ 3: STT tojik/rus/o'zbek). Provayder: OpenAI Whisper (tojik ham bor).

DIQQAT: ovoz fayli tashqi xizmatga (OpenAI) yuboriladi. OPENAI_API_KEY berilmasa — funksiya o'chiq,
bot "matn yozing" deydi. Mijoz ma'lumoti sizning siyosatingizga mos ekanini tekshiring.
"""
from __future__ import annotations

import logging
from typing import Optional

import httpx

log = logging.getLogger("cora.stt")
WHISPER_LANG = {"tj": "tg", "ru": "ru", "uz": "uz", "en": "en"}


class SttError(Exception):
    pass


class Stt:
    def __init__(self, api_key: str, client: Optional[httpx.AsyncClient] = None, model: str = "whisper-1"):
        self.key, self.model = api_key, model
        self.client = client or httpx.AsyncClient(timeout=60)

    @property
    def enabled(self) -> bool:
        return bool(self.key)

    async def transcribe(self, audio: bytes, lang: Optional[str] = None, filename: str = "voice.ogg") -> str:
        if not self.enabled:
            raise SttError("STT yoqilmagan")
        data = {"model": self.model}
        if lang in WHISPER_LANG:
            data["language"] = WHISPER_LANG[lang]
        try:
            r = await self.client.post("https://api.openai.com/v1/audio/transcriptions",
                                       headers={"Authorization": f"Bearer {self.key}"}, data=data,
                                       files={"file": (filename, audio, "audio/ogg")})
        except httpx.HTTPError as e:
            raise SttError(str(e)) from e
        if r.status_code != 200:
            raise SttError(f"HTTP {r.status_code}: {r.text[:120]}")
        return (r.json().get("text") or "").strip()
