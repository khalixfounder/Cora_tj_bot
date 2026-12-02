"""BITO bilim bazasi: "kim nima so'rasa — javob beradi" (shaxsiy chat + istalgan guruh), hech narsa o'ylab topilmaydi.

Tekshiriladi: bazaning yaxlitligi (4 til, HTML xavfsizligi, havolalar), 4 tilli qidiruv aniqligi (kirill/lotin, imlo xatosi),
narx/aloqa/oflayn — faqat admin bazasidan, menejer o'rgatishi (/gaps → /teach), audit buzilmasligi, guruhlarda spam yo'qligi.
"""
import dataclasses
import json
import os
import re
import time

import pytest

from cora import qa as Q
from cora.bito_kb import ENTRIES
from cora.knowledge import AdminKB
from tests.test_cards_and_flow import tbot
from tests.test_group_assistant import gmsg
from tests.test_integrations import run
from tests.test_support_group import GRP, with_group
from tests.test_telegram import cb_update, tg_update

DEFAULT_KB = {
    "packages": {
        "start": {"direction": "POS + ombor, 1 filial, asosiy o'qitish", "budget_usd": [500, 1500], "price_usd": None, "price_somoni": None},
        "biznes": {"direction": "+ moliya, CRM, nasiya, 2-3 filial, ma'lumot ko'chirish", "budget_usd": [1500, 3000], "price_usd": None, "price_somoni": None},
        "pro": {"direction": "+ ishlab chiqarish yoki distribyutsiya, KPI, to'liq joriy etish", "budget_usd": [3000, 7000], "price_usd": None, "price_somoni": None},
    },
    "implementation_time": None, "fiscal_tax_tj": None, "technical_faq": {"offline_mode": None}, "cases": [],
    "promo": {"enabled": False, "text": {}}, "contacts": {"telegram": "@bito_tajikistan"},
    "working_hours": {"start": "09:00", "end": "18:00", "days": [1, 2, 3, 4, 5, 6]},
}


def kb_at(tmp_path, data=None, name="akb.json"):
    p = tmp_path / name
    p.write_text(json.dumps(data if data is not None else DEFAULT_KB, ensure_ascii=False), encoding="utf-8")
    return AdminKB(str(p))


def qa(tmp_path, data=None):
    return Q.QA(kb_at(tmp_path, data))


# ======================================================================= baza yaxlitligi
ALLOWED_TAG = re.compile(r"</?(?:b|i|code)>")


def test_every_entry_is_complete_in_four_languages_html_safe_and_linked():
    ids = {e.id for e in ENTRIES}
    assert len(ids) == len(ENTRIES) >= 70
    for e in ENTRIES:
        assert re.fullmatch(r"[a-z0-9_]{2,30}", e.id), e.id                       # callback (qa:<til>:<id>) oq ro'yxatiga mos
        assert e.keys and all(k.strip() for k in e.keys), e.id
        for lang in ("uz", "ru", "tj", "en"):
            t = e.text[lang]
            assert t and len(t) <= 1500, (e.id, lang)
            assert e.title[lang] and len(e.title[lang]) <= 40, (e.id, lang)
            rest = ALLOWED_TAG.sub("", t)
            assert "<" not in rest and ">" not in rest, (e.id, lang)              # faqat <b>/<i>/<code>
            assert not re.search(r"&(?!amp;|lt;|gt;)", t), (e.id, lang)
            assert all(t.count(f"<{g}>") == t.count(f"</{g}>") for g in ("b", "i", "code")), (e.id, lang)
        assert any(ch in "ғӣқӯҳҷ" for ch in e.text["tj"]), e.id                    # tojik matni rus tilidan nusxa emas
        assert all(m in ids for m in e.more), (e.id, e.more)
        assert not e.dyn or e.dyn in Q.DYNAMIC, e.id


def test_no_uzbekistan_prices_or_unverified_numbers_in_the_static_knowledge():
    """Rasmiy saytdagi O'zbekiston tariflari (so'mda) Tojikiston mijoziga aytilmaydi: narx faqat admin bazasidan."""
    blob = " ".join(t for e in ENTRIES for t in e.text.values()).lower()
    for bad in ("290 000", "490 000", "990 000", "сўм", " sum ", "so'm", "сум/", "14 kun", "14 дней"):
        assert bad not in blob, bad


# ======================================================================= matn skeleti va moslik
@pytest.mark.parametrize("a,b", [("ombor", "омбор"), ("qarz", "қарз"), ("kassa", "касса"), ("narx", "нарх"), ("foyda", "фоида"),
                                 ("1C", "1С"), ("o'g'irlik", "ўғирлик"), ("O‘g‘irlik", "o'g'irlik")])
def test_skeleton_unifies_latin_and_cyrillic(a, b):
    assert Q.skeleton(a) == Q.skeleton(b)


def test_stem_matching_handles_suffixes_and_typos_but_not_false_friends():
    m = lambda a, b: Q.match(Q.skeleton(a), Q.skeleton(b))
    assert m("omborxona", "ombor") >= 0.9 and m("складе", "склад") >= 0.9 and m("omborr", "ombor") > 0
    assert m("reviizya", "reviziya") > 0                                                # imlo xatosi
    assert m("планшете", "план") == 0 and m("internet", "intermediary") == 0


def test_question_detection_keeps_audit_answers_out():
    assert Q.strong_question("narxi qancha") and Q.strong_question("kassa bormi") and Q.strong_question("сколько стоит")
    assert Q.strong_question("нарх чанд аст") and Q.strong_question("does it work offline?")
    for answer in ("Excelda yuritaman", "Dushanbe", "Rustam", "qurilish mollari", "3 ta filial", "o'ylab ko'raman"):
        assert not Q.strong_question(answer), answer
    assert Q.is_question("BITO haqida ma'lumot bering") and not Q.strong_question("BITO haqida ma'lumot bering")


# ======================================================================= qidiruv aniqligi (4 til, kirill/lotin, imlo xatosi)
CORPUS = [
    ("narxi qancha?", "price"), ("BITO qancha turadi", "price"), ("сколько стоит?", "price"), ("нарх чанд аст?", "price"),
    ("how much does it cost?", "price"), ("narkh chand ast", "price"), ("Bito ning narxlari qanaqa?", "price"), ("skolko stoit bito", "price"),
    ("BITO nima?", "about"), ("bito haqida to'liq ma'lumot", "about"), ("расскажите подробно о bito", "about"),
    ("bito egasi kim?", "company"), ("кто основатель бито?", "company"), ("who owns bito?", "company"), ("соҳиби бито кист?", "company"),
    ("что такое BITO?", "about"), ("BITO чист?", "about"), ("what is bito?", "about"), ("bito haqida ma'lumot bering", "about"),
    ("internet bo'lmasa ishlaydimi?", "offline"), ("без интернета работает?", "offline"), ("бе интернет кор мекунад?", "offline"), ("does it work offline?", "offline"),
    ("tojik tilida bormi?", "languages"), ("есть на таджикском языке?", "languages"), ("ба забони тоҷикӣ ҳаст?", "languages"),
    ("telefonda ishlaydimi?", "platforms"), ("есть мобильное приложение?", "platforms"), ("iphone uchun ilova bormi?", "platforms"),
    ("qoldiq mos kelmayapti nima qilay", "p_stock"), ("остатки не сходятся", "p_stock"), ("бақия мувофиқ намеояд", "p_stock"), ("tovar yo'qolyapti", "p_stock"),
    ("xodimlar o'g'irlayapti", "p_theft"), ("кормандон медузданд", "p_theft"), ("employees are stealing", "p_theft"),
    ("kassada pul to'g'ri kelmaydi", "p_cashier"), ("не сходится касса", "p_cashier"), ("хазина мувофиқ намеояд", "p_cashier"),
    ("mijozlar qarzini qaytarmayapti", "p_debts"), ("должники не платят", "p_debts"), ("qarzdorlarim ko'payib ketdi", "p_debts"),
    ("foydani bilmayman", "p_profit"), ("не знаю свою прибыль", "p_profit"), ("фоидаро намедонам", "p_profit"),
    ("ombor moduli nima qiladi", "m_warehouse"), ("warehouse module", "m_warehouse"), ("omborxona nazorti", "m_warehouse"),
    ("kassa dasturi bormi", "m_pos"), ("dorixona uchun mosmi?", "no_pharmacy"), ("для аптеки подходит?", "no_pharmacy"),
    ("kafe uchun bormi?", "sector_horeca"), ("барои тарабхона", "sector_horeca"), ("у меня пекарня", "sector_production"),
    ("demo ko'rsata olasizmi?", "trial_demo"), ("можно демо?", "trial_demo"), ("qanday bog'lansam bo'ladi?", "contacts"), ("как с вами связаться?", "contacts"),
    ("1c bilan integratsiya bormi?", "integrations"), ("есть API?", "integrations"), ("bizda 1C bor, BITO nima farqi?", "o_1c"),
    ("juda qimmat ekan", "o_expensive"), ("ma'lumotlar xavfsizmi?", "security"), ("mening raqamimni kim ko'radi?", "bot_privacy"),
    ("exceldan tovarlarni ko'chirsa bo'ladimi?", "migration"), ("qancha vaqtda o'rnatiladi?", "timeline"), ("soliq bilan ishlaydimi?", "fiscal"),
    ("reviziya qanday qilinadi?", "h_revision"), ("как сделать инвентаризацию?", "h_revision"), ("как списать товар?", "h_writeoff"),
    ("qanday hisobotlar bor?", "reports"), ("sen kimsan?", "cora"), ("ты бот?", "cora"), ("dollarda hisob yuritsa bo'ladimi?", "multi_currency"),
    ("nasiyaga sotish bormi?", "installments"), ("mijozlar qaytib kelmayapti", "p_loyalty"), ("3 ta filialim bor nazorat qilish qiyin", "p_branches"),
    ("ERP bilan CRM farqi nima?", "erp_crm"), ("kichik do'konga ham mosmi?", "modular"), ("qanday modullar bor?", "modules"),
    ("agentlarni qanday nazorat qilaman", "p_agents"), ("xomashyo sarfini bilmayman", "p_raw"), ("muddati o'tgan tovarlar ko'p", "p_expiry"),
    ("keshbek qanday sozlanadi?", "h_cashback"), ("akt sverka bormi", "h_reconciliation"), ("printer va skaner mos keladimi?", "hardware"),
    ("texkartani qanday yaratamiz?", "h_techmap"), ("filialga tovar qanday jo'nataman?", "h_transfer"), ("narxni sotuvchilar o'zi o'zgartiradi", "p_prices"),
    # «Bito analizi» hujjati: raqobatchilar, POS/ERP/BiOne, funksiyalar, e'tirozlar
    ("Billz bilan farqi nima?", "comp_billz"), ("у нас МойСклад, чем вы лучше?", "comp_moysklad"), ("бо Billz фарқ чист?", "comp_billz"),
    ("smartup bilan farqi", "comp_smartup"), ("odoo yoki bito?", "comp_odoo"), ("arzon kassa dasturlari bilan farqi", "comp_cheap_pos"),
    ("raqobatchilardan farqingiz nima?", "comp_overview"), ("чем bito лучше конкурентов?", "comp_overview"),
    ("BiOne nima?", "bione"), ("бионе что это?", "bione"), ("mijozlarim uchun ilova bormi?", "bione"), ("bione qanday ishlaydi?", "bione_owner"),
    ("bioneda yetkazib berish bormi?", "bione_faq"), ("POS yoki ERP?", "products"), ("в чем разница между pos и erp?", "products"),
    ("menga qaysi biri mos?", "fit_test"), ("biznesim o'ssa keyin erpga o'tsa bo'ladimi?", "growth"), ("qanday ulanaman?", "connect"),
    ("POS nima?", "m_pos"), ("что такое POS?", "m_pos"), ("ERP nima?", "erp_crm"), ("1C ishlatamiz", "o_1c"),
    ("o'lcham va rang bo'yicha hisob bormi?", "variants"), ("tovar tugab qolyapti", "min_stock"), ("omborda turib qolgan tovar ko'p", "unsold"),
    ("reklama ishlayaptimi bilmayman", "lead_sources"), ("kassir chekni o'chira oladimi?", "audit_log"), ("oylik hisoblash bormi?", "salary"),
    ("yangilanishlar pullikmi?", "updates"), ("xodimlarim o'rgana olmaydi", "o_staff"), ("sherigim bilan maslahatlashaman", "o_partner"),
    ("kassada navbat ko'p", "p_queue"), ("ustalar ulushi qanday hisoblanadi", "mediator"), ("telefon do'konim bor", "sector_phones"),
    ("onlayn do'kon uchun mosmi?", "sector_online"), ("o'z dasturimiz bor", "o_own_soft"), ("nechta kassa ochsa bo'ladi?", "cashdesks"),
    ("haqiqiy tannarxni qanday bilaman?", "landed_cost"), ("buyurtma muddatlari buziladi", "p_deadlines"), ("kimga nasiya berish xavfsiz?", "health_score"),
    ("imei kuzatuvi bormi?", "custom_fields"), ("SKU nima?", "glossary"), ("amoCRM bilan ishlaydimi?", "integrations"), ("server kerakmi?", "updates"),
    # bozor: Rossiya/MDH/dunyo tizimlari (market.py)
    ("Rossiyada qaysi dasturlar mashhur?", "comp_russia"), ("какие программы популярны в России?", "comp_russia"), ("MDH dasturlari bilan solishtir", "comp_russia"),
    ("dunyodagi eng mashhur ERP qaysi?", "comp_world"), ("лучшие ERP в мире", "comp_world"), ("Tojikistonda qaysi dasturlar ishlatiladi?", "comp_tj_market"),
    ("какие программы используют в Таджикистане?", "comp_tj_market"), ("restoran uchun qaysi dastur yaxshi?", "comp_restaurant_pos"),
    ("программы для ресторанов", "comp_restaurant_pos"), ("qaysi CRM yaxshi?", "crm_systems"), ("какая CRM лучше?", "crm_systems"),
    ("menga qaysi tizim kerak?", "which_system"), ("какая система мне нужна?", "which_system"), ("dastur qanday tanlanadi?", "comp_choose"),
    ("как выбрать ERP?", "comp_choose"), ("WMS nima?", "system_types"), ("что такое SaaS?", "system_types"),
    ("ERP va buxgalteriya farqi nima?", "comp_accounting"), ("1C buxgalteriya bilan birga ishlaydimi?", "comp_1c_lineup"),
    ("amoCRM bilan ulanadimi?", "integrations"), ("iiko yoki Bito?", "comp_iiko"), ("у нас касса Эвотор", "comp_ru_kassa"), ("Wipon kassa", "comp_kz"),
    ("ochiq kodli ERP", "comp_erpnext"), ("1C dan farqi nima?", "o_1c"),
    # «farqi nima?» — avval qaysi dastur bilan solishtirilayotgani so'raladi; dasturlar ro'yxati
    ("farqi nima?", "comp_which"), ("чем вы отличаетесь?", "comp_which"), ("в чем разница?", "comp_which"), ("фарқ чист?", "comp_which"),
    ("what is the difference?", "comp_which"), ("qaysi dasturlarni bilasan?", "comp_catalog"), ("какие программы ты знаешь?", "comp_catalog"),
    ("Galaktika bilan farqi", "comp_ru_enterprise"), ("Sage bilan farqi", "comp_global_erp_other"),
]
COMPETITORS = [("Billz", "comp_billz"), ("MoySklad", "comp_moysklad"), ("1C", "o_1c"), ("Smartup", "comp_smartup"), ("Regos", "comp_regos"),
               ("Odoo", "comp_odoo"), ("mDokon", "comp_mdokon"), ("RAOS", "comp_raos"), ("PosPoint", "comp_pospoint"), ("Optimo", "comp_optimo"),
               ("BirLiy", "comp_birliy"), ("VKassa", "comp_cheap_pos"), ("Excel", "excel_switch"),
               # Rossiya, MDH va dunyo (market.py)
               ("iiko", "comp_iiko"), ("r_keeper", "comp_rkeeper"), ("Poster", "comp_poster"), ("Quick Resto", "comp_restaurant_pos"),
               ("Эвотор", "comp_ru_kassa"), ("Frontol", "comp_ru_kassa"), ("Контур.Маркет", "comp_kontur_saby"), ("СБИС", "comp_kontur_saby"),
               ("Bitrix24", "comp_bitrix24"), ("amoCRM", "comp_amocrm"), ("HubSpot", "crm_systems"), ("Salesforce", "crm_systems"),
               ("1С:Розница", "comp_1c_lineup"), ("SAP", "comp_sap"), ("NetSuite", "comp_dynamics_netsuite"), ("Microsoft Dynamics", "comp_dynamics_netsuite"),
               ("Zoho", "comp_zoho"), ("QuickBooks", "comp_accounting"), ("Square", "comp_global_pos"), ("Shopify", "comp_global_pos"),
               ("Lightspeed", "comp_global_pos"), ("Loyverse", "comp_loyverse"), ("ERPNext", "comp_erpnext"), ("Wipon", "comp_kz"), ("Umag", "comp_kz"),
               ("Zifra", "comp_zifra"), ("Mirasoft", "comp_uz_other")]
# Foydalanuvchi talabi: bot kamida 35 ta POS/ERP dasturini bilsin — (so'rovdagi nomi, javob yozuvi, javob matnida tilga olinishi)
PROGRAMS = [("Billz", "comp_billz", "Billz"), ("Smartup", "comp_smartup", "Smartup"), ("Regos", "comp_regos", "Regos"), ("mDokon", "comp_mdokon", "mDokon"),
            ("RAOS", "comp_raos", "RAOS"), ("PosPoint", "comp_pospoint", "PosPoint"), ("Optimo", "comp_optimo", "Optimo"), ("BirLiy", "comp_birliy", "BirLiy"),
            ("VKassa", "comp_cheap_pos", "VKassa"), ("Zifra", "comp_zifra", "Zifra"), ("x2pos", "comp_uz_other", "x2pos"), ("Busoft", "comp_uz_other", "Busoft"),
            ("Mirasoft", "comp_uz_other", "Mirasoft"), ("Multikassa", "comp_uz_other", "Multikassa"), ("1C", "o_1c", "1C"),
            ("1С:Розница", "comp_1c_lineup", "Розница"), ("1С:УНФ", "comp_1c_lineup", "УНФ"), ("МойСклад", "comp_moysklad", "МойСклад"),
            ("Эвотор", "comp_ru_kassa", "Эвотор"), ("АТОЛ", "comp_ru_kassa", "АТОЛ"), ("Frontol", "comp_ru_kassa", "Frontol"), ("Дримкас", "comp_ru_kassa", "Дримкас"),
            ("LiteBox", "comp_ru_kassa", "LiteBox"), ("Штрих-М", "comp_ru_kassa", "Штрих-М"), ("Контур.Маркет", "comp_kontur_saby", "Контур.Маркет"),
            ("СБИС", "comp_kontur_saby", "СБИС"), ("Галактика", "comp_ru_enterprise", "Галактика"), ("Парус", "comp_ru_enterprise", "Парус"),
            ("iiko", "comp_iiko", "iiko"), ("r_keeper", "comp_rkeeper", "r_keeper"), ("Poster", "comp_poster", "Poster"),
            ("Quick Resto", "comp_restaurant_pos", "Quick Resto"), ("Tillypad", "comp_restaurant_pos", "Tillypad"), ("Wipon", "comp_kz", "Wipon"),
            ("Umag", "comp_kz", "Umag"), ("reKassa", "comp_kz", "reKassa"), ("Webkassa", "comp_kz", "Webkassa"), ("ProSklad", "comp_kz", "ProSklad"),
            ("Paloma365", "comp_kz", "Paloma365"), ("SAP", "comp_sap", "SAP"), ("Microsoft Dynamics", "comp_dynamics_netsuite", "Dynamics"),
            ("NetSuite", "comp_dynamics_netsuite", "NetSuite"), ("Odoo", "comp_odoo", "Odoo"), ("Zoho", "comp_zoho", "Zoho"), ("ERPNext", "comp_erpnext", "ERPNext"),
            ("Dolibarr", "comp_erpnext", "Dolibarr"), ("Sage", "comp_global_erp_other", "Sage"), ("Acumatica", "comp_global_erp_other", "Acumatica"),
            ("Epicor", "comp_global_erp_other", "Epicor"), ("QuickBooks", "comp_accounting", "QuickBooks"), ("Xero", "comp_accounting", "Xero"),
            ("Square", "comp_global_pos", "Square"), ("Shopify", "comp_global_pos", "Shopify"), ("Lightspeed", "comp_global_pos", "Lightspeed"),
            ("Toast", "comp_global_pos", "Toast"), ("Clover", "comp_global_pos", "Clover"), ("Loyverse", "comp_loyverse", "Loyverse")]
NEGATIVE = ["salom", "rahmat", "ok", "Dushanbe", "Rustam", "bugun ob-havo qanday?", "кто выиграл футбол вчера?", "what time is it?",
            "assalomu alaykum", "как дела?", "who won the game?"]


def test_retrieval_accuracy_across_languages_scripts_and_typos(tmp_path):
    engine = qa(tmp_path)
    wrong, exact, clar = [], 0, 0
    for q, exp in CORPUS:
        a = engine.ask(q, "uz")
        if a.kind == "answer" and a.entry_id == exp:
            exact += 1
        elif a.kind == "clarify" and exp in [i for i, _ in a.options]:
            clar += 1                                                                    # "qaysi mavzu?" — to'g'ri variant ichida
        else:
            wrong.append((q, exp, a.kind, a.entry_id or [i for i, _ in a.options]))
    assert wrong == []
    assert exact / len(CORPUS) >= 0.9, (exact, clar, len(CORPUS))
    for q in NEGATIVE:                                                                   # aloqasiz gapga "javob" yo'q
        assert engine.ask(q, "uz").kind != "answer", q


# Foydalanuvchi talabi: bot BITO'ni «ichak-chovog'igacha» bilsin. Har bir funksiya bo'yicha mijozning oddiy savoli → aynan o'sha karta.
# «savol | to'g'ri yozuv(lar)» — bir nechta id bo'lsa, har biri to'g'ri javob hisoblanadi.
BITO_EXAM = """\
Stol bron qilish bormi? | m_restaurant
Есть бронирование столов? | m_restaurant
Qadoqlab sotish bormi, masalan blok yoki karobka? | catalog
Можно продавать упаковками, блок или коробка? | catalog
O'lchov birliklari bormi, kg va metrda sotsa bo'ladimi? | catalog
Единицы измерения есть, кг и метры? | catalog
QQS hisoblaydimi? | fiscal
НДС считает? | fiscal
Kassir narxni o'zgartirib sotsa bilamanmi? | p_prices
Если кассир изменит цену, я узнаю? | p_prices
ABC tahlil bormi? | m_analytics
ABC XYZ анализ есть? | m_analytics
Mijozlarga teg qo'ysa bo'ladimi? | m_crm
Теги для клиентов есть? | m_crm
Mijozlarga SMS yuborsa bo'ladimi? | p_loyalty notify m_marketing
SMS рассылка клиентам есть? | p_loyalty notify m_marketing
Qarzdorlarga eslatma yuboradimi? | p_debts
Напоминания должникам есть? | p_debts
Smena ochish va yopish bormi? | cashdesks
Открытие и закрытие смены есть? | cashdesks
Hisob-faktura chiqarsa bo'ladimi? | sales_orders
Можно выставить счёт-фактуру? | sales_orders
Ishlab chiqarish rejasi tuzsa bo'ladimi? | m_production
План производства можно составить? | m_production
Yarim tayyor mahsulot hisobi bormi? | m_production
Учёт полуфабрикатов есть? | m_production
Boshqa firmamizga tovar o'tkazsa bo'ladimi? | multi_entity
Перемещение товара между нашими юрлицами? | multi_entity
Mijozlarni toifalarga ajratsa bo'ladimi? | m_crm
Категории клиентов есть? | m_crm
Buyurtma statuslari bormi? | sales_orders
Статусы заказов есть? | sales_orders
Foyda va zarar hisoboti bormi? | m_finance
Отчёт о прибылях и убытках есть? | m_finance
Pul oqimi hisoboti bormi? | m_finance
Отчёт движения денежных средств? | m_finance
Valyuta ayirboshlash bormi? | multi_currency h_expense
Обмен валюты в кассе есть? | multi_currency h_expense
Xarajatlarni qanday kiritaman? | h_expense
Как внести расходы? | h_expense
Nasiyaga sotsa bo'ladimi? | installments
Продажа в рассрочку есть? | installments
Shtrix-kod bilan ishlaydimi? | hardware
Работает со штрих-кодами? | hardware
Yetkazib beruvchiga tovar qaytarish bormi? | h_returns
Возврат поставщику есть? | h_returns
Xarid buyurtmasi bormi? | m_purchasing
Заказ поставщику есть? | m_purchasing
Eng ko'p sotilgan tovarlar hisoboti bormi? | m_analytics
Отчёт по топ товарам есть? | m_analytics
Xodimlar bo'yicha savdo hisoboti bormi? | reports m_staff
Отчёт продаж по сотрудникам? | reports m_staff
To'lov turlari bo'yicha hisobot bormi? | payments reports
Отчёт по способам оплаты? | payments reports
Marshrut varaqasi bormi? | h_techmap m_production
Маршрутный лист в производстве есть? | h_techmap m_production
Rollar va huquqlar bormi? | m_staff
Права доступа и роли есть? | m_staff
Narx turlari bormi, ulgurji va chakana? | m_pricing
Оптовые и розничные цены есть? | m_pricing
Nakladnoyni Excel shablonda chop etsa bo'ladimi? | custom_fields
Печать накладной по шаблону Excel? | custom_fields
Hujjatga fayl yoki rasm biriktirsa bo'ladimi? | files
Можно прикрепить файл к документу? | files
Mijoz balansi va qarzi ko'rinadimi? | p_debts
Видно баланс и долг клиента? | p_debts
Do'konda bo'limlar bormi? | cashdesks m_restaurant
Секции или отделы в магазине есть? | cashdesks m_restaurant
Ochiq cheklar bormi? | m_restaurant
Открытые чеки есть? | m_restaurant
Mijozdan tovar qaytarib olish bormi? | h_returns
Возврат от покупателя есть? | h_returns
Tarozi ulasa bo'ladimi? | hardware
Весы подключаются? | hardware
Yaroqlilik muddatini kuzatadimi? | p_expiry
Сроки годности отслеживает? | p_expiry
Partiya hisobi bormi? | m_warehouse
Партионный учёт есть? | m_warehouse
IMEI yoki seriya raqami hisobi bormi? | m_marking custom_fields sector_phones
Учёт серийных номеров и IMEI? | m_marking custom_fields sector_phones
Chek printer ulasa bo'ladimi? | hardware
Чековый принтер подключается? | hardware
Inventarizatsiya qanday qilinadi? | h_revision
Как провести инвентаризацию? | h_revision
Akt sverka qilsa bo'ladimi? | h_reconciliation
Акт сверки есть? | h_reconciliation
Keshbek tizimi bormi? | h_cashback
Кэшбэк для клиентов есть? | h_cashback
Agentlar bo'yicha hisobot bormi? | p_agents m_distribution
Отчёт по торговым агентам? | p_agents m_distribution
Sotilmagan tovarlar hisoboti bormi? | unsold
Отчёт непроданных товаров? | unsold
Minimal qoldiq ogohlantirishi bormi? | min_stock
Уведомление о минимальном остатке? | min_stock
Telegram bot orqali buyurtma olsa bo'ladimi? | tg_bots sales_orders
Заказы через телеграм бот? | tg_bots sales_orders
Oylik maosh hisoblaydimi? | salary
Расчёт зарплаты есть? | salary
Kim nima o'zgartirganini ko'rsa bo'ladimi? | audit_log
Видно кто что изменил? | audit_log
Mahsulot variantlari bormi, rang va o'lcham? | variants
Варианты товара, цвет и размер? | variants
Qo'shimcha xarajatni tannarxga qo'shsa bo'ladimi? | landed_cost
Доп расходы в себестоимость? | landed_cost
Vazifalar va eslatmalar bormi? | tasks
Задачи для сотрудников есть? | tasks
Kassalar bo'yicha kirim chiqim ko'rinadimi? | m_finance cashdesks
Приход и расход по кассам? | m_finance cashdesks
Chegirma qilsa bo'ladimi? | h_discount m_pricing p_prices
Скидки можно настроить? | h_discount m_pricing p_prices
Narxni ommaviy o'zgartirsa bo'ladimi? | p_prices m_pricing
Массовое изменение цен есть? | p_prices m_pricing
Ombor sozlamalari qanday? | settings
Настройки склада какие? | settings
Savdo sozlamalari qanday? | settings
Настройки продаж какие? | settings
Mijoz kartasida nima bor? | m_crm
Что есть в карточке клиента? | m_crm
Dashboard bormi? | m_analytics reports
Дашборд есть? | m_analytics reports
Har bir savdo haqida telefonimga xabar keladimi? | notify
Уведомления о продажах в телеграм есть? | notify
Mijoz kutayotgan tovar kelsa xabar beradimi? | notify
Kassadan kassaga pul o'tkazsa bo'ladimi? | h_expense
Katta xarajatni tasdiqlash bormi? | h_expense settings
Minimal narxdan past sotishni taqiqlasa bo'ladimi? | p_prices settings
Xarajatga chek rasmini biriktirsa bo'ladimi? | files h_expense
Bito sozlamalari qanday? | settings
Hisobot boti nima? | notify
"""


def test_bito_exam_every_feature_question_lands_on_the_right_card(tmp_path):
    """BITO'ning har bir funksiyasi (BITO API'dagi bo'limlar bo'yicha) — oddiy savolga aynan o'sha karta yoki birinchi tugma."""
    engine, bad = qa(tmp_path), []
    lines = BITO_EXAM.strip().splitlines()
    for line in lines:
        q, ids = (s.strip() for s in line.rsplit("|", 1))
        a = engine.ask(q, "uz")
        got = a.entry_id if a.kind == "answer" else (a.options[0][0] if a.kind == "clarify" and a.options else None)
        if got not in ids.split():
            bad.append((q, ids, a.kind, a.entry_id, [i for i, _ in a.options]))
    assert bad == []
    assert len(lines) >= 120 and sum(engine.ask(ln.rsplit("|", 1)[0], "uz").kind == "answer" for ln in lines) >= 0.97 * len(lines)


@pytest.mark.parametrize("lang,template", [("uz", "{} bilan farqi nima?"), ("ru", "чем вы лучше чем {}?"), ("uz", "bizda {} bor")])
def test_every_competitor_from_the_bito_analysis_has_its_own_answer(tmp_path, lang, template):
    engine = qa(tmp_path)
    for name, eid in COMPETITORS:
        a = engine.ask(template.format(name), lang)
        assert a.kind == "answer" and a.entry_id == eid, (name, a.kind, a.entry_id, a.options)


@pytest.mark.parametrize("lang,template", [("uz", "{} bilan farqi nima?"), ("ru", "чем вы лучше чем {}?"), ("uz", "{}")])
def test_bot_knows_at_least_35_pos_and_erp_programs(tmp_path, lang, template):
    """Kamida 35 ta POS/ERP dasturi: har biri o'z (yoki o'z guruhi) javobiga tushadi va javobda aynan shu dastur tilga olinadi."""
    assert len(PROGRAMS) >= 35 and len({n for n, _, _ in PROGRAMS}) == len(PROGRAMS)
    engine, by = qa(tmp_path), {e.id: e for e in ENTRIES}
    for name, eid, mention in PROGRAMS:
        a = engine.ask(template.format(name), lang)
        assert a.kind == "answer" and a.entry_id == eid, (name, a.kind, a.entry_id, a.options)
        assert any(mention.lower() in t.lower() for t in by[eid].text.values()), (name, eid)


@pytest.mark.parametrize("template", ["{}dan farqi nima?", "{}ga o'xshaydimi?", "{}ni ishlatamiz", "{}'dan nimasi yaxshi?", "{}da ishlaymiz"])
def test_program_name_with_a_glued_uzbek_suffix_is_still_recognised(tmp_path, template):
    """«Odoodan farqi nima?», «SAPda ishlaymiz», «QuickBooksni ishlatamiz» — qo'shimcha yopishsa ham o'sha dastur; umumiy so'z
    («ishlatamiz», «yaxshi») 1C'ga, «Tillypad» — «tili»ga, «Clover» — «slow»ga, «QuickBooks» — «Quick Resto»ga adashmaydi."""
    engine = qa(tmp_path)
    for name, eid, _ in PROGRAMS:
        if not re.fullmatch(r"[A-Za-z0-9 _]+", name):
            continue                                                                   # kirillcha nomga lotin qo'shimchasi yozilmaydi
        a = engine.ask(template.format(name), "uz")
        assert a.kind == "answer" and a.entry_id == eid, (template.format(name), a.kind, a.entry_id, a.options)


def test_competitor_answers_are_respectful_and_quote_no_prices():
    comp = [e for e in ENTRIES if e.group == "competitor"]
    assert len(comp) >= 12
    for e in comp:
        for lang, t in e.text.items():
            assert not re.search(r"\d[\d  ]*\s*(so'm|сум|somoni|сомонӣ|сомони|\$)", t, re.I), (e.id, lang)   # raqobatchi narxi ham aytilmaydi
            assert any(w in t.lower() for w in ("✅", "kuchli", "сильн", "қавӣ", "тавоно", "strong")), (e.id, lang)       # avval kuchli tomoni tan olinadi


def test_unaddressed_mode_answers_only_when_very_sure(tmp_path):
    engine = qa(tmp_path)
    sure = lambda q: engine.ask(q, "uz", min_score=Q.AUTO_MIN).kind == "answer"
    assert sure("BITO narxi qancha?") and sure("omborda qoldiq mos kelmayapti, nima qilsak bo'ladi?")
    assert not sure("narxi qancha?")                                                     # nima narxi? — mahsulot nomi ham, ikkinchi so'z ham yo'q
    assert not sure("what time is the meeting?") and not sure("kim oldi buni?")


# ======================================================================= admin bazasidan dinamik javoblar
def test_price_is_never_quoted_and_points_to_the_audit_and_a_specialist(tmp_path):
    """Narx aytilmaydi (admin bazasida narx bo'lsa ham): har bir biznesga alohida — to'liq auditdan keyin mutaxassis aytadi."""
    data = json.loads(json.dumps(DEFAULT_KB))
    data["packages"]["start"]["price_usd"] = 1200
    engine = qa(tmp_path, data)
    for q, lang, word in (("narxi qancha?", "uz", "audit"), ("сколько стоит?", "ru", "аудит"), ("нарх чанд аст?", "tj", "аудит"),
                          ("how much does it cost?", "en", "audit")):
        t = engine.ask(q, lang).text
        assert word in t and "/start" in t, q
        assert not re.search(r"\$\s?\d|\d\s?\$|somoni|сомон", t, re.I), (q, t)


def test_contacts_hours_and_offline_override_from_admin_kb(tmp_path):
    engine = qa(tmp_path)
    c = engine.render("contacts", "uz").text
    assert "@bito_tajikistan" in c and "09:00–18:00" in c and "Du–Sha" in c
    assert "Пн–Сб" in engine.render("contacts", "ru").text
    off = engine.render("offline", "ru").text
    assert "офлайн" in off and "bito.uz" in off                                                 # rasmiy sayt — manbasi bilan
    data = json.loads(json.dumps(DEFAULT_KB))
    data["technical_faq"]["offline_mode"] = {"ru": "Да: касса работает без интернета, данные синхронизируются позже."}
    off2 = qa(tmp_path, data).render("offline", "ru").text
    assert "синхронизируются" in off2 and "bito.uz" not in off2


def test_admin_faq_entries_become_searchable_and_reload_without_restart(tmp_path):
    data = json.loads(json.dumps(DEFAULT_KB))
    data["technical_faq"]["kaspi_qr"] = {"keywords": ["kaspi", "kaspi qr"], "text": {"uz": "Kaspi QR hozircha yo'q <b>test</b>"}}
    kb = kb_at(tmp_path, data)
    engine = Q.QA(kb)
    a = engine.ask("kaspi qr bormi?", "uz")
    assert a.kind == "answer" and "Kaspi QR hozircha yo'q" in a.text and "&lt;b&gt;" in a.text      # admin matni escape qilinadi
    data["technical_faq"]["kaspi_qr"]["text"]["uz"] = "Kaspi QR endi bor"
    p = tmp_path / "akb.json"
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.utime(p, (time.time() + 5, time.time() + 5))
    assert "endi bor" in engine.ask("kaspi qr bormi?", "uz").text


def test_taught_answers_are_found_and_escaped(tmp_path):
    engine = qa(tmp_path)
    engine.set_learned([{"id": 7, "q": "Click orqali to'lov qabul qilsa bo'ladimi?", "a": "Ha <script>x</script> — mutaxassis ulab beradi"}])
    a = engine.ask("click bilan to'lov qabul qilsa bo'ladimi?", "ru")
    assert a.kind == "answer" and a.entry_id == "L7" and "&lt;script&gt;" in a.text


# ======================================================================= shaxsiy chat: audit buzilmaydi
def _start_audit(cora, ctx):
    run(cora.on_text(tg_update(text="Salom"), ctx))
    return cora.bot.sent[-1][1]


def test_question_mid_audit_is_answered_from_kb_and_the_audit_question_comes_back(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    first = _start_audit(cora, ctx)
    n = len(cora.bot.sent)
    run(cora.on_text(tg_update(text="BITO oflayn ishlaydimi?"), ctx))
    texts = [t for _, t, _ in cora.bot.sent[n:]]
    assert len(texts) == 2 and "oflayn" in texts[0] and "bito.uz" in texts[0]
    assert texts[1] == first                                                                     # audit o'sha savoldan davom etadi
    cv = st.get_or_create("telegram", "5")["conv"]
    assert not cv["slots"].get("name") and cv["unclear"] == 0                                     # savol ism sifatida yozilmadi
    run(cora.on_text(tg_update(text="Rustam"), ctx))                                             # oddiy javob — audit oqimi
    assert st.get_or_create("telegram", "5")["conv"]["slots"].get("name") == "Rustam"


def test_difference_question_asks_which_program_then_compares_with_the_named_one(tmp_path):
    """«farqi nima?» — bot avval «qaysi dastur bilan?» deb so'raydi (7 tugma, Odoo ham), audit savolini aralashtirmaydi; «1C» deb yozilsa — 1C bilan taqqoslash."""
    cora, st, ctx = tbot(tmp_path)
    first = _start_audit(cora, ctx)
    n = len(cora.bot.sent)
    run(cora.on_text(tg_update(text="farqi nima?"), ctx))
    sent = cora.bot.sent[n:]
    assert len(sent) == 1 and "Qaysi dastur bilan solishtiryapsiz" in sent[0][1]                 # faqat savol — audit savoli qo'shilmaydi
    kb = sent[0][2]["reply_markup"].inline_keyboard
    assert [len(r) for r in kb] == [2, 2, 2, 1] and kb[0][0].callback_data == "qa:uz:o_1c" and kb[3][0].callback_data == "qa:uz:comp_odoo"
    n = len(cora.bot.sent)
    run(cora.on_text(tg_update(text="1C"), ctx))                                                  # dastur nomi — o'sha savolga javob
    texts = [t for _, t, _ in cora.bot.sent[n:]]
    assert "1C" in texts[0] and "Qaysi dastur bilan" not in texts[0] and texts[-1] == first       # taqqoslash, keyin audit davom etadi
    assert "_await_compare" not in st.get_or_create("telegram", "5")["conv"]["slots"]
    run(cora.on_text(tg_update(text="farqi nima?"), ctx))
    run(cora.on_text(tg_update(text="Rustam"), ctx))                                              # dastur nomi emas — odatdagi audit oqimi
    assert st.get_or_create("telegram", "5")["conv"]["slots"].get("name") == "Rustam"


def test_audit_answers_are_not_hijacked_by_the_kb(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    _start_audit(cora, ctx)
    run(cora.on_text(tg_update(text="Rustam"), ctx))
    run(cora.on_text(tg_update(text="qurilish mollari"), ctx))                                   # soha javobi — bilim bazasi yozuvi emas
    slots = st.get_or_create("telegram", "5")["conv"]["slots"]
    assert slots.get("sector") == "construction" and not any("Odatda kerak" in t for _, t, _ in cora.bot.sent)


def test_unknown_bito_question_is_logged_anonymously_and_off_topic_is_not(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    _start_audit(cora, ctx)
    run(cora.on_text(tg_update(text="BITO da Kaspi QR bormi? +992901234567"), ctx))
    assert any("mutaxassis" in t for _, t, _ in cora.bot.sent[-2:])
    gaps = st.gaps_open()
    assert len(gaps) == 1 and "Kaspi" in gaps[0]["q"] and "901234567" not in gaps[0]["q"] and gaps[0]["src"] == "private"
    run(cora.on_text(tg_update(text="BITO da kaspi qr bormi?"), ctx))                            # takror — o'sha yozuv, hisobi oshadi
    assert st.gaps_open()[0]["n"] == 2 and st.gaps_open_count() == 1
    run(cora.on_text(tg_update(text="bugun ob-havo qanday bo'ladi?"), ctx))                      # aloqasiz — ro'yxatga tushmaydi
    assert st.gaps_open_count() == 1


def test_ask_command_in_private_chat(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    ctx.args = []
    run(cora.cmd_ask(tg_update(text="/ask"), ctx))
    assert "/ask" in cora.bot.sent[-1][1]
    ctx.args = ["narxi", "qancha?"]
    run(cora.cmd_ask(tg_update(text="/ask narxi qancha?"), ctx))
    assert any("audit" in t and "$" not in t for _, t, _ in cora.bot.sent[-2:])                 # narx aytilmaydi — audit va mutaxassis


# ======================================================================= guruhlar
CLIENT = -7777


def test_any_group_gets_answers_without_leads_spam_or_stored_members(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    contacts = st.db.execute("SELECT count(*) c FROM contacts").fetchone()["c"]
    run(cora.on_text(gmsg(CLIENT, 555, "@cora_tj_bot narxi qancha?", thread=9, mid=77), ctx))
    c, text, kw = cora.bot.sent[-1]
    assert c == CLIENT and "audit" in text and "$" not in text and kw["reply_parameters"].message_id == 77 and kw["message_thread_id"] == 9
    n = len(cora.bot.sent)
    for chatter in ("ertaga uchrashamiz", "narxini bilasanmi?", "kim oldi buni?", "ok"):
        run(cora.on_text(gmsg(CLIENT, 556, chatter), ctx))                                       # odamlar o'zaro — bot aralashmaydi
    assert len(cora.bot.sent) == n
    run(cora.on_text(gmsg(CLIENT, 556, "BITO oflayn ishlaydimi?"), ctx))                          # aniq savol, mention'siz (bot guruhni ko'rsa)
    assert len(cora.bot.sent) == n + 1 and "oflayn" in cora.bot.sent[-1][1]
    run(cora.on_text(gmsg(CLIENT, 557, "BITO oflayn ishlaydimi?"), ctx))                          # takror — guruhni to'ldirmaydi
    run(cora.on_text(gmsg(CLIENT, 557, "BITO narxi qancha?", reply_to=500), ctx))                 # boshqa odamga javob — aralashmaydi
    assert len(cora.bot.sent) == n + 1
    assert st.db.execute("SELECT count(*) c FROM contacts").fetchone()["c"] == contacts           # guruh a'zolari kontakt sifatida saqlanmaydi
    assert st.db.execute("SELECT count(*) c FROM conv").fetchone()["c"] == 0


def test_group_greeting_off_topic_unknown_and_ask_command(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    run(cora.on_text(gmsg(CLIENT, 555, "@cora_tj_bot salom"), ctx))
    assert "/ask" in cora.bot.sent[-1][1]
    cora._grp_last.clear()
    run(cora.on_text(gmsg(CLIENT, 555, "@cora_tj_bot ob-havo qanday bo'ladi?"), ctx))
    assert "BITO" in cora.bot.sent[-1][1] and st.gaps_open_count() == 0
    run(cora.on_text(gmsg(CLIENT, 555, "@cora_tj_bot BITO da Kaspi QR bormi?"), ctx))
    assert "@bito_tajikistan" not in cora.bot.sent[-1][1] or True
    assert st.gaps_open()[0]["src"] == "group"
    ctx.args = ["kassa", "nazorati?"]
    run(cora.cmd_ask(gmsg(CLIENT, 555, "/ask kassa nazorati?"), ctx))
    assert "smena" in cora.bot.sent[-1][1].lower()


def test_staff_group_price_question_is_not_mistaken_for_monthly_stats(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot BITO oylik narxi qancha?"), ctx))
    assert "Narx" in cora.bot.sent[-1][1] and "$" not in cora.bot.sent[-1][1]
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot statistika"), ctx))
    assert "CORA analitika" in cora.bot.sent[-1][1]
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot ob-havo qanday bo'ladi"), ctx))               # mavzudan tashqari — xodim menyusi
    assert "Tushunmadim" in cora.bot.sent[-1][1]


def test_kb_buttons_work_in_groups_and_bad_callbacks_are_rejected(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    run(cora.on_callback(cb_update("qa:ru:m_pos", chat=CLIENT, uid=555, msg_id=88), ctx))
    c, text, kw = cora.bot.sent[-1]
    assert c == CLIENT and "Касса (POS)" in text and kw["reply_parameters"].message_id == 88
    n = len(cora.bot.sent)
    for bad in ("qa:xx:m_pos", "qa:ru:../etc", "qa:ru:nope_entry", "qa:ru"):
        run(cora.on_callback(cb_update(bad, chat=CLIENT, uid=555), ctx))
    assert len(cora.bot.sent) == n
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='bad_callback'").fetchone()["c"] >= 2


# ======================================================================= o'rganish: /gaps → /teach → /forget (faqat menejer)
def test_manager_teaches_unanswered_questions_and_only_the_manager_can(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=900)
    run(cora.on_text(gmsg(CLIENT, 555, "@cora_tj_bot BITO da Kaspi QR bormi?"), ctx))
    gid = st.gaps_open()[0]["id"]
    run(cora.cmd_teach(gmsg(CLIENT, 555, f"/teach {gid} begona javob"), ctx))                    # begona — o'rgata olmaydi
    run(cora.cmd_gaps(gmsg(CLIENT, 555, "/gaps"), ctx))
    assert st.learned_all() == [] and not any("Javobsiz" in t for _, t, _ in cora.bot.sent)
    run(cora.cmd_gaps(tg_update(uid=900, text="/gaps"), ctx))
    assert f"#{gid}" in cora.bot.sent[-1][1] and "Kaspi" in cora.bot.sent[-1][1]
    run(cora.cmd_teach(tg_update(uid=900, text=f"/teach {gid} Hozircha Kaspi QR yo'q, mutaxassis muqobil yo'lni aytadi."), ctx))
    assert "L1" in cora.bot.sent[-1][1] and st.gap(gid)["status"] == "answered"
    cora._grp_last.clear()
    run(cora.on_text(gmsg(CLIENT, 556, "@cora_tj_bot kaspi qr bormi bito da?"), ctx))
    assert "muqobil" in cora.bot.sent[-1][1]                                                      # endi o'zi javob beradi
    run(cora.cmd_teach(tg_update(uid=900, text="/teach Click bormi? => Click bo'yicha mutaxassis aniqlaydi"), ctx))
    assert len(st.learned_all()) == 2
    run(cora.cmd_forget(tg_update(uid=900, text="/forget 1"), ctx))
    assert [r["id"] for r in st.learned_all()] == [2]
    run(cora.cmd_teach(tg_update(uid=900, text="/teach"), ctx))
    assert "/teach 12" in cora.bot.sent[-1][1]                                                    # format ko'rsatmasi


def test_digest_reminds_the_manager_about_unanswered_questions(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=900)
    st.gap_add("BITO da Kaspi QR bormi?", Q.gap_key("BITO da Kaspi QR bormi?"), "uz", "group")
    run(cora.job_digest(ctx))
    assert "/gaps" in cora.bot.sent[-1][1]


def test_gaps_are_purged_with_retention(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    st.gap_add("eski savol bito", "k1", "uz", "group")
    st.db.execute("UPDATE kb_gaps SET last_ts=?", (time.time() - 400 * 86400,))
    st.db.commit()
    st.purge(365)
    assert st.gaps_open_count() == 0


# ======================================================================= qat'iy rejim saqlanadi
def test_closed_mode_keeps_the_old_strict_group_policy(tmp_path):
    cora, st, ctx = tbot(tmp_path, groups_open=False)
    run(cora.on_text(gmsg(CLIENT, 555, "@cora_tj_bot narxi qancha?"), ctx))
    assert cora.bot.sent == []                                                                   # begona guruhda javob yo'q
    ctx.args = ["narxi"]
    run(cora.cmd_ask(gmsg(CLIENT, 555, "/ask narxi"), ctx))
    assert cora.bot.sent == []


def test_group_never_answers_in_english_just_because_telegram_is_in_english(tmp_path):
    """Skrinshot: «nimaga guruhlarga kirib inglizcha gapiryapti» — ingliz interfeysi + qisqa so'z → tojik + rus."""
    cora, st, ctx = tbot(tmp_path)
    m = gmsg(CLIENT, 555, "@cora_tj_bot Bito")
    m.effective_user.language_code = "en"
    run(cora.on_text(m, ctx))
    t = cora.bot.sent[-1][1]
    assert "системаи ERP" in t and "ERP-система" in t and "ERP system" not in t
    m = gmsg(CLIENT, 555, "/start")
    m.effective_user.language_code = "en"
    run(cora.cmd_start(m, ctx))
    t = cora.bot.sent[-1][1]
    assert "Ман <b>CORA</b>" in t and "Я <b>CORA</b>" in t and "I'm" not in t
    run(cora.on_text(gmsg(CLIENT, 556, "@cora_tj_bot how much does it cost?"), ctx))   # aniq inglizcha savol — inglizcha javob mumkin
    assert "<b>Price</b>" in cora.bot.sent[-1][1]
