"""BITO ulanishini tekshirish.

  python -m cora.bito_check                   # FAQAT O'QISH: ulanish, autentifikatsiya, telefon qidiruvi. Hech narsa yaratmaydi.
  python -m cora.bito_check --send-test-lead  # "[CORA TEST]" belgili 1 ta lid yaratadi (mijoz + buyurtma + vazifalar).
                                              # BITO'da qo'lda o'chirishingiz kerak — bot o'chirish huquqiga ega emas.
Natijada token/URL chop etilmaydi.
"""
from __future__ import annotations

import asyncio
import sys
from typing import List

from .bito import BitoError, BitoSink
from .config import Settings, get_settings
from .secure import redact
from .store import Store

PROBE_PHONE = "992000000001"      # mavjud bo'lmasligi kerak bo'lgan raqam (faqat qidiruv)


def _line(ok: bool, name: str, detail: str = "") -> str:
    return f"{'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else "")


async def run_check(s: Settings, send_test_lead: bool = False) -> List[str]:
    out: List[str] = []
    store = Store(":memory:")
    sink = BitoSink(s, store)
    if sink.errors:
        out += [_line(False, "Sozlamalar", e) for e in sink.errors]
        return out
    if not sink.transport:
        out.append(_line(False, "Sozlamalar", "BITO_MCP_URL va BITO_API_TOKEN to'ldirilmagan"))
        return out
    missing = [n for n, v in (("BITO_ORGANIZATION_ID", s.bito_org_id), ("BITO_RESPONSIBLE_IDS", s.bito_responsible_ids),
                              ("BITO_TASK_FOLLOWUP_TYPE_ID", s.bito_task_followup_type)) if not v]
    if missing:
        out.append(_line(False, "Sozlamalar", "yetishmaydi: " + ", ".join(missing)))
        return out
    out.append(_line(True, "Sozlamalar", "URL https, token berilgan, ID formatlari to'g'ri"))
    try:
        res = await sink.transport.call("bito_customer_get_by_phone_number", {"phone_number": PROBE_PHONE})
        out.append(_line(True, "Ulanish va autentifikatsiya", "BITO javob berdi (faqat o'qish so'rovi)"))
        out.append(_line(True, "Telefon bo'yicha qidiruv", "topildi (kutilmagan)" if sink._id_of(res) else "mijoz yo'q — to'g'ri"))
    except BitoError as e:
        out.append(_line(False, "BITO bilan aloqa", redact(str(e))))
        return out
    if send_test_lead:
        payload = {"event": "lead.reported", "conversation_id": 0, "conversation_url": None,
                   "customer": {"name": "[CORA TEST] ulanish sinovi - o'chiring", "phone": None, "city": "Dushanbe", "channel": "test", "language": "uz"},
                   "order": {"tier": "B", "score": 50, "tags": ["TEST"], "package": None, "budget_range_usd": None, "recommended_modules_names": []},
                   "audit": {"pains": [], "quotes": [], "clarify_at_demo": []}, "calendar": None}
        try:
            r = await sink.push(payload)
            out.append(_line(True, "Sinov lidi yaratildi", f"mijoz+buyurtma+{r['tasks']} vazifa. BITO'da «[CORA TEST]» ni qo'lda o'chiring"))
        except BitoError as e:
            out.append(_line(False, "Sinov lidi", redact(str(e))))
    else:
        out.append("ℹ️  Yozishni sinash uchun: python -m cora.bito_check --send-test-lead")
    return out


def main(argv: List[str]) -> int:
    lines = asyncio.run(run_check(get_settings(), "--send-test-lead" in argv))
    print("\n".join(lines))
    return 1 if any(l.startswith("❌") for l in lines) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
