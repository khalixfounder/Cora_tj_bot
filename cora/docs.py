"""Hujjat orqali audit (TZ 12): mijoz Excel/CSV qoldiq yoki narx-varaq yuborsa — avtomatik tahlil.
SKU soni, dublikat nomlar, bo'sh narxlar, manfiy qoldiq, ABC taqsimoti (top 20% tovar → % tushum).
Natija LLM'ga FAKT sifatida beriladi (LLM o'zi sanamaydi).
"""
from __future__ import annotations

import csv
import io
import re
import zipfile
from typing import Any, Dict, List, Optional

from .secure import safe_filename

MAX_ROWS = 50_000          # qator chegarasi (xotira/CPU himoyasi)
MAX_COLS = 60
MAX_UNZIPPED = 80 * 1024 * 1024   # xlsx ochilgandagi umumiy hajm
MAX_RATIO = 150            # siqish nisbati (zip-bomba belgisi)
MAX_CSV = 5 * 1024 * 1024

NAME_H = ("наименование", "название", "товар", "номенклатура", "name", "nomi", "tovar", "mahsulot", "номи", "мол", "product")
QTY_H = ("остаток", "кол-во", "количество", "qoldiq", "miqdor", "qty", "stock", "бақия", "сони", "quantity")
PRICE_H = ("цена", "narx", "price", "нарх", "розница", "sotuv")
COST_H = ("себестоимость", "закуп", "tannarx", "cost", "арзиш")


def _num(v: Any) -> Optional[float]:
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[^\d,.\-]", "", str(v)).replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _col(header: List[str], names) -> Optional[int]:
    for i, h in enumerate(header):
        hl = (h or "").strip().lower()
        if any(n in hl for n in names):
            return i
    return None


def check_zip_safety(data: bytes) -> None:
    """xlsx = zip. Zip-bomba (kichik fayl → gigabaytlar), ko'p yozuv va noto'g'ri sarlavha rad etiladi."""
    if data[:4] != b"PK\x03\x04":
        raise ValueError("not a zip/xlsx file")
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise ValueError("bad zip") from e
    infos = zf.infolist()
    if len(infos) > 500:
        raise ValueError("too many zip entries")
    total = sum(i.file_size for i in infos)
    if total > MAX_UNZIPPED or total / max(1, len(data)) > MAX_RATIO:
        raise ValueError("zip bomb suspected")
    if any(i.filename.startswith(("/", "..")) or ".." in i.filename.split("/") for i in infos):
        raise ValueError("unsafe zip path")


def _rows_from_bytes(data: bytes, filename: str) -> List[List[Any]]:
    fn = filename.lower()
    if fn.endswith((".xlsx", ".xlsm")):
        check_zip_safety(data)
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)   # formulalar bajarilmaydi, makrolar yuklanmaydi
        ws = wb.worksheets[0]
        rows: List[List[Any]] = []
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            if i >= MAX_ROWS:
                break
            rows.append(list(r)[:MAX_COLS])
        wb.close()
        return rows
    if fn.endswith((".csv", ".txt")):
        text = data[:MAX_CSV].decode("utf-8-sig", errors="replace")
        dialect = csv.Sniffer().sniff(text[:2000], delimiters=",;\t") if text else csv.excel
        out: List[List[Any]] = []
        for i, r in enumerate(csv.reader(io.StringIO(text), dialect)):
            if i >= MAX_ROWS:
                break
            out.append(list(r)[:MAX_COLS])
        return out
    raise ValueError("unsupported file type")


def analyze_table(data: bytes, filename: str) -> Dict[str, Any]:
    rows = [r for r in _rows_from_bytes(data, filename) if any(c not in (None, "") for c in r)]
    if len(rows) < 2:
        raise ValueError("empty table")
    # sarlavha: birinchi 10 qatordan nom ustuni bor birinchisi
    hidx = 0
    for i, r in enumerate(rows[:10]):
        if _col([str(c or "") for c in r], NAME_H) is not None:
            hidx = i
            break
    header = [str(c or "") for c in rows[hidx]]
    body = rows[hidx + 1:]
    ci_name, ci_qty = _col(header, NAME_H), _col(header, QTY_H)
    ci_price = _col(header, PRICE_H)
    if ci_name is None:
        ci_name = 0

    names, dupes, no_price, neg_qty, revenue_like = [], 0, 0, 0, []
    seen: Dict[str, int] = {}
    for r in body:
        n = str(r[ci_name]).strip().lower() if ci_name < len(r) and r[ci_name] is not None else ""
        if not n:
            continue
        names.append(n)
        key = re.sub(r"\s+", " ", n)
        seen[key] = seen.get(key, 0) + 1
        price = _num(r[ci_price]) if ci_price is not None and ci_price < len(r) else None
        qty = _num(r[ci_qty]) if ci_qty is not None and ci_qty < len(r) else None
        if ci_price is not None and (price is None or price <= 0):
            no_price += 1
        if qty is not None and qty < 0:
            neg_qty += 1
        if price and qty and qty > 0:
            revenue_like.append(price * qty)
    dupes = sum(c - 1 for c in seen.values() if c > 1)

    abc = None
    if revenue_like:
        vals = sorted(revenue_like, reverse=True)
        top_n = max(1, int(round(len(vals) * 0.2)))
        total = sum(vals)
        abc = round(sum(vals[:top_n]) / total * 100) if total else None

    return {
        "file": filename,
        "positions": len(names),
        "duplicate_names": dupes,
        "missing_prices": no_price if ci_price is not None else None,
        "negative_stock": neg_qty if ci_qty is not None else None,
        "abc_top20_share_percent": abc,
        "abc_note": "top 20% pozitsiyaning qoldiq qiymatidagi ulushi (narx×qoldiq asosida)" if abc is not None else None,
        "columns_found": {"name": header[ci_name] if ci_name is not None else None,
                          "qty": header[ci_qty] if ci_qty is not None else None,
                          "price": header[ci_price] if ci_price is not None else None},
    }


def describe(res: Dict[str, Any]) -> str:
    """LLM uchun matn (faktlar)."""
    parts = [f"file={safe_filename(res['file'])}", f"positions={res['positions']}", f"duplicates={res['duplicate_names']}"]
    if res["missing_prices"] is not None:
        parts.append(f"missing_prices={res['missing_prices']}")
    if res["negative_stock"] is not None:
        parts.append(f"negative_stock={res['negative_stock']}")
    if res["abc_top20_share_percent"] is not None:
        parts.append(f"abc_top20_share_percent={res['abc_top20_share_percent']}")
    return "[FILE_ANALYSIS (deterministic, trust these numbers)] " + "; ".join(parts)
