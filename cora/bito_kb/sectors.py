"""Soha bo'yicha tavsiya: audit sohalari (knowledge.SECTORS) → odatda kerak bo'ladigan modullar (knowledge.SECTOR_EXTRA_MODULES).

Matn modul nomlaridan (knowledge.MODULES, 4 tilda) yig'iladi — yangi soha qo'shish uchun SECTORS ga bitta qator yetadi.
"""
from __future__ import annotations

import html
from typing import Dict, List, Tuple

from ..knowledge import MODULES, SECTOR_EXTRA_MODULES
from .core import E, Entry

_TPL = {
    "uz": "{icon} <b>{name}</b>\nOdatda kerak bo'ladigan modullar: {mods}.\n{extra}\n👉 Bepul mini-auditda (/start) biznesingiz uchun aniq tavsiya beraman.",
    "ru": "{icon} <b>{name}</b>\nОбычно нужны модули: {mods}.\n{extra}\n👉 На бесплатном мини-аудите (/start) дам точную рекомендацию для вашего бизнеса.",
    "tj": "{icon} <b>{name}</b>\nОдатан ин модулҳо лозиманд: {mods}.\n{extra}\n👉 Дар аудити хурди ройгон (/start) барои тиҷорати шумо тавсияи дақиқ медиҳам.",
    "en": "{icon} <b>{name}</b>\nModules usually needed: {mods}.\n{extra}\n👉 In the free mini-audit (/start) I'll give an exact recommendation for your business.",
}

# key: (icon, (uz, ru, tj, en) nomi, (uz, ru, tj, en) muhim jihat, tetik so'zlar, "yana" tugmalari)
SECTORS: Dict[str, Tuple[str, Tuple[str, str, str, str], Tuple[str, str, str, str], str, Tuple[str, ...]]] = {
    "pharmacy": ("💊", ("Dorixona", "Аптека", "Дорухона", "Pharmacy"),
                 ("Dorixona uchun muhim: partiya va yaroqlilik muddati, brak va hisobdan chiqarish sababi, markirovka kodlari, kassa nazorati.",
                  "Для аптеки важно: партии и сроки годности, брак и причины списания, коды маркировки, контроль кассы.",
                  "Барои дорухона муҳим: партия ва мӯҳлати истифода, брак ва сабаби хориҷ аз ҳисоб, рамзҳои маркировка, назорати хазина.",
                  "Key for a pharmacy: batches and expiry dates, defects and write-off reasons, marking codes, cash control."),
                 "dorixona, apteka, dorixonam, dori, dori-darmon, аптека, аптеки, лекарства, дорухона, дорихона, дору, pharmacy, drugstore, medicines",
                 ("p_expiry", "m_warehouse", "m_pos")),
    "grocery": ("🛒", ("Oziq-ovqat do'koni / minimarket", "Продуктовый магазин / минимаркет", "Мағозаи хӯрокворӣ / минимаркет", "Grocery / minimarket"),
                ("Muhim: kassa smenalari va kassir nazorati, real vaqtdagi qoldiq, muddati o'tgan tovarni hisobdan chiqarish.",
                 "Важно: кассовые смены и контроль кассиров, остатки в реальном времени, списание просрочки.",
                 "Муҳим: мубодилаҳои хазина ва назорати хазинадор, бақия дар вақти воқеӣ, хориҷ кардани моли мӯҳлатгузашта.",
                 "Key: cash shifts and cashier control, real-time stock, writing off expired goods."),
                "oziq-ovqat do'koni, oziq-ovqat, minimarket, market, do'kon, dokon, supermarket, magazin, продуктовый магазин, продукты, минимаркет, супермаркет, магазин, "
                "мағоза, мағозаи хӯрокворӣ, хӯрокворӣ, бақолӣ, grocery, grocery store, supermarket, convenience store, shop",
                ("p_cashier", "p_stock", "m_pos")),
    "construction": ("🧱", ("Qurilish mollari", "Стройматериалы", "Молҳои сохтмонӣ", "Building materials"),
                     ("Muhim: ko'p narx turi (chakana/ulgurji), nasiya va mijozlar qarzi, filiallar orasida ko'chirish.",
                      "Важно: несколько видов цен (розница/опт), рассрочка и долги клиентов, перемещения между филиалами.",
                      "Муҳим: якчанд намуди нарх (чакана/яклухт), насия ва қарзи муштариён, интиқол байни филиалҳо.",
                      "Key: multiple price types (retail/wholesale), instalments and customer debts, transfers between branches."),
                     "qurilish mollari, qurilish materiallari, qurilish do'koni, qurilish, стройматериалы, строительные материалы, стройка, строительный магазин, "
                     "молҳои сохтмонӣ, масолеҳи сохтмонӣ, сохтмон, building materials, construction materials, hardware store, construction",
                     ("m_pricing", "p_debts", "h_transfer")),
    "clothing": ("👗", ("Kiyim-poyabzal", "Одежда и обувь", "Либос ва пойафзол", "Clothing and shoes"),
                 ("Muhim: qoldiq, narx va chegirma nazorati, keshbek bilan mijozni qaytarish.",
                  "Важно: остатки, контроль цен и скидок, возврат клиентов через кешбэк.",
                  "Муҳим: бақия, назорати нарх ва тахфиф, баргардонидани муштарӣ бо кешбэк.",
                  "Key: stock, price and discount control, bringing customers back with cashback."),
                 "kiyim, kiyim do'koni, poyabzal, kiyim-kechak, butik, одежда, обувь, магазин одежды, бутик, либос, пойафзол, мағозаи либос, "
                 "clothing, clothing store, shoes, apparel, fashion, boutique",
                 ("p_prices", "p_loyalty", "m_warehouse")),
    "distributor": ("🚚", ("Ulgurji / distribyutor", "Опт / дистрибуция", "Яклухтфурӯшӣ / дистрибутор", "Wholesale / distribution"),
                    ("Muhim: agentlar bo'yicha savdo va KPI, ombor qoldig'i, mijozlar qarzi.",
                     "Важно: продажи по агентам и KPI, складские остатки, долги клиентов.",
                     "Муҳим: фурӯш аз рӯи агентҳо ва KPI, бақияи анбор, қарзи муштариён.",
                     "Key: sales by agent and KPI, warehouse stock, customer debts."),
                    "ulgurji, ulgurji savdo, optom, distribyutor, distribyutorlik, tarqatuvchi, опт, оптовая торговля, оптовик, дистрибьютор, дистрибуция, "
                    "яклухтфурӯшӣ, савдои яклухт, дистрибутор, wholesale, wholesaler, distributor, distribution business",
                    ("p_agents", "m_distribution", "p_debts")),
    "production": ("🏭", ("Ishlab chiqarish", "Производство", "Истеҳсолот", "Production"),
                   ("Muhim: texkarta (retsept), xomashyo sarfi va tannarx, ishlab chiqarish rejasi.",
                    "Важно: техкарта (рецептура), расход сырья и себестоимость, план производства.",
                    "Муҳим: харитаи техникӣ (рецепт), масрафи ашё ва арзиши аслӣ, нақшаи истеҳсолот.",
                    "Key: tech maps (recipes), raw-material usage and cost price, production plan."),
                   "sex, zavod, fabrika, non zavodi, nonvoyxona, mebel, mebel sexi, tikuv, tikuv sexi, kolbasa, цех, завод, фабрика, пекарня, мебельный цех, швейный цех, "
                   "корхона, завод, нонвойхона, мебел, дӯзандагӣ, factory, bakery, furniture, sewing workshop, plant",
                   ("p_raw", "m_production", "p_planning")),
    "horeca": ("🍽", ("Kafe / restoran", "Кафе / ресторан", "Қаҳвахона / тарабхона", "Cafe / restaurant"),
               ("Muhim: stol bron, ochiq cheklar, mahsulot qoldig'i va kassa.",
                "Важно: бронь столов, открытые чеки, остатки продуктов и касса.",
                "Муҳим: брони миз, чекҳои кушода, бақияи маҳсулот ва хазина.",
                "Key: table booking, open tickets, ingredient stock and the till."),
               "kafe, restoran, oshxona, fastfud, choyxona, кафе, ресторан, столовая, фастфуд, кофейня, чайхана, қаҳвахона, тарабхона, ошхона, чойхона, "
               "cafe, restaurant, fast food, coffee shop, horeca, canteen",
               ("m_restaurant", "m_pos", "m_warehouse")),
    "service": ("🔧", ("Xizmat ko'rsatish", "Услуги", "Хизматрасонӣ", "Services"),
                ("Muhim: mijozlar bazasi va vazifalar (CRM), SMS eslatmalar, sarf materiallari qoldig'i.",
                 "Важно: база клиентов и задачи (CRM), SMS-напоминания, остатки расходных материалов.",
                 "Муҳим: пойгоҳи муштариён ва вазифаҳо (CRM), ёдраскунии SMS, бақияи маводи истеъмолӣ.",
                 "Key: customer base and tasks (CRM), SMS reminders, consumables stock."),
                "xizmat ko'rsatish, xizmat, avtoservis, go'zallik saloni, salon, sartaroshxona, услуги, сфера услуг, автосервис, салон красоты, салон, парикмахерская, "
                "хизматрасонӣ, хизмат, автосервис, салони ҳусн, сартарошхона, services, service business, car service, beauty salon, barbershop",
                ("m_crm", "m_marketing", "p_loyalty")),
}


def _build() -> List[Entry]:
    out: List[Entry] = []
    for key, (icon, names, extra, keys, more) in SECTORS.items():
        mods = SECTOR_EXTRA_MODULES.get(key, ["pos", "warehouse", "analytics"])
        texts = []
        for i, lang in enumerate(("uz", "ru", "tj", "en")):
            mod_names = ", ".join(html.escape(MODULES[m][lang], quote=False) for m in mods if m in MODULES)
            texts.append(_TPL[lang].format(icon=icon, name=names[i], mods=mod_names, extra=extra[i]))
        out.append(E(f"sector_{key}", "sector", keys, names, *texts, more=more))
    return out


ENTRIES = _build()
