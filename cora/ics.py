"""Demo uchrashuv uchun .ics (Google Calendar / Apple / Outlook'ga bir bosishda qo'shiladi)."""
from __future__ import annotations

import datetime as dt
from typing import Optional


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def build_ics(uid: str, summary: str, start_iso: str, minutes: int = 30, description: str = "") -> Optional[str]:
    try:
        start = dt.datetime.fromisoformat(start_iso)
    except (ValueError, TypeError):
        return None
    end = start + dt.timedelta(minutes=minutes)
    f = "%Y%m%dT%H%M%S"   # "floating" (mahalliy) vaqt — Dushanbe vaqti sifatida o'qiladi
    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//CORA AI//BITO Tajikistan//EN", "BEGIN:VEVENT",
        f"UID:{uid}@cora-ai", f"DTSTAMP:{dt.datetime.utcnow().strftime(f)}Z",
        f"DTSTART;TZID=Asia/Dushanbe:{start.strftime(f)}", f"DTEND;TZID=Asia/Dushanbe:{end.strftime(f)}",
        f"SUMMARY:{_esc(summary)}", f"DESCRIPTION:{_esc(description)}",
        "BEGIN:VALARM", "TRIGGER:-PT15M", "ACTION:DISPLAY", "DESCRIPTION:Demo", "END:VALARM",
        "END:VEVENT", "END:VCALENDAR", ""])
