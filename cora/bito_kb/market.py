"""Bozor: Rossiya, MDH va dunyodagi POS/ERP/CRM tizimlari + «qaysi tizim kerak», tanlash mezonlari, tizim turlari.

Manbalar: tizimlarning ochiq saytlari va matbuot (dekabr 2026), foydalanuvchi fayllari «Biznes tizimlari va atamalar»,
«B2B, amoCRM va sotuv menejeri», «Bito: ERP, POS va ekotizim».
Qoidalar (competitors.py bilan bir xil): raqobatchi YOMONLANMAYDI — avval kuchli tomoni (✅), keyin Bito ustunligi faktlar bilan (🚀);
NARXLAR AYTILMAYDI (narx auditdan keyin mutaxassisdan); aniq bo'lmagan joyda «mutaxassis aniqlaydi».
Umumiy (overview) yozuvlar kalitida alohida yozuvi bor brend nomlari YO'Q — aks holda qidiruv to'qnashadi.
"""
from __future__ import annotations

from .core import E

ENTRIES = [
    # ------------------------------------------------------------------ «farqi nima?» — avval QAYSI dastur bilan solishtirilayotganini so'raymiz
    E("comp_which", "competitor",
      "farqi nima, farqingiz nima, farqi nimada, farqingiz nimada, nimasi bilan farq qiladi, nima farqi bor, farqi bormi, boshqalardan farqi, "
      "boshqalardan farqi nima, bitoning farqi, bito ning farqi, bitoning farqi nima, bito ning farqi nima, solishtirib bering, taqqoslab bering, "
      "чем вы отличаетесь, чем отличаетесь, в чем разница, в чём разница, в чем отличие, чем вы лучше, чем отличается bito, сравните, сравните с другими, "
      "фарқ чист, фарқатон чист, чӣ фарқ дорад, фарқи bito чист, муқоиса кунед, "
      "what is the difference, how are you different, what makes you different, compare with others, how is bito different",
      ("Qaysi dastur bilan?", "С какой программой?", "Бо кадом барнома?", "Compared with what?"),
      "🤔 <b>Qaysi dastur bilan solishtiryapsiz?</b>\nHozir nimadan foydalanasiz yoki qaysi dasturni ko'ryapsiz? Nomini yozing — masalan, <b>1C</b>, <b>MoySklad</b>, "
      "<b>Excel</b>, <b>iiko</b>, <b>Billz</b>, <b>Poster</b>, <b>Odoo</b>, <b>Smartup</b>, <b>Bitrix24</b>, <b>SAP</b> — yoki pastdan tanlang 👇\n"
      "✅ Bito'ni Rossiya, MDH va dunyodagi 50 dan ortiq POS, ERP va CRM dasturi bilan aniq solishtirib beraman.",
      "🤔 <b>С какой программой сравниваете?</b>\nЧем пользуетесь сейчас или что рассматриваете? Напишите название — например, <b>1С</b>, <b>МойСклад</b>, "
      "<b>Excel</b>, <b>iiko</b>, <b>Billz</b>, <b>Poster</b>, <b>Odoo</b>, <b>Smartup</b>, <b>Битрикс24</b>, <b>SAP</b> — или выберите ниже 👇\n"
      "✅ Точно сравню Bito с более чем 50 POS-, ERP- и CRM-программами России, СНГ и мира.",
      "🤔 <b>Бо кадом барнома муқоиса мекунед?</b>\nҲоло чӣ истифода мебаред ё кадом барномаро дида истодаед? Номашро нависед — масалан, <b>1С</b>, <b>MoySklad</b>, "
      "<b>Excel</b>, <b>iiko</b>, <b>Billz</b>, <b>Poster</b>, <b>Odoo</b>, <b>Smartup</b>, <b>Bitrix24</b>, <b>SAP</b> — ё аз поён интихоб кунед 👇\n"
      "✅ Bito-ро бо зиёда аз 50 барномаи POS, ERP ва CRM-и Русия, ИДМ ва ҷаҳон дақиқ муқоиса мекунам.",
      "🤔 <b>Which program are you comparing with?</b>\nWhat do you use now or what are you considering? Type its name — e.g. <b>1C</b>, <b>MoySklad</b>, "
      "<b>Excel</b>, <b>iiko</b>, <b>Billz</b>, <b>Poster</b>, <b>Odoo</b>, <b>Smartup</b>, <b>Bitrix24</b>, <b>SAP</b> — or pick below 👇\n"
      "✅ I can compare Bito precisely with 50+ POS, ERP and CRM programs from Russia, the CIS and the world.",
      more=("o_1c", "comp_moysklad", "excel_switch", "comp_iiko", "comp_billz", "comp_poster", "comp_odoo")),

    E("comp_catalog", "competitor",
      "qaysi dasturlarni bilasan, qaysi dasturlarni bilasiz, dasturlar ro'yxati, raqobatchilar ro'yxati, qaysi raqobatchilarni bilasan, qaysi pos va erplarni bilasan, "
      "какие программы ты знаешь, какие программы знаете, список программ, список конкурентов, "
      "кадом барномаҳоро медонӣ, рӯйхати барномаҳо, рӯйхати рақибон, which programs do you know, list of programs, list of competitors",
      ("Biladigan dasturlarim", "Какие программы я знаю", "Барномаҳое, ки медонам", "Programs I know"),
      "<b>Men biladigan dasturlar</b> (Bito bilan solishtira olaman)\n"
      "✅ <b>O'zbekiston:</b> Billz, Smartup, Regos, mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa, Zifra, x2pos, Busoft, Mirasoft, Multikassa\n"
      "✅ <b>Rossiya/MDH:</b> 1С (Бухгалтерия, Розница, УНФ, УТ, ERP), МойСклад, Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox, Контур.Маркет, "
      "СБИС (Saby), Галактика, Парус, iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "✅ <b>Qozog'iston:</b> Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365\n"
      "✅ <b>Dunyo:</b> SAP, Microsoft Dynamics, Oracle NetSuite, Odoo, Zoho, ERPNext, Dolibarr, Sage, Acumatica, Epicor, QuickBooks, Xero, "
      "Square, Shopify, Lightspeed, Toast, Clover, Loyverse\n"
      "✅ <b>CRM:</b> amoCRM, Bitrix24, HubSpot, Salesforce, RetailCRM\nQaysi biri bilan solishtiraylik? Nomini yozing.",
      "<b>Программы, которые я знаю</b> (могу сравнить с Bito)\n"
      "✅ <b>Узбекистан:</b> Billz, Smartup, Regos, mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa, Zifra, x2pos, Busoft, Mirasoft, Multikassa\n"
      "✅ <b>Россия/СНГ:</b> 1С (Бухгалтерия, Розница, УНФ, УТ, ERP), МойСклад, Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox, Контур.Маркет, "
      "СБИС (Saby), Галактика, Парус, iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "✅ <b>Казахстан:</b> Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365\n"
      "✅ <b>Мир:</b> SAP, Microsoft Dynamics, Oracle NetSuite, Odoo, Zoho, ERPNext, Dolibarr, Sage, Acumatica, Epicor, QuickBooks, Xero, "
      "Square, Shopify, Lightspeed, Toast, Clover, Loyverse\n"
      "✅ <b>CRM:</b> amoCRM, Битрикс24, HubSpot, Salesforce, RetailCRM\nС какой сравним? Напишите название.",
      "<b>Барномаҳое, ки медонам</b> (бо Bito муқоиса карда метавонам)\n"
      "✅ <b>Ӯзбекистон:</b> Billz, Smartup, Regos, mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa, Zifra, x2pos, Busoft, Mirasoft, Multikassa\n"
      "✅ <b>Русия/ИДМ:</b> 1С (Бухгалтерия, Розница, УНФ, УТ, ERP), МойСклад, Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox, Контур.Маркет, "
      "СБИС (Saby), Галактика, Парус, iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "✅ <b>Қазоқистон:</b> Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365\n"
      "✅ <b>Ҷаҳон:</b> SAP, Microsoft Dynamics, Oracle NetSuite, Odoo, Zoho, ERPNext, Dolibarr, Sage, Acumatica, Epicor, QuickBooks, Xero, "
      "Square, Shopify, Lightspeed, Toast, Clover, Loyverse\n"
      "✅ <b>CRM:</b> amoCRM, Bitrix24, HubSpot, Salesforce, RetailCRM\nБо кадомаш муқоиса кунем? Номашро нависед.",
      "<b>Programs I know</b> (I can compare them with Bito)\n"
      "✅ <b>Uzbekistan:</b> Billz, Smartup, Regos, mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa, Zifra, x2pos, Busoft, Mirasoft, Multikassa\n"
      "✅ <b>Russia/CIS:</b> 1C (Accounting, Retail, UNF, Trade Management, ERP), MoySklad, Evotor, ATOL/Frontol, Shtrih-M, Dreamkas, LiteBox, Kontur.Market, "
      "SBIS (Saby), Galaktika, Parus, iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "✅ <b>Kazakhstan:</b> Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365\n"
      "✅ <b>World:</b> SAP, Microsoft Dynamics, Oracle NetSuite, Odoo, Zoho, ERPNext, Dolibarr, Sage, Acumatica, Epicor, QuickBooks, Xero, "
      "Square, Shopify, Lightspeed, Toast, Clover, Loyverse\n"
      "✅ <b>CRM:</b> amoCRM, Bitrix24, HubSpot, Salesforce, RetailCRM\nWhich one shall we compare? Type its name.",
      more=("comp_russia", "comp_world", "comp_tj_market")),

    E("comp_ru_enterprise", "competitor",
      "галактика, galaktika, галактика erp, galaktika erp, парус, parus, парус-предприятие, галактика bilan farqi, парус bilan farqi, galaktika bilan farqi, "
      "parus bilan farqi, bizda galaktika, bizda parus, чем лучше галактика, чем лучше парус, у нас галактика, у нас парус",
      ("Galaktika va Parus", "Галактика и Парус", "Галактика ва Парус", "Galaktika & Parus"),
      "<b>Bito va Rossiyaning yirik ERP'lari</b> (Galaktika, Parus)\n✅ <b>Kuchli tomoni:</b> yirik sanoat, davlat va budjet tashkilotlari uchun — chuqur ishlab chiqarish, "
      "moliya va kadrlar hisobi, Rossiya standartlari va hisobotlariga moslashgan; o'nlab yillik tajriba.\n"
      "🚀 <b>Bito ustunligi:</b> ular katta korxonaga mo'ljallangan, joriy etish uzoq va integratorga bog'liq; Bito kichik va o'rta biznes uchun — bulutda, telefonda, "
      "kassa (POS) bilan birga; POS bir necha kunda, ERP bir necha haftada ishga tushadi; nasiya, ko'p valyuta, BiOne.\n"
      "💬 «Galaktika va Parus — yirik zavod va davlat tashkiloti uchun. Bito — o'sayotgan savdo va ishlab chiqarish biznesi uchun.»",
      "<b>Bito и крупные российские ERP</b> (Галактика, Парус)\n✅ <b>Сильная сторона:</b> для крупных промышленных, государственных и бюджетных организаций — глубокий учёт "
      "производства, финансов и кадров, соответствие российским стандартам и отчётности; десятилетия опыта.\n"
      "🚀 <b>Преимущества Bito:</b> они рассчитаны на большие предприятия, внедрение долгое и зависит от интегратора; Bito — для малого и среднего бизнеса: облако, телефон, "
      "касса (POS) в комплекте; POS запускается за несколько дней, ERP — за несколько недель; рассрочка, мультивалютность, BiOne.\n"
      "💬 «Галактика и Парус — для крупного завода и госучреждения. Bito — для растущего торгового и производственного бизнеса.»",
      "<b>Bito ва ERP-ҳои калони Русия</b> (Галактика, Парус)\n✅ <b>Тарафи қавӣ:</b> барои ташкилотҳои калони саноатӣ, давлатӣ ва буҷетӣ — ҳисоби амиқи истеҳсолот, "
      "молия ва кадрҳо, мутобиқ ба стандартҳо ва ҳисоботҳои Русия; таҷрибаи даҳсолаҳо.\n"
      "🚀 <b>Бартарии Bito:</b> онҳо барои корхонаҳои калон пешбинӣ шудаанд, ҷорӣ кардан дароз аст ва аз интегратор вобаста; Bito — барои тиҷорати хурд ва миёна: абрӣ, "
      "дар телефон, бо хазина (POS); POS дар чанд рӯз, ERP дар чанд ҳафта ба кор медарояд; насия, чандасъора, BiOne.\n"
      "💬 «Галактика ва Парус — барои заводи калон ва муассисаи давлатӣ. Bito — барои тиҷорати рушдёбандаи савдо ва истеҳсолот.»",
      "<b>Bito vs large Russian ERPs</b> (Galaktika, Parus)\n✅ <b>Strengths:</b> built for large industrial, state and public-sector organisations — deep production, "
      "finance and HR accounting, aligned with Russian standards and reporting; decades of experience.\n"
      "🚀 <b>Bito advantages:</b> they target large enterprises, implementation is long and depends on an integrator; Bito is for small and mid-size business: cloud, "
      "phone, POS included; POS goes live in a few days and ERP in a few weeks; instalments, multi-currency, BiOne.\n"
      "💬 “Galaktika and Parus are for a big plant or a state institution. Bito is for a growing trade and production business.”",
      more=("comp_1c_lineup", "comp_sap", "comp_russia")),

    E("comp_global_erp_other", "competitor",
      "sage, sage x3, sage intacct, acumatica, акуматика, epicor, эпикор, sage bilan farqi, acumatica bilan farqi, epicor bilan farqi, bizda sage, bizda epicor, "
      "bizda acumatica, чем лучше sage, чем лучше acumatica, чем лучше epicor, у нас sage, у нас epicor",
      ("Sage, Acumatica, Epicor", "Sage, Acumatica, Epicor", "Sage, Acumatica, Epicor", "Sage, Acumatica, Epicor"),
      "<b>Bito va xalqaro o'rta ERP'lar</b> (Sage, Acumatica, Epicor)\n✅ <b>Kuchli tomoni:</b> Sage (Buyuk Britaniya) — buxgalteriya va ERP (Sage X3, Sage Intacct); "
      "Acumatica (AQSh) — o'rta biznes uchun bulutli ERP; Epicor (AQSh) — ishlab chiqarish va distribyutsiya ERP'si; ko'p yillik xalqaro tajriba.\n"
      "🚀 <b>Bito ustunligi:</b> ular asosan AQSh va Yevropa uchun, hamkorlar orqali joriy etiladi va mahalliy til, soliq va to'lovlarga alohida moslashtiriladi; "
      "Bito bizning mintaqa uchun tayyor: kassa + ERP + CRM, nasiya, ko'p valyuta, BiOne, mahalliy jamoa.\n"
      "💬 «Ular xalqaro o'rta biznes uchun kuchli. Mahalliy biznes uchun Bito tezroq va qulayroq.»",
      "<b>Bito и зарубежные ERP среднего уровня</b> (Sage, Acumatica, Epicor)\n✅ <b>Сильная сторона:</b> Sage (Великобритания) — бухгалтерия и ERP (Sage X3, Sage Intacct); "
      "Acumatica (США) — облачная ERP для среднего бизнеса; Epicor (США) — ERP для производства и дистрибуции; многолетний международный опыт.\n"
      "🚀 <b>Преимущества Bito:</b> они рассчитаны в основном на США и Европу, внедряются через партнёров и отдельно адаптируются к местному языку, налогам и платежам; "
      "Bito готов для нашего региона: касса + ERP + CRM, рассрочка, мультивалютность, BiOne, местная команда.\n"
      "💬 «Они сильны для международного среднего бизнеса. Для местного бизнеса Bito быстрее и удобнее.»",
      "<b>Bito ва ERP-ҳои миёнаи хориҷӣ</b> (Sage, Acumatica, Epicor)\n✅ <b>Тарафи қавӣ:</b> Sage (Британияи Кабир) — муҳосибот ва ERP (Sage X3, Sage Intacct); "
      "Acumatica (ИМА) — ERP-и абрӣ барои тиҷорати миёна; Epicor (ИМА) — ERP барои истеҳсолот ва дистрибутсия; таҷрибаи бисёрсолаи байналмилалӣ.\n"
      "🚀 <b>Бартарии Bito:</b> онҳо асосан барои ИМА ва Аврупо мебошанд, тавассути шарикон ҷорӣ мешаванд ва ба забон, андоз ва пардохтҳои маҳаллӣ алоҳида мутобиқ карда мешаванд; "
      "Bito барои минтақаи мо тайёр аст: хазина + ERP + CRM, насия, чандасъора, BiOne, дастаи маҳаллӣ.\n"
      "💬 «Онҳо барои тиҷорати миёнаи байналмилалӣ қавӣ ҳастанд. Барои тиҷорати маҳаллӣ Bito зудтар ва қулайтар аст.»",
      "<b>Bito vs international mid-market ERPs</b> (Sage, Acumatica, Epicor)\n✅ <b>Strengths:</b> Sage (UK) — accounting and ERP (Sage X3, Sage Intacct); "
      "Acumatica (US) — cloud ERP for mid-size business; Epicor (US) — ERP for manufacturing and distribution; many years of international experience.\n"
      "🚀 <b>Bito advantages:</b> they are built mainly for the US and Europe, implemented through partners and separately adapted to local language, taxes and payments; "
      "Bito is ready for our region: POS + ERP + CRM, instalments, multi-currency, BiOne, a local team.\n"
      "💬 “They are strong for international mid-size businesses. For a local business Bito is faster and easier.”",
      more=("comp_world", "comp_dynamics_netsuite", "comp_sap")),

    # ------------------------------------------------------------------ umumiy ko'rinishlar
    E("comp_russia", "competitor",
      "rossiya dasturlari, rossiyada qaysi dasturlar, rossiya erp, rus dasturlari, mdh dasturlari, sng dasturlari, mdh davlatlari dasturlari, "
      "российские программы, программы из россии, популярные программы в россии, программы снг, erp в россии, pos в россии, "
      "барномаҳои русӣ, барномаҳои русия, барномаҳои идм, russian software, cis software, popular in russia",
      ("Rossiya va MDH dasturlari", "Программы России и СНГ", "Барномаҳои Русия ва ИДМ", "Russia & CIS software"),
      "<b>Rossiya va MDH'da mashhur tizimlar</b>\n✅ Bu bozor kuchli: har bir vazifa uchun yetuk dastur bor.\n"
      "• <b>Buxgalteriya va ERP:</b> 1С (Бухгалтерия, Розница, УНФ, УТ, ERP), Галактика, Парус\n"
      "• <b>Savdo va ombor (bulut):</b> МойСклад, Контур.Маркет, Saby (СБИС), Бизнес.Ру\n"
      "• <b>Onlayn-kassa:</b> Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox\n"
      "• <b>Restoran:</b> iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "• <b>CRM:</b> amoCRM, Битрикс24, RetailCRM\n"
      "🚀 <b>Bito farqi:</b> ular Rossiya qonunchiligi (54-FZ, EGAIS, «Chestniy znak») uchun yaratilgan; Bito esa bizning mintaqa uchun — "
      "kassa, ERP, CRM va BiOne bitta tizimda, nasiya va ko'p valyuta qutidan tashqari, mahalliy jamoa sozlab beradi.\nQaysi biri bilan solishtiraylik?",
      "<b>Популярные системы России и СНГ</b>\n✅ Рынок сильный: под каждую задачу есть зрелый продукт.\n"
      "• <b>Учёт и ERP:</b> 1С (Бухгалтерия, Розница, УНФ, УТ, ERP), Галактика, Парус\n"
      "• <b>Торговля и склад (облако):</b> МойСклад, Контур.Маркет, Saby (СБИС), Бизнес.Ру\n"
      "• <b>Онлайн-кассы:</b> Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox\n"
      "• <b>Рестораны:</b> iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "• <b>CRM:</b> amoCRM, Битрикс24, RetailCRM\n"
      "🚀 <b>Отличие Bito:</b> эти продукты созданы под законы России (54-ФЗ, ЕГАИС, «Честный знак»), а Bito — под наш регион: "
      "касса, ERP, CRM и BiOne в одной системе, рассрочка и мультивалютность «из коробки», настройка местной командой.\nС какой программой сравним?",
      "<b>Системаҳои маъруф дар Русия ва ИДМ</b>\n✅ Ин бозор қавӣ аст: барои ҳар вазифа барномаи пухта ҳаст.\n"
      "• <b>Баҳисобгирӣ ва ERP:</b> 1С (Бухгалтерия, Розница, УНФ, УТ, ERP), Галактика, Парус\n"
      "• <b>Савдо ва анбор (абрӣ):</b> МойСклад, Контур.Маркет, Saby (СБИС), Бизнес.Ру\n"
      "• <b>Хазинаи онлайн:</b> Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox\n"
      "• <b>Тарабхона:</b> iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "• <b>CRM:</b> amoCRM, Битрикс24, RetailCRM\n"
      "🚀 <b>Фарқи Bito:</b> онҳо барои қонунҳои Русия (54-ФЗ, ЕГАИС, «Честный знак») сохта шудаанд, Bito бошад барои минтақаи мо: "
      "хазина, ERP, CRM ва BiOne дар як система, насия ва чандасъора аз аввал ҳаст, дастаи маҳаллӣ танзим мекунад.\nБо кадом барнома муқоиса кунем?",
      "<b>Popular systems in Russia and the CIS</b>\n✅ A strong market: there is a mature product for every task.\n"
      "• <b>Accounting and ERP:</b> 1C (Accounting, Retail, UNF, Trade Management, ERP), Galaktika, Parus\n"
      "• <b>Trade and stock (cloud):</b> MoySklad, Kontur.Market, Saby (SBIS), Business.Ru\n"
      "• <b>Online cash registers:</b> Evotor, ATOL/Frontol, Shtrih-M, Dreamkas, LiteBox\n"
      "• <b>Restaurants:</b> iiko, r_keeper, Poster, Quick Resto, Tillypad\n"
      "• <b>CRM:</b> amoCRM, Bitrix24, RetailCRM\n"
      "🚀 <b>How Bito differs:</b> these were built for Russian law (54-FZ, EGAIS, “Chestny Znak”); Bito is built for our region: "
      "POS, ERP, CRM and BiOne in one system, instalments and multi-currency out of the box, set up by a local team.\nWhich one shall we compare?",
      more=("comp_1c_lineup", "comp_iiko", "comp_bitrix24")),

    E("comp_world", "competitor",
      "dunyodagi dasturlar, dunyodagi erp, dunyodagi pos, xalqaro dasturlar, xorijiy dasturlar, mashhur erp, eng mashhur erp, top erp, "
      "мировые erp, зарубежные программы, лучшие erp в мире, популярные erp, иностранные программы, "
      "барномаҳои ҷаҳонӣ, барномаҳои хориҷӣ, erp-ҳои маъруф, world erp, global erp, best erp, top pos systems, international software",
      ("Dunyodagi ERP va POS", "ERP и POS в мире", "ERP ва POS дар ҷаҳон", "World ERP & POS"),
      "<b>Dunyodagi mashhur tizimlar</b>\n✅ Global yetakchilar kuchli: chuqur funksiya va katta ekotizim.\n"
      "• <b>Yirik ERP:</b> SAP (S/4HANA, Business One), Oracle NetSuite, Microsoft Dynamics 365\n"
      "• <b>O'rta va kichik biznes:</b> Odoo, Zoho, ERPNext\n• <b>Buxgalteriya:</b> QuickBooks, Xero\n"
      "• <b>POS:</b> Square, Shopify POS, Lightspeed, Toast, Clover, Loyverse\n• <b>CRM:</b> Salesforce, HubSpot\n"
      "🚀 <b>Bito farqi:</b> global tizimlarni joriy etish ko'pincha konsultant va oylar talab qiladi, mahalliy to'lov va soliq talablariga moslash — alohida ish. "
      "Bito bizning mintaqa uchun tayyor: kassa + ERP + CRM bitta tizimda, nasiya, ko'p valyuta, mahalliy qo'llab-quvvatlash.\nQaysi biri bilan solishtiraylik?",
      "<b>Популярные системы в мире</b>\n✅ Глобальные лидеры сильны: глубокий функционал и большая экосистема.\n"
      "• <b>Крупные ERP:</b> SAP (S/4HANA, Business One), Oracle NetSuite, Microsoft Dynamics 365\n"
      "• <b>Средний и малый бизнес:</b> Odoo, Zoho, ERPNext\n• <b>Бухгалтерия:</b> QuickBooks, Xero\n"
      "• <b>POS:</b> Square, Shopify POS, Lightspeed, Toast, Clover, Loyverse\n• <b>CRM:</b> Salesforce, HubSpot\n"
      "🚀 <b>Отличие Bito:</b> внедрение глобальных систем часто требует консультантов и месяцев, адаптация к местным платежам и налогам — отдельная работа. "
      "Bito готов для нашего региона: касса + ERP + CRM в одной системе, рассрочка, мультивалютность, местная поддержка.\nС какой сравним?",
      "<b>Системаҳои маъруфи ҷаҳон</b>\n✅ Пешвоёни ҷаҳонӣ қавӣ ҳастанд: имкониятҳои амиқ ва экосистемаи калон.\n"
      "• <b>ERP-ҳои калон:</b> SAP (S/4HANA, Business One), Oracle NetSuite, Microsoft Dynamics 365\n"
      "• <b>Тиҷорати миёна ва хурд:</b> Odoo, Zoho, ERPNext\n• <b>Муҳосибот:</b> QuickBooks, Xero\n"
      "• <b>POS:</b> Square, Shopify POS, Lightspeed, Toast, Clover, Loyverse\n• <b>CRM:</b> Salesforce, HubSpot\n"
      "🚀 <b>Фарқи Bito:</b> ҷорӣ кардани системаҳои ҷаҳонӣ аксар вақт мушовир ва моҳҳо талаб мекунад, мутобиқ кардан ба пардохт ва андозҳои маҳаллӣ — кори алоҳида. "
      "Bito барои минтақаи мо тайёр аст: хазина + ERP + CRM дар як система, насия, чандасъора, дастгирии маҳаллӣ.\nБо кадомаш муқоиса кунем?",
      "<b>Popular systems worldwide</b>\n✅ Global leaders are strong: deep functionality and a big ecosystem.\n"
      "• <b>Large ERP:</b> SAP (S/4HANA, Business One), Oracle NetSuite, Microsoft Dynamics 365\n"
      "• <b>Mid-size and small business:</b> Odoo, Zoho, ERPNext\n• <b>Accounting:</b> QuickBooks, Xero\n"
      "• <b>POS:</b> Square, Shopify POS, Lightspeed, Toast, Clover, Loyverse\n• <b>CRM:</b> Salesforce, HubSpot\n"
      "🚀 <b>How Bito differs:</b> global systems often need consultants and months to implement, and adapting them to local payments and taxes is extra work. "
      "Bito is ready for our region: POS + ERP + CRM in one system, instalments, multi-currency, local support.\nWhich one shall we compare?",
      more=("comp_sap", "comp_odoo", "comp_global_pos")),

    E("comp_tj_market", "competitor",
      "tojikiston bozori, tojikistonda qaysi dasturlar, tojikistonda nima ishlatishadi, "
      "рынок таджикистана, какие программы в таджикистане, что используют в таджикистане, "
      "бозори тоҷикистон, дар тоҷикистон кадом барнома, software in tajikistan, programs used in tajikistan",
      ("Tojikiston bozori", "Рынок Таджикистана", "Бозори Тоҷикистон", "Tajikistan market"),
      "<b>Tojikistonda qanday dasturlar ishlatiladi?</b>\n✅ Ko'p uchraydiganlari:\n• <b>Excel va daftar</b> — hali ham eng keng tarqalgan\n"
      "• <b>1C</b> — asosan buxgalteriya va soliq hisobotlari uchun\n• <b>Restoran va kafelarda</b> — iiko, r_keeper, Poster\n"
      "• Ayrim do'konlarda — MoySklad yoki Rossiya, O'zbekiston va Qozog'iston dasturlari\n"
      "🚀 <b>Bito nima beradi:</b> Excel va bir nechta dastur o'rniga bitta tizim — kassa, ombor, nasiya, moliya, CRM va BiOne; "
      "ko'p valyutada (somoni, dollar) ishlaydi; joriy etish va o'rgatishni mahalliy jamoa qiladi.\nHozir nima ishlatasiz? Aytsangiz, aynan o'sha bilan solishtiraman.",
      "<b>Какие программы используют в Таджикистане?</b>\n✅ Чаще всего встречаются:\n• <b>Excel и тетрадь</b> — всё ещё самое распространённое\n"
      "• <b>1С</b> — в основном для бухгалтерии и налоговой отчётности\n• <b>В ресторанах и кафе</b> — iiko, r_keeper, Poster\n"
      "• В части магазинов — МойСклад или программы из России, Узбекистана и Казахстана\n"
      "🚀 <b>Что даёт Bito:</b> одна система вместо Excel и нескольких программ — касса, склад, рассрочка, финансы, CRM и BiOne; "
      "работает в нескольких валютах (сомони, доллар); внедряет и обучает местная команда.\nЧем пользуетесь сейчас? Скажите — сравню именно с этим.",
      "<b>Дар Тоҷикистон кадом барномаҳо истифода мешаванд?</b>\n✅ Бештар вомехӯранд:\n• <b>Excel ва дафтар</b> — то ҳол аз ҳама паҳнгашта\n"
      "• <b>1С</b> — асосан барои муҳосибот ва ҳисоботи андоз\n• <b>Дар тарабхона ва қаҳвахонаҳо</b> — iiko, r_keeper, Poster\n"
      "• Дар баъзе мағозаҳо — MoySklad ё барномаҳои Русия, Ӯзбекистон ва Қазоқистон\n"
      "🚀 <b>Bito чӣ медиҳад:</b> ба ҷои Excel ва якчанд барнома як система — хазина, анбор, насия, молия, CRM ва BiOne; "
      "бо чанд асъор (сомонӣ, доллар) кор мекунад; ҷорӣ кардан ва омӯзишро дастаи маҳаллӣ анҷом медиҳад.\nҲоло чӣ истифода мебаред? Гӯед — маҳз бо ҳамон муқоиса мекунам.",
      "<b>What software is used in Tajikistan?</b>\n✅ Most common:\n• <b>Excel and paper notebooks</b> — still the most widespread\n"
      "• <b>1C</b> — mainly for accounting and tax reporting\n• <b>Restaurants and cafes</b> — iiko, r_keeper, Poster\n"
      "• Some shops — MoySklad or software from Russia, Uzbekistan and Kazakhstan\n"
      "🚀 <b>What Bito gives:</b> one system instead of Excel and several programs — POS, stock, instalments, finance, CRM and BiOne; "
      "works in several currencies (somoni, dollar); a local team implements and trains.\nWhat do you use now? Tell me and I will compare with exactly that.",
      more=("excel_switch", "o_1c", "comp_iiko")),

    # ------------------------------------------------------------------ restoran tizimlari
    E("comp_iiko", "competitor",
      "iiko, айко, iiko bilan farqi, iiko yaxshimi, bizda iiko, iiko ishlataman, у нас iiko, чем лучше iiko, iiko или bito, iiko vs bito, мо iiko дорем, фарқ аз iiko",
      ("Bito va iiko", "Bito и iiko", "Bito ва iiko", "Bito vs iiko"),
      "<b>Bito va iiko</b>\n✅ <b>iiko kuchli tomoni:</b> restoran va kafe uchun chuqur ixtisoslashgan tizim — zal va kassa, oshxona, yetkazib berish, texkarta va tannarx; MDH'da integratorlari ko'p.\n"
      "🚀 <b>Bito ustunligi:</b> bitta tizimda restoran ham, do'kon, ishlab chiqarish (sex), ulgurji va distribyutsiya ham; nasiya, ko'p valyuta, moliya va CRM qutidan tashqari; "
      "BiOne keshbek ilovasi; bulutda — server shart emas, telefondan boshqarasiz.\n"
      "💬 «Faqat katta restoran tarmog'i bo'lsangiz — iiko kuchli. Restoran bilan birga do'kon, sex yoki ulgurji bo'lsa — Bito hammasini bitta joyda yuritadi.»",
      "<b>Bito и iiko</b>\n✅ <b>Сильная сторона iiko:</b> глубоко специализированная система для ресторанов и кафе — зал и касса, кухня, доставка, техкарты и себестоимость; в СНГ много интеграторов.\n"
      "🚀 <b>Преимущества Bito:</b> в одной системе и ресторан, и магазин, и производство (цех), опт и дистрибуция; рассрочка, мультивалютность, финансы и CRM «из коробки»; "
      "приложение кешбэка BiOne; облако — сервер не нужен, управление с телефона.\n"
      "💬 «Если у вас только крупная ресторанная сеть — iiko сильна. Если рядом с рестораном есть магазин, цех или опт — Bito ведёт всё в одном месте.»",
      "<b>Bito ва iiko</b>\n✅ <b>Тарафи қавии iiko:</b> системаи махсус барои тарабхона ва қаҳвахона — толор ва хазина, ошхона, расонидан, техкарта ва арзиши аслӣ; дар ИДМ интеграторҳояш зиёданд.\n"
      "🚀 <b>Бартарии Bito:</b> дар як система ҳам тарабхона, ҳам мағоза, истеҳсолот (сех), савдои яклухт ва дистрибутсия; насия, чандасъора, молия ва CRM аз аввал ҳаст; "
      "барномаи кэшбэки BiOne; абрӣ — сервер лозим нест, аз телефон идора мекунед.\n"
      "💬 «Агар танҳо шабакаи калони тарабхона бошед — iiko қавӣ аст. Агар дар баробари тарабхона мағоза, сех ё савдои яклухт бошад — Bito ҳамаашро дар як ҷо мебарад.»",
      "<b>Bito vs iiko</b>\n✅ <b>iiko strengths:</b> a deeply specialised system for restaurants and cafes — floor and POS, kitchen, delivery, recipe cards and costing; many integrators across the CIS.\n"
      "🚀 <b>Bito advantages:</b> one system for the restaurant plus a shop, production (workshop), wholesale and distribution; instalments, multi-currency, finance and CRM out of the box; "
      "the BiOne cashback app; cloud — no server, run it from your phone.\n"
      "💬 “If you are only a large restaurant chain, iiko is strong. If next to the restaurant there is a shop, a workshop or wholesale, Bito runs it all in one place.”",
      more=("m_restaurant", "sector_horeca", "comp_restaurant_pos")),

    E("comp_rkeeper", "competitor",
      "r_keeper, r-keeper, rkeeper, r keeper, р-кипер, ркипер, р кипер, эр кипер, r_keeper bilan farqi, rkeeper bilan farqi, bizda r_keeper, "
      "чем лучше r_keeper, чем лучше ркипер, у нас r_keeper, у нас ркипер, ucs",
      ("Bito va r_keeper", "Bito и r_keeper", "Bito ва r_keeper", "Bito vs r_keeper"),
      "<b>Bito va r_keeper</b>\n✅ <b>r_keeper kuchli tomoni:</b> UCS kompaniyasining restoran tizimi, bozorda 1990-yillardan; katta restoranlar, mehmonxona va ko'ngilochar joylarda sinalgan, "
      "kassa uskunalari bilan ishonchli ishlaydi.\n"
      "🚀 <b>Bito ustunligi:</b> bulutda — alohida server va maxsus uskuna shart emas, oddiy planshet yoki telefon yetadi; restoran bilan birga do'kon, sex, ulgurji, moliya va CRM bitta tizimda; "
      "nasiya va ko'p valyuta; BiOne.\n💬 «r_keeper — katta restoran uchun klassik yechim. Bito — butun biznesni bitta bulutli tizimda boshqarish.»",
      "<b>Bito и r_keeper</b>\n✅ <b>Сильная сторона r_keeper:</b> ресторанная система компании UCS, на рынке с 1990-х; проверена в крупных ресторанах, отелях и развлекательных заведениях, "
      "надёжно работает с кассовым оборудованием.\n"
      "🚀 <b>Преимущества Bito:</b> облако — не нужен отдельный сервер и специальное оборудование, хватит обычного планшета или телефона; ресторан плюс магазин, цех, опт, финансы и CRM в одной системе; "
      "рассрочка и мультивалютность; BiOne.\n💬 «r_keeper — классика для большого ресторана. Bito — управление всем бизнесом в одной облачной системе.»",
      "<b>Bito ва r_keeper</b>\n✅ <b>Тарафи қавии r_keeper:</b> системаи тарабхонаи ширкати UCS, аз солҳои 1990 дар бозор; дар тарабхонаҳои калон, меҳмонхонаҳо ва ҷойҳои фароғатӣ санҷида шудааст, "
      "бо таҷҳизоти хазина боэътимод кор мекунад.\n"
      "🚀 <b>Бартарии Bito:</b> абрӣ — сервери алоҳида ва таҷҳизоти махсус лозим нест, планшет ё телефони оддӣ кифоя аст; тарабхона бо мағоза, сех, савдои яклухт, молия ва CRM дар як система; "
      "насия ва чандасъора; BiOne.\n💬 «r_keeper — ҳалли классикӣ барои тарабхонаи калон. Bito — идораи тамоми тиҷорат дар як системаи абрӣ.»",
      "<b>Bito vs r_keeper</b>\n✅ <b>r_keeper strengths:</b> a restaurant system by UCS, on the market since the 1990s; proven in large restaurants, hotels and entertainment venues, "
      "reliable with POS hardware.\n"
      "🚀 <b>Bito advantages:</b> cloud — no separate server or special hardware, a regular tablet or phone is enough; restaurant plus shop, workshop, wholesale, finance and CRM in one system; "
      "instalments and multi-currency; BiOne.\n💬 “r_keeper is the classic choice for a big restaurant. Bito runs the whole business in one cloud system.”",
      more=("m_restaurant", "comp_iiko", "comp_restaurant_pos")),

    E("comp_poster", "competitor",
      "poster, постер, poster pos, joinposter, poster bilan farqi, bizda poster, poster ishlataman, у нас постер, у нас poster, чем лучше постер, чем лучше poster, мо poster дорем",
      ("Bito va Poster", "Bito и Poster", "Bito ва Poster", "Bito vs Poster"),
      "<b>Bito va Poster</b>\n✅ <b>Poster kuchli tomoni:</b> kafe, qahvaxona, restoran va kichik do'konlar uchun bulutli kassa; planshet va kompyuterda ishlaydi, tez boshlanadi, interfeysi oddiy, "
      "ilovalar do'koni bor; Tojikiston uchun fiskalizatsiya bo'limi ham bor.\n"
      "🚀 <b>Bito ustunligi:</b> kafe kassasidan tashqari to'liq ERP — ombor, ta'minot, ishlab chiqarish, distribyutsiya, moliya va CRM; nasiya va ko'p valyuta; BiOne keshbek ilovasi; "
      "biznes o'ssa dastur almashtirish shart emas.\n💬 «Poster — kafe kassasi uchun qulay. Bito — kafe o'sib, sex, filial va ulgurji qo'shilganda ham yetadigan tizim.»",
      "<b>Bito и Poster</b>\n✅ <b>Сильная сторона Poster:</b> облачная касса для кафе, кофеен, ресторанов и небольших магазинов; работает на планшете и компьютере, быстрый старт, простой интерфейс, "
      "есть маркетплейс приложений; есть раздел фискализации для Таджикистана.\n"
      "🚀 <b>Преимущества Bito:</b> кроме кассы кафе — полноценная ERP: склад, снабжение, производство, дистрибуция, финансы и CRM; рассрочка и мультивалютность; приложение кешбэка BiOne; "
      "при росте бизнеса менять программу не нужно.\n💬 «Poster удобен для кассы кафе. Bito — система, которой хватит, когда у кафе появятся цех, филиалы и опт.»",
      "<b>Bito ва Poster</b>\n✅ <b>Тарафи қавии Poster:</b> хазинаи абрӣ барои қаҳвахона, тарабхона ва мағозаҳои хурд; дар планшет ва компютер кор мекунад, зуд оғоз мешавад, интерфейсаш содда, "
      "мағозаи барномаҳо дорад; барои Тоҷикистон бахши фискализатсия ҳам ҳаст.\n"
      "🚀 <b>Бартарии Bito:</b> ғайр аз хазинаи қаҳвахона ERP-и пурра — анбор, таъминот, истеҳсолот, дистрибутсия, молия ва CRM; насия ва чандасъора; барномаи кэшбэки BiOne; "
      "ҳангоми рушди тиҷорат барномаро иваз кардан лозим нест.\n💬 «Poster барои хазинаи қаҳвахона қулай аст. Bito — системае, ки ҳангоми пайдо шудани сех, филиал ва савдои яклухт ҳам басанда аст.»",
      "<b>Bito vs Poster</b>\n✅ <b>Poster strengths:</b> a cloud POS for cafes, coffee shops, restaurants and small shops; runs on tablets and computers, quick start, simple interface, "
      "an app marketplace; it also has a fiscalisation section for Tajikistan.\n"
      "🚀 <b>Bito advantages:</b> beyond the cafe till — a full ERP: stock, purchasing, production, distribution, finance and CRM; instalments and multi-currency; the BiOne cashback app; "
      "no need to switch software as the business grows.\n💬 “Poster is handy for a cafe till. Bito keeps up when the cafe adds a workshop, branches and wholesale.”",
      more=("m_restaurant", "sector_horeca", "growth")),

    E("comp_restaurant_pos", "competitor",
      "quick resto, quickresto, квик ресто, tillypad, тиллипад, saby presto, саби престо, restoran dasturlari, restoran uchun dasturlar, restoran uchun qaysi dastur, "
      "quick resto bilan farqi, bizda quick resto, чем лучше quick resto, чем лучше tillypad, у нас quick resto, "
      "программы для ресторанов, какая программа для ресторана, барномаҳои тарабхона, барнома барои тарабхона, restaurant software, restaurant pos",
      ("Restoran dasturlari", "Программы для ресторанов", "Барномаҳои тарабхона", "Restaurant software"),
      "<b>Restoran va kafe dasturlari</b>\n✅ Bu sohada kuchli ixtisoslashgan tizimlar bor: <b>iiko</b>, <b>r_keeper</b>, <b>Poster</b>, <b>Quick Resto</b> (iPad'da bulutli kassa), "
      "<b>Tillypad</b>, <b>Saby Presto</b>. Ular zal, oshxona va yetkazib berishga chuqur moslashgan.\n"
      "🚀 <b>Bito qachon yaxshiroq:</b> restoran bilan birga do'kon, sex (ishlab chiqarish), ulgurji yoki bir nechta filial bo'lsa — hammasi bitta tizimda: stol bron qilish va ochiq cheklar, "
      "texkarta, ombor, moliya, CRM, nasiya; BiOne bilan mijozlarni qaytarish.\nQaysi dastur bilan solishtiraylik?",
      "<b>Программы для ресторанов и кафе</b>\n✅ В этой сфере есть сильные специализированные системы: <b>iiko</b>, <b>r_keeper</b>, <b>Poster</b>, <b>Quick Resto</b> (облачная касса на iPad), "
      "<b>Tillypad</b>, <b>Saby Presto</b>. Они глубоко заточены под зал, кухню и доставку.\n"
      "🚀 <b>Когда Bito лучше:</b> если рядом с рестораном есть магазин, цех (производство), опт или несколько филиалов — всё в одной системе: бронь столов и открытые чеки, "
      "техкарты, склад, финансы, CRM, рассрочка; возврат гостей через BiOne.\nС какой программой сравним?",
      "<b>Барномаҳои тарабхона ва қаҳвахона</b>\n✅ Дар ин соҳа системаҳои махсуси қавӣ ҳастанд: <b>iiko</b>, <b>r_keeper</b>, <b>Poster</b>, <b>Quick Resto</b> (хазинаи абрӣ дар iPad), "
      "<b>Tillypad</b>, <b>Saby Presto</b>. Онҳо барои толор, ошхона ва расонидан хеле мутобиқ шудаанд.\n"
      "🚀 <b>Кай Bito беҳтар аст:</b> агар дар баробари тарабхона мағоза, сех (истеҳсолот), савдои яклухт ё якчанд филиал бошад — ҳама дар як система: брони миз ва чекҳои кушода, "
      "техкарта, анбор, молия, CRM, насия; баргардондани мизоҷон бо BiOne.\nБо кадом барнома муқоиса кунем?",
      "<b>Restaurant and cafe software</b>\n✅ This field has strong specialised systems: <b>iiko</b>, <b>r_keeper</b>, <b>Poster</b>, <b>Quick Resto</b> (cloud POS on iPad), "
      "<b>Tillypad</b>, <b>Saby Presto</b>. They are deeply tuned for the floor, kitchen and delivery.\n"
      "🚀 <b>When Bito is better:</b> if next to the restaurant you have a shop, a workshop (production), wholesale or several branches — all in one system: table booking and open checks, "
      "recipe cards, stock, finance, CRM, instalments; bring guests back with BiOne.\nWhich one shall we compare?",
      more=("comp_iiko", "comp_rkeeper", "comp_poster")),

    # ------------------------------------------------------------------ Rossiya: kassa, bulut, CRM, 1C
    E("comp_ru_kassa", "competitor",
      "evotor, эвотор, atol, атол, frontol, фронтол, dreamkas, дримкас, litebox, лайтбокс, модулькасса, modulkassa, кассатка, kassatka, "
      "штрих-м, shtrih-m, штрих м, штрихм, shtrih m, штрих-м bilan farqi, чем лучше штрих-м, "
      "evotor bilan farqi, bizda evotor, у нас эвотор, чем лучше эвотор, чем лучше атол, онлайн касса россия, 54-фз",
      ("Rossiya onlayn-kassalari", "Онлайн-кассы России", "Хазинаҳои онлайни Русия", "Russian online tills"),
      "<b>Bito va Rossiya onlayn-kassalari</b> (Evotor, ATOL/Frontol, Shtrih-M, Dreamkas, LiteBox)\n✅ <b>Kuchli tomoni:</b> Rossiya talablariga (54-FZ onlayn-kassa, «Chestniy znak» markirovkasi, EGAIS) tayyor; "
      "Evotor'da ilovalar do'koni bor, ATOL va Shtrih-M — fiskal uskunalar, Frontol — ATOL kassa dasturi; tez va oddiy boshlanadi.\n"
      "🚀 <b>Bito ustunligi:</b> bizning mintaqa uchun yaratilgan — Rossiya qonunchiligiga bog'langan funksiyalar sizga kerak emas; kassa bilan birga to'liq ERP (ombor, ta'minot, moliya, CRM), "
      "nasiya, ko'p valyuta, BiOne. Fiskal (soliq) talablari bo'yicha mutaxassis aniqlaydi.\n"
      "💬 «Bu kassalar Rossiya do'koni uchun yaxshi. Bizning bozorda esa kassadan tashqari butun biznesni yuritadigan tizim kerak.»",
      "<b>Bito и онлайн-кассы России</b> (Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox)\n✅ <b>Сильная сторона:</b> готовы к требованиям России (54-ФЗ, маркировка «Честный знак», ЕГАИС); "
      "у Эвотора есть магазин приложений, АТОЛ и Штрих-М — фискальное оборудование, Frontol — кассовая программа АТОЛ; быстрый и простой старт.\n"
      "🚀 <b>Преимущества Bito:</b> создан для нашего региона — функции под законы России вам не нужны; вместе с кассой полноценная ERP (склад, снабжение, финансы, CRM), "
      "рассрочка, мультивалютность, BiOne. Фискальные (налоговые) требования уточнит специалист.\n"
      "💬 «Эти кассы хороши для магазина в России. На нашем рынке нужна система, которая ведёт весь бизнес, а не только кассу.»",
      "<b>Bito ва хазинаҳои онлайни Русия</b> (Эвотор, АТОЛ/Frontol, Штрих-М, Дримкас, LiteBox)\n✅ <b>Тарафи қавӣ:</b> ба талаботи Русия (54-ФЗ, тамғагузории «Честный знак», ЕГАИС) тайёранд; "
      "Эвотор мағозаи барномаҳо дорад, АТОЛ ва Штрих-М — таҷҳизоти фискалӣ, Frontol — барномаи хазинаи АТОЛ; оғози зуд ва содда.\n"
      "🚀 <b>Бартарии Bito:</b> барои минтақаи мо сохта шудааст — функсияҳои қонунҳои Русия ба шумо лозим нестанд; бо хазина ERP-и пурра (анбор, таъминот, молия, CRM), "
      "насия, чандасъора, BiOne. Талаботи фискалиро (андоз) мутахассис муайян мекунад.\n"
      "💬 «Ин хазинаҳо барои мағоза дар Русия хубанд. Дар бозори мо системае лозим аст, ки тамоми тиҷоратро мебарад, на танҳо хазинаро.»",
      "<b>Bito vs Russian online tills</b> (Evotor, ATOL/Frontol, Shtrih-M, Dreamkas, LiteBox)\n✅ <b>Strengths:</b> ready for Russian requirements (54-FZ, “Chestny Znak” labelling, EGAIS); "
      "Evotor has an app store, ATOL and Shtrih-M make fiscal hardware, Frontol is ATOL's till software; quick and simple start.\n"
      "🚀 <b>Bito advantages:</b> built for our region — you do not need features tied to Russian law; a full ERP next to the till (stock, purchasing, finance, CRM), "
      "instalments, multi-currency, BiOne. A specialist confirms the fiscal (tax) requirements.\n"
      "💬 “These tills are good for a shop in Russia. Our market needs a system that runs the whole business, not just the till.”",
      more=("m_pos", "fiscal", "hardware")),

    E("comp_kontur_saby", "competitor",
      "kontur, контур, saby, саби, сбис, sbis, тензор, tensor, bizda sbis, bizda сбис, bizda kontur, у нас сбис, у нас контур, чем лучше сбис, чем лучше контур, "
      "sbis bilan farqi, сбис bilan farqi, kontur bilan farqi, saby bilan farqi",
      ("Kontur.Market va Saby", "Контур.Маркет и Saby", "Контур.Маркет ва Saby", "Kontur.Market & Saby"),
      "<b>Bito va Kontur.Market / Saby (SBIS)</b>\n✅ <b>Kuchli tomoni:</b> Rossiyaning yirik bulutli servislari. Kontur.Market — do'kon uchun kassa, qoldiq, markirovka va EGAIS; "
      "Saby (avvalgi SBIS, «Tenzor») — elektron hujjat almashinuvi, hisobotlar, savdo va restoran modullari.\n"
      "🚀 <b>Bito ustunligi:</b> ular Rossiya hujjat aylanmasi va soliq tizimiga bog'langan; Bito bizning mintaqa uchun — kassa, ERP, CRM, nasiya, ko'p valyuta va BiOne bitta tizimda, "
      "mahalliy jamoa sozlab beradi.\n💬 «Rossiyada ishlasangiz — ular qulay. Tojikistonda biznesni boshqarish uchun Bito mos.»",
      "<b>Bito и Контур.Маркет / Saby (СБИС)</b>\n✅ <b>Сильная сторона:</b> крупные облачные сервисы России. Контур.Маркет — касса, остатки, маркировка и ЕГАИС для магазина; "
      "Saby (бывший СБИС, «Тензор») — электронный документооборот, отчётность, модули для торговли и ресторанов.\n"
      "🚀 <b>Преимущества Bito:</b> они завязаны на российский документооборот и налоговую систему; Bito — для нашего региона: касса, ERP, CRM, рассрочка, мультивалютность и BiOne в одной системе, "
      "настраивает местная команда.\n💬 «Если работаете в России — они удобны. Для управления бизнесом в Таджикистане подходит Bito.»",
      "<b>Bito ва Контур.Маркет / Saby (СБИС)</b>\n✅ <b>Тарафи қавӣ:</b> хизматҳои калони абрии Русия. Контур.Маркет — хазина, бақия, тамғагузорӣ ва ЕГАИС барои мағоза; "
      "Saby (СБИС-и пештара, «Тензор») — гардиши электронии ҳуҷҷатҳо, ҳисобот, модулҳо барои савдо ва тарабхона.\n"
      "🚀 <b>Бартарии Bito:</b> онҳо ба гардиши ҳуҷҷатҳо ва низоми андози Русия вобастаанд; Bito барои минтақаи мо — хазина, ERP, CRM, насия, чандасъора ва BiOne дар як система, "
      "дастаи маҳаллӣ танзим мекунад.\n💬 «Агар дар Русия кор кунед — онҳо қулайанд. Барои идораи тиҷорат дар Тоҷикистон Bito мувофиқ аст.»",
      "<b>Bito vs Kontur.Market / Saby (SBIS)</b>\n✅ <b>Strengths:</b> major Russian cloud services. Kontur.Market — till, stock, labelling and EGAIS for shops; "
      "Saby (formerly SBIS, by Tensor) — electronic document exchange, reporting, retail and restaurant modules.\n"
      "🚀 <b>Bito advantages:</b> they are tied to Russian document flow and taxes; Bito is built for our region — POS, ERP, CRM, instalments, multi-currency and BiOne in one system, "
      "set up by a local team.\n💬 “If you operate in Russia they are convenient. For running a business in Tajikistan, Bito fits.”",
      more=("comp_russia", "comp_ru_kassa", "integrations")),

    E("comp_bitrix24", "competitor",
      "bitrix24, bitrix 24, bitrix, битрикс, битрикс24, битрикс 24, bitrix bilan farqi, bitrix24 bilan farqi, bizda bitrix, bitrix ishlataman, "
      "у нас битрикс, чем лучше битрикс, битрикс или bito, мо битрикс дорем",
      ("Bito va Bitrix24", "Bito и Битрикс24", "Bito ва Bitrix24", "Bito vs Bitrix24"),
      "<b>Bito va Bitrix24</b>\n✅ <b>Bitrix24 kuchli tomoni:</b> CRM va jamoa ishi bitta joyda — vazifalar, chat, video qo'ng'iroq, kalendar, fayllar, sayt konstruktori; "
      "aloqa markazi (WhatsApp, Instagram, telefoniya), ko'p integratsiya va REST API.\n"
      "🚀 <b>Bito ustunligi:</b> Bitrix24 asosan CRM va ichki hamkorlik uchun; ombor, kassa, ta'minot, ishlab chiqarish va moliya hisobi uning asosiy yo'nalishi emas. "
      "Bito — ERP + kassa + CRM bitta tizimda; nasiya, ko'p valyuta, BiOne. Ikkalasini ochiq API orqali bog'lash mumkin — sxemani mutaxassis aytadi.\n"
      "💬 «Bitrix24 — jamoani boshqarish uchun. Bito — tovar, pul va mijozni boshqarish uchun.»",
      "<b>Bito и Битрикс24</b>\n✅ <b>Сильная сторона Битрикс24:</b> CRM и командная работа в одном месте — задачи, чат, видеозвонки, календарь, файлы, конструктор сайтов; "
      "контакт-центр (WhatsApp, Instagram, телефония), много интеграций и REST API.\n"
      "🚀 <b>Преимущества Bito:</b> Битрикс24 — прежде всего CRM и внутренняя коммуникация; склад, касса, снабжение, производство и финансовый учёт — не его основной профиль. "
      "Bito — ERP + касса + CRM в одной системе; рассрочка, мультивалютность, BiOne. Их можно связать через открытый API — схему подскажет специалист.\n"
      "💬 «Битрикс24 — для управления командой. Bito — для управления товаром, деньгами и клиентом.»",
      "<b>Bito ва Bitrix24</b>\n✅ <b>Тарафи қавии Bitrix24:</b> CRM ва кори даставӣ дар як ҷо — вазифаҳо, чат, занги видеоӣ, тақвим, файлҳо, конструктори сайт; "
      "маркази тамос (WhatsApp, Instagram, телефония), интегратсияҳои зиёд ва REST API.\n"
      "🚀 <b>Бартарии Bito:</b> Bitrix24 асосан барои CRM ва ҳамкории дохилӣ; анбор, хазина, таъминот, истеҳсолот ва ҳисоби молия самти асосии он нест. "
      "Bito — ERP + хазина + CRM дар як система; насия, чандасъора, BiOne. Ҳардуро тавассути API-и кушода пайваст кардан мумкин — нақшаро мутахассис мегӯяд.\n"
      "💬 «Bitrix24 — барои идораи даста. Bito — барои идораи мол, пул ва мизоҷ.»",
      "<b>Bito vs Bitrix24</b>\n✅ <b>Bitrix24 strengths:</b> CRM and teamwork in one place — tasks, chat, video calls, calendar, files, a website builder; "
      "a contact centre (WhatsApp, Instagram, telephony), many integrations and a REST API.\n"
      "🚀 <b>Bito advantages:</b> Bitrix24 is mainly CRM and internal collaboration; stock, POS, purchasing, production and financial accounting are not its core. "
      "Bito is ERP + POS + CRM in one system; instalments, multi-currency, BiOne. The two can be linked via the open API — a specialist will suggest the setup.\n"
      "💬 “Bitrix24 manages the team. Bito manages goods, money and customers.”",
      more=("crm_systems", "m_crm", "integrations")),

    E("comp_amocrm", "competitor",
      "amocrm bilan farqi, bizda amocrm, amocrm ishlataman, amocrm yoki bito, у нас amocrm, у нас амосрм, чем лучше amocrm, amocrm или bito, kommo, коммо, амосрм, амо срм, "
      "amocrm vs bito, мо amocrm дорем",
      ("Bito va amoCRM", "Bito и amoCRM", "Bito ва amoCRM", "Bito vs amoCRM"),
      "<b>Bito va amoCRM (Kommo)</b>\n✅ <b>amoCRM kuchli tomoni:</b> sotuvga yo'naltirilgan CRM — voronka, bitimlar, messenjerlar bitta oynada, oddiy interfeys; xalqaro versiyasi Kommo deb ataladi.\n"
      "🚀 <b>Bito ustunligi:</b> amoCRM ombor, kassa va moliyani yuritmaydi — Bito ERP + kassa + CRM'ni bitta tizimda beradi. amoCRM'dan voz kechish ham shart emas: "
      "Bito'ning amoCRM bilan integratsiyasi bor — sotuv voronkasi amoCRM'da, tovar, ombor va pul Bito'da.\n"
      "💬 «amoCRM mijozni topadi, Bito esa sotuvdan keyingi butun hisobni yuritadi.»",
      "<b>Bito и amoCRM (Kommo)</b>\n✅ <b>Сильная сторона amoCRM:</b> CRM для продаж — воронка, сделки, мессенджеры в одном окне, простой интерфейс; международная версия называется Kommo.\n"
      "🚀 <b>Преимущества Bito:</b> amoCRM не ведёт склад, кассу и финансы — Bito даёт ERP + кассу + CRM в одной системе. Отказываться от amoCRM не обязательно: "
      "у Bito есть интеграция с amoCRM — воронка продаж в amoCRM, товар, склад и деньги в Bito.\n"
      "💬 «amoCRM находит клиента, а Bito ведёт весь учёт после продажи.»",
      "<b>Bito ва amoCRM (Kommo)</b>\n✅ <b>Тарафи қавии amoCRM:</b> CRM барои фурӯш — воронка, аҳдҳо, мессенҷерҳо дар як равзана, интерфейси содда; версияи байналмилалиаш Kommo ном дорад.\n"
      "🚀 <b>Бартарии Bito:</b> amoCRM анбор, хазина ва молияро намебарад — Bito ERP + хазина + CRM-ро дар як система медиҳад. Аз amoCRM даст кашидан ҳатмӣ нест: "
      "Bito бо amoCRM интегратсия дорад — воронкаи фурӯш дар amoCRM, мол, анбор ва пул дар Bito.\n"
      "💬 «amoCRM мизоҷро меёбад, Bito бошад тамоми ҳисоби баъди фурӯшро мебарад.»",
      "<b>Bito vs amoCRM (Kommo)</b>\n✅ <b>amoCRM strengths:</b> a sales CRM — pipeline, deals, messengers in one window, simple interface; the international version is called Kommo.\n"
      "🚀 <b>Bito advantages:</b> amoCRM does not run stock, POS or finance — Bito gives ERP + POS + CRM in one system. You do not have to drop amoCRM: "
      "Bito integrates with amoCRM — the sales pipeline stays in amoCRM, goods, stock and money in Bito.\n"
      "💬 “amoCRM finds the customer; Bito runs all the accounting after the sale.”",
      more=("integrations", "m_crm", "crm_systems")),

    E("crm_systems", "competitor",
      "crm tizimlari, crm dasturlari, qaysi crm yaxshi, eng yaxshi crm, crm taqqoslash, hubspot, хабспот, salesforce, салесфорс, сейлсфорс, retailcrm, retail crm, ритейлсрм, "
      "hubspot bilan farqi, salesforce bilan farqi, bizda hubspot, bizda salesforce, чем лучше hubspot, чем лучше salesforce, "
      "crm системы, какая crm лучше, сравнение crm, лучшая crm, системаҳои crm, кадом crm беҳтар, best crm, crm comparison",
      ("CRM tizimlari", "CRM-системы", "Системаҳои CRM", "CRM systems"),
      "<b>Mashhur CRM tizimlari</b>\n✅ Har birining kuchli tomoni bor:\n• <b>amoCRM / Kommo</b> — sotuv voronkasi va messenjerlar; kichik va o'rta biznes\n"
      "• <b>Bitrix24</b> — CRM + vazifalar, chat, jamoa ishi\n• <b>HubSpot</b> — marketing, sotuv va servis birga; bazaviy versiyasi bepul\n"
      "• <b>Salesforce</b> — dunyodagi eng yirik CRM; chuqur sozlash, yirik kompaniyalar uchun\n• <b>Odoo CRM</b> — ochiq kodli ERP ichidagi modul\n"
      "• <b>RetailCRM</b> — onlayn do'konlar uchun\n"
      "🚀 <b>Bito:</b> CRM'ning o'zi emas — CRM ichida joylashgan ERP: mijoz → buyurtma → ombor → to'lov → hisobot bitta zanjirda. CRM faqat mijozni yuritadi, ERP — butun biznesni.\n"
      "Qaysi CRM'ni ishlatasiz?",
      "<b>Популярные CRM-системы</b>\n✅ У каждой своя сильная сторона:\n• <b>amoCRM / Kommo</b> — воронка продаж и мессенджеры; малый и средний бизнес\n"
      "• <b>Битрикс24</b> — CRM + задачи, чат, командная работа\n• <b>HubSpot</b> — маркетинг, продажи и сервис вместе; базовая версия бесплатна\n"
      "• <b>Salesforce</b> — крупнейшая CRM в мире; глубокая настройка, для крупных компаний\n• <b>Odoo CRM</b> — модуль внутри ERP с открытым кодом\n"
      "• <b>RetailCRM</b> — для интернет-магазинов\n"
      "🚀 <b>Bito:</b> не просто CRM, а ERP со встроенной CRM: клиент → заказ → склад → оплата → отчёт в одной цепочке. CRM ведёт только клиента, ERP — весь бизнес.\n"
      "Какой CRM пользуетесь?",
      "<b>Системаҳои маъруфи CRM</b>\n✅ Ҳар кадом тарафи қавии худро дорад:\n• <b>amoCRM / Kommo</b> — воронкаи фурӯш ва мессенҷерҳо; тиҷорати хурд ва миёна\n"
      "• <b>Bitrix24</b> — CRM + вазифаҳо, чат, кори даставӣ\n• <b>HubSpot</b> — маркетинг, фурӯш ва хизмат якҷоя; версияи асосӣ ройгон аст\n"
      "• <b>Salesforce</b> — калонтарин CRM дар ҷаҳон; танзими амиқ, барои ширкатҳои калон\n• <b>Odoo CRM</b> — модул дар дохили ERP-и кушодакод\n"
      "• <b>RetailCRM</b> — барои мағозаҳои онлайн\n"
      "🚀 <b>Bito:</b> на танҳо CRM, балки ERP бо CRM-и дарунсохт: мизоҷ → фармоиш → анбор → пардохт → ҳисобот дар як занҷир. CRM танҳо мизоҷро мебарад, ERP — тамоми тиҷоратро.\n"
      "Кадом CRM-ро истифода мебаред?",
      "<b>Popular CRM systems</b>\n✅ Each has its strength:\n• <b>amoCRM / Kommo</b> — sales pipeline and messengers; small and mid-size business\n"
      "• <b>Bitrix24</b> — CRM + tasks, chat, teamwork\n• <b>HubSpot</b> — marketing, sales and service together; the basic version is free\n"
      "• <b>Salesforce</b> — the world's largest CRM; deep customisation, for large companies\n• <b>Odoo CRM</b> — a module inside an open-source ERP\n"
      "• <b>RetailCRM</b> — for online stores\n"
      "🚀 <b>Bito:</b> not just a CRM but an ERP with a built-in CRM: customer → order → stock → payment → report in one chain. A CRM runs only the customer, an ERP runs the whole business.\n"
      "Which CRM do you use?",
      more=("erp_crm", "comp_amocrm", "comp_bitrix24")),

    E("comp_1c_lineup", "competitor",
      "1с розница, 1c roznica, 1c roznitsa, 1с унф, 1c unf, унф, 1с ут, управление торговлей, 1c upravlenie torgovley, 1с erp, 1с бухгалтерия, 1c buxgalteriya, "
      "1с розница bilan farqi, 1c roznica bilan farqi, 1с унф bilan farqi, чем лучше 1с розница, "
      "1с касса, 1с предприятие, 1c predpriyatie, 1с розница или bito, 1с унф или bito, 1c buxgalteriya bilan birga, 1с бухгалтерия вместе с bito",
      ("1C mahsulotlari va Bito", "Продукты 1С и Bito", "Маҳсулотҳои 1С ва Bito", "1C products and Bito"),
      "<b>1C mahsulotlari va Bito</b>\n✅ <b>1C kuchli tomoni:</b> «1С:Предприятие» platformasida ko'p konfiguratsiya: <b>Бухгалтерия</b> (hisob va soliq), <b>Розница</b> (do'kon), "
      "<b>УНФ</b> (kichik biznes), <b>Управление торговлей</b> (savdo), <b>ERP</b> (yirik korxona). Tojikistonda ham buxgalteriya uchun keng tarqalgan, mutaxassislari ko'p.\n"
      "🚀 <b>Bito ustunligi:</b> bulutda va telefonda to'liq ishlaydi, o'rnatish va doimiy dasturchi shart emas; kassa, ombor, nasiya, CRM va BiOne bitta tizimda; xodimlar tez o'rganadi.\n"
      "🤝 <b>Birga ishlatish:</b> buxgalteriya 1C'da qolishi mumkin, savdo va ombor — Bito'da; ulash sxemasini (API yoki eksport) mutaxassis aytadi.\n"
      "💬 «1C — buxgalter uchun. Bito — egasi va sotuvchilar uchun.»",
      "<b>Продукты 1С и Bito</b>\n✅ <b>Сильная сторона 1С:</b> на платформе «1С:Предприятие» много конфигураций: <b>Бухгалтерия</b> (учёт и налоги), <b>Розница</b> (магазин), "
      "<b>УНФ</b> (малый бизнес), <b>Управление торговлей</b> (торговля), <b>ERP</b> (крупное предприятие). В Таджикистане широко используется для бухгалтерии, специалистов много.\n"
      "🚀 <b>Преимущества Bito:</b> полноценно работает в облаке и с телефона, без установки и постоянного программиста; касса, склад, рассрочка, CRM и BiOne в одной системе; сотрудники быстро осваивают.\n"
      "🤝 <b>Вместе:</b> бухгалтерия может остаться в 1С, торговля и склад — в Bito; схему связи (API или выгрузка) подскажет специалист.\n"
      "💬 «1С — для бухгалтера. Bito — для владельца и продавцов.»",
      "<b>Маҳсулотҳои 1С ва Bito</b>\n✅ <b>Тарафи қавии 1С:</b> дар платформаи «1С:Предприятие» конфигуратсияҳои зиёд: <b>Бухгалтерия</b> (ҳисоб ва андоз), <b>Розница</b> (мағоза), "
      "<b>УНФ</b> (тиҷорати хурд), <b>Управление торговлей</b> (савдо), <b>ERP</b> (корхонаи калон). Дар Тоҷикистон барои муҳосибот васеъ истифода мешавад, мутахассисонаш зиёданд.\n"
      "🚀 <b>Бартарии Bito:</b> дар абр ва аз телефон пурра кор мекунад, насб ва барномасози доимӣ лозим нест; хазина, анбор, насия, CRM ва BiOne дар як система; кормандон зуд меомӯзанд.\n"
      "🤝 <b>Якҷоя:</b> муҳосибот метавонад дар 1С монад, савдо ва анбор — дар Bito; нақшаи пайвастро (API ё содирот) мутахассис мегӯяд.\n"
      "💬 «1С — барои муҳосиб. Bito — барои соҳибкор ва фурӯшандагон.»",
      "<b>1C products and Bito</b>\n✅ <b>1C strengths:</b> many configurations on the “1C:Enterprise” platform: <b>Accounting</b> (books and taxes), <b>Retail</b> (shops), "
      "<b>UNF</b> (small business), <b>Trade Management</b>, <b>ERP</b> (large enterprises). Widely used for accounting in Tajikistan too, with many specialists.\n"
      "🚀 <b>Bito advantages:</b> runs fully in the cloud and on a phone, no installation or full-time programmer; POS, stock, instalments, CRM and BiOne in one system; staff learn it fast.\n"
      "🤝 <b>Together:</b> accounting can stay in 1C while sales and stock run in Bito; a specialist will suggest the link (API or export).\n"
      "💬 “1C is for the accountant. Bito is for the owner and the sales team.”",
      more=("o_1c", "migration", "integrations")),

    # ------------------------------------------------------------------ dunyo: ERP
    E("comp_sap", "competitor",
      "sap, сап, sap erp, sap business one, sap b1, s4hana, s/4hana, sap hana, sap bilan farqi, bizda sap, чем лучше sap, у нас sap, sap или bito, sap vs bito",
      ("Bito va SAP", "Bito и SAP", "Bito ва SAP", "Bito vs SAP"),
      "<b>Bito va SAP</b>\n✅ <b>SAP kuchli tomoni:</b> dunyodagi yetakchi ERP (Germaniya): <b>S/4HANA</b> — yirik korxonalar, <b>Business One</b> — kichik va o'rta biznes uchun; "
      "jarayonlar chuqur, global standart, yuqori ishonchlilik.\n"
      "🚀 <b>Bito ustunligi:</b> SAP'ni joriy etish odatda oylar davom etadi va sertifikatlangan konsultantlar talab qiladi; Bito'da POS bir necha kunda, ERP bir necha haftada ishga tushadi; "
      "nasiya, ko'p valyuta, kassa va BiOne qutidan tashqari; mahalliy jamoa qo'llab-quvvatlaydi.\n"
      "💬 «SAP — minglab xodimli korporatsiya uchun. Bito — o'sayotgan kichik va o'rta biznes uchun.»",
      "<b>Bito и SAP</b>\n✅ <b>Сильная сторона SAP:</b> ведущая ERP в мире (Германия): <b>S/4HANA</b> — для крупных предприятий, <b>Business One</b> — для малого и среднего бизнеса; "
      "глубокие процессы, мировой стандарт, высокая надёжность.\n"
      "🚀 <b>Преимущества Bito:</b> внедрение SAP обычно длится месяцами и требует сертифицированных консультантов; в Bito POS запускается за несколько дней, ERP — за несколько недель; "
      "рассрочка, мультивалютность, касса и BiOne «из коробки»; поддержка местной командой.\n"
      "💬 «SAP — для корпорации с тысячами сотрудников. Bito — для растущего малого и среднего бизнеса.»",
      "<b>Bito ва SAP</b>\n✅ <b>Тарафи қавии SAP:</b> ERP-и пешсафи ҷаҳон (Олмон): <b>S/4HANA</b> — барои корхонаҳои калон, <b>Business One</b> — барои тиҷорати хурд ва миёна; "
      "равандҳои амиқ, стандарти ҷаҳонӣ, эътимоднокии баланд.\n"
      "🚀 <b>Бартарии Bito:</b> ҷорӣ кардани SAP одатан моҳҳо давом мекунад ва мушовирони сертификатдорро талаб мекунад; дар Bito POS дар чанд рӯз, ERP дар чанд ҳафта ба кор медарояд; "
      "насия, чандасъора, хазина ва BiOne аз аввал ҳаст; дастаи маҳаллӣ дастгирӣ мекунад.\n"
      "💬 «SAP — барои корпоратсия бо ҳазорон корманд. Bito — барои тиҷорати хурд ва миёнаи рушдёбанда.»",
      "<b>Bito vs SAP</b>\n✅ <b>SAP strengths:</b> the world's leading ERP (Germany): <b>S/4HANA</b> for large enterprises, <b>Business One</b> for small and mid-size business; "
      "deep processes, a global standard, high reliability.\n"
      "🚀 <b>Bito advantages:</b> SAP implementation usually takes months and certified consultants; Bito's POS goes live in a few days and ERP in a few weeks; "
      "instalments, multi-currency, POS and BiOne out of the box; supported by a local team.\n"
      "💬 “SAP is for a corporation with thousands of staff. Bito is for a growing small or mid-size business.”",
      more=("comp_world", "timeline", "scale")),

    E("comp_dynamics_netsuite", "competitor",
      "microsoft dynamics, dynamics 365, business central, navision, навижн, навижен, майкрософт динамикс, динамикс, netsuite, нетсьют, нетсуит, oracle, оракл, oracle netsuite, "
      "dynamics bilan farqi, netsuite bilan farqi, чем лучше dynamics, чем лучше netsuite",
      ("Dynamics 365 va NetSuite", "Dynamics 365 и NetSuite", "Dynamics 365 ва NetSuite", "Dynamics 365 & NetSuite"),
      "<b>Bito va Microsoft Dynamics 365 / Oracle NetSuite</b>\n✅ <b>Kuchli tomoni:</b> xalqaro o'rta va yirik biznes uchun kuchli ERP'lar. Dynamics 365 Business Central (avvalgi Navision) — "
      "Microsoft ekotizimi bilan birga; NetSuite — Oracle'ning bulutli ERP'si, bir nechta kompaniya hisobida kuchli.\n"
      "🚀 <b>Bito ustunligi:</b> ular hamkor-konsultantlar orqali uzoq joriy etiladi va mahalliy talablarga alohida moslashtiriladi; Bito bizning mintaqa uchun tayyor — kassa, nasiya, "
      "ko'p valyuta, BiOne qutidan tashqari, tez ishga tushadi, mahalliy qo'llab-quvvatlash.\n"
      "💬 «Xalqaro korporatsiyaga — Dynamics yoki NetSuite. Mahalliy o'sayotgan biznesga — Bito.»",
      "<b>Bito и Microsoft Dynamics 365 / Oracle NetSuite</b>\n✅ <b>Сильная сторона:</b> мощные ERP для международного среднего и крупного бизнеса. Dynamics 365 Business Central (бывший Navision) — "
      "вместе с экосистемой Microsoft; NetSuite — облачная ERP от Oracle, сильна в учёте нескольких компаний.\n"
      "🚀 <b>Преимущества Bito:</b> их внедряют долго через партнёров-консультантов и отдельно адаптируют к местным требованиям; Bito готов для нашего региона — касса, рассрочка, "
      "мультивалютность, BiOne «из коробки», быстрый запуск, местная поддержка.\n"
      "💬 «Международной корпорации — Dynamics или NetSuite. Растущему местному бизнесу — Bito.»",
      "<b>Bito ва Microsoft Dynamics 365 / Oracle NetSuite</b>\n✅ <b>Тарафи қавӣ:</b> ERP-ҳои тавоно барои тиҷорати миёна ва калони байналмилалӣ. Dynamics 365 Business Central (Navision-и пештара) — "
      "якҷоя бо экосистемаи Microsoft; NetSuite — ERP-и абрии Oracle, дар ҳисоби якчанд ширкат қавӣ.\n"
      "🚀 <b>Бартарии Bito:</b> онҳо тавассути шарикон-мушовирон дер ҷорӣ мешаванд ва ба талаботи маҳаллӣ алоҳида мутобиқ карда мешаванд; Bito барои минтақаи мо тайёр — хазина, насия, "
      "чандасъора, BiOne аз аввал, зуд ба кор медарояд, дастгирии маҳаллӣ.\n"
      "💬 «Ба корпоратсияи байналмилалӣ — Dynamics ё NetSuite. Ба тиҷорати маҳаллии рушдёбанда — Bito.»",
      "<b>Bito vs Microsoft Dynamics 365 / Oracle NetSuite</b>\n✅ <b>Strengths:</b> powerful ERPs for international mid-size and large businesses. Dynamics 365 Business Central (formerly Navision) "
      "works with the Microsoft ecosystem; NetSuite is Oracle's cloud ERP, strong in multi-company accounting.\n"
      "🚀 <b>Bito advantages:</b> they take long to implement through partner consultants and need separate adaptation to local requirements; Bito is ready for our region — POS, instalments, "
      "multi-currency, BiOne out of the box, quick launch, local support.\n"
      "💬 “For an international corporation — Dynamics or NetSuite. For a growing local business — Bito.”",
      more=("comp_world", "comp_sap", "multi_entity")),

    E("comp_zoho", "competitor",
      "zoho, зохо, zoho one, zoho inventory, zoho books, zoho crm, zoho bilan farqi, bizda zoho, чем лучше zoho, у нас zoho",
      ("Bito va Zoho", "Bito и Zoho", "Bito ва Zoho", "Bito vs Zoho"),
      "<b>Bito va Zoho</b>\n✅ <b>Zoho kuchli tomoni:</b> Hindistonning bulutli ilovalar to'plami — Zoho One ichida CRM, Inventory (ombor), Books (buxgalteriya) va o'nlab boshqa ilova; "
      "kichik biznesga mo'ljallangan katta ekotizim.\n"
      "🚀 <b>Bito ustunligi:</b> Zoho'da kassa, ombor va CRM alohida ilovalar — ularni bir-biriga ulash kerak; Bito'da hammasi bitta tizimda; nasiya grafigi, ko'p valyuta, BiOne; "
      "mahalliy jamoa sozlab beradi.\n💬 «Zoho — ko'p ilovali konstruktor. Bito — savdo va ishlab chiqarish uchun tayyor bitta tizim.»",
      "<b>Bito и Zoho</b>\n✅ <b>Сильная сторона Zoho:</b> индийский набор облачных приложений — в Zoho One есть CRM, Inventory (склад), Books (бухгалтерия) и десятки других; "
      "большая экосистема для малого бизнеса.\n"
      "🚀 <b>Преимущества Bito:</b> в Zoho касса, склад и CRM — отдельные приложения, их нужно связывать; в Bito всё в одной системе; график рассрочки, мультивалютность, BiOne; "
      "настраивает местная команда.\n💬 «Zoho — конструктор из многих приложений. Bito — готовая единая система для торговли и производства.»",
      "<b>Bito ва Zoho</b>\n✅ <b>Тарафи қавии Zoho:</b> маҷмӯи барномаҳои абрии Ҳиндустон — дар Zoho One CRM, Inventory (анбор), Books (муҳосибот) ва даҳҳо барномаи дигар; "
      "экосистемаи калон барои тиҷорати хурд.\n"
      "🚀 <b>Бартарии Bito:</b> дар Zoho хазина, анбор ва CRM барномаҳои алоҳидаанд — онҳоро бояд пайваст кард; дар Bito ҳама дар як система; ҷадвали насия, чандасъора, BiOne; "
      "дастаи маҳаллӣ танзим мекунад.\n💬 «Zoho — конструктори бисёрбарнома. Bito — системаи ягонаи тайёр барои савдо ва истеҳсолот.»",
      "<b>Bito vs Zoho</b>\n✅ <b>Zoho strengths:</b> an Indian suite of cloud apps — Zoho One includes CRM, Inventory, Books (accounting) and dozens more; "
      "a big ecosystem aimed at small business.\n"
      "🚀 <b>Bito advantages:</b> in Zoho the POS, stock and CRM are separate apps you have to connect; in Bito everything is one system; instalment schedules, multi-currency, BiOne; "
      "set up by a local team.\n💬 “Zoho is a kit of many apps. Bito is one ready system for trade and production.”",
      more=("comp_world", "comp_odoo", "modular")),

    E("comp_accounting", "competitor",
      "quickbooks, квикбукс, xero, зеро, buxgalteriya dasturi, buxgalteriya dasturi bilan farqi, erp va buxgalteriya farqi, бухгалтерская программа, отличие erp от бухгалтерии, "
      "quickbooks bilan farqi, xero bilan farqi, bizda quickbooks, bizda xero, чем лучше quickbooks, чем лучше xero, "
      "бухгалтерия или erp, барномаи муҳосибӣ, фарқи erp ва муҳосибот, accounting software, erp vs accounting",
      ("Buxgalteriya dasturi va ERP", "Бухгалтерия и ERP", "Муҳосибот ва ERP", "Accounting vs ERP"),
      "<b>Buxgalteriya dasturi va ERP farqi</b>\n✅ Buxgalteriya dasturlari (QuickBooks, Xero, 1С:Бухгалтерия) hisob-kitob, balans va soliq uchun kuchli.\n"
      "• <b>Buxgalteriya</b> — bo'lib o'tgan voqealarni pul ko'rinishida yozadi.\n"
      "• <b>ERP</b> — buxgalteriyani ham qamraydi, lekin ombor, xarid, savdo, ishlab chiqarish va xodimlarni ham real vaqtda boshqaradi.\n"
      "🚀 <b>Bito:</b> boshqaruv ERP'si — kassa, ombor, nasiya, moliya va foyda hisobotlari bitta tizimda. QuickBooks va Xero asosan AQSh va Yevropa uchun, mahalliy talablarga moslashmagan. "
      "Rasmiy soliq hisoboti masalasini mutaxassis aniqlaydi.",
      "<b>Бухгалтерская программа и ERP</b>\n✅ Бухгалтерские программы (QuickBooks, Xero, 1С:Бухгалтерия) сильны в учёте, балансе и налогах.\n"
      "• <b>Бухгалтерия</b> — фиксирует уже случившиеся события в деньгах.\n"
      "• <b>ERP</b> — включает бухгалтерию, но также управляет складом, закупками, продажами, производством и персоналом в реальном времени.\n"
      "🚀 <b>Bito:</b> управленческая ERP — касса, склад, рассрочка, финансы и отчёты о прибыли в одной системе. QuickBooks и Xero рассчитаны в основном на США и Европу и не адаптированы к местным требованиям. "
      "Вопрос официальной налоговой отчётности уточнит специалист.",
      "<b>Барномаи муҳосибӣ ва ERP</b>\n✅ Барномаҳои муҳосибӣ (QuickBooks, Xero, 1С:Бухгалтерия) дар ҳисоб, тавозун ва андоз қавӣ ҳастанд.\n"
      "• <b>Муҳосибот</b> — рӯйдодҳои гузаштаро бо пул сабт мекунад.\n"
      "• <b>ERP</b> — муҳосиботро ҳам дар бар мегирад, вале анбор, харид, фурӯш, истеҳсолот ва кормандонро дар вақти воқеӣ идора мекунад.\n"
      "🚀 <b>Bito:</b> ERP-и идоракунӣ — хазина, анбор, насия, молия ва ҳисоботи фоида дар як система. QuickBooks ва Xero асосан барои ИМА ва Аврупо мебошанд, ба талаботи маҳаллӣ мутобиқ нестанд. "
      "Масъалаи ҳисоботи расмии андозро мутахассис муайян мекунад.",
      "<b>Accounting software vs ERP</b>\n✅ Accounting programs (QuickBooks, Xero, 1C:Accounting) are strong in bookkeeping, balance sheets and taxes.\n"
      "• <b>Accounting</b> records what already happened, in money.\n"
      "• <b>ERP</b> includes accounting but also runs stock, purchasing, sales, production and staff in real time.\n"
      "🚀 <b>Bito:</b> a management ERP — POS, stock, instalments, finance and profit reports in one system. QuickBooks and Xero are built mainly for the US and Europe and not adapted to local requirements. "
      "A specialist will clarify official tax reporting.",
      more=("comp_1c_lineup", "m_finance", "fiscal")),

    # ------------------------------------------------------------------ dunyo: POS va ochiq kod
    E("comp_global_pos", "competitor",
      "square, square pos, shopify, shopify pos, lightspeed, toast pos, clover pos, clover, vend, revel, сквер, шопифай, лайтспид, кловер, "
      "clover bilan farqi, bizda clover, чем лучше clover, toast bilan farqi, bizda toast, чем лучше toast, bizda square, bizda shopify, "
      "square bilan farqi, shopify bilan farqi, чем лучше shopify, чем лучше square, чем лучше lightspeed",
      ("Xalqaro POS tizimlari", "Зарубежные POS-системы", "POS-ҳои хориҷӣ", "Global POS systems"),
      "<b>Bito va xalqaro POS'lar</b> (Square, Shopify POS, Lightspeed, Toast, Clover)\n✅ <b>Kuchli tomoni:</b> chiroyli va qulay, to'lov qabul qilish bilan birga, katta ilovalar do'koni; "
      "Shopify — onlayn do'kon bilan, Toast — restoranlar uchun, Lightspeed — chakana savdo va restoran.\n"
      "🚀 <b>Bito ustunligi:</b> ular asosan AQSh, Kanada va Yevropa uchun yaratilgan — mahalliy to'lov tizimlari, soliq talablari va tillar qo'llab-quvvatlanmasligi mumkin; "
      "Bito bizning mintaqa uchun: kassa + to'liq ERP, nasiya, ko'p valyuta, BiOne, mahalliy jamoa.\n"
      "💬 «Ular o'z mamlakatida zo'r. Bizning bozorda esa mahalliy sharoitni biladigan tizim kerak.»",
      "<b>Bito и зарубежные POS</b> (Square, Shopify POS, Lightspeed, Toast, Clover)\n✅ <b>Сильная сторона:</b> красивые и удобные, приём платежей в комплекте, большие магазины приложений; "
      "Shopify — вместе с интернет-магазином, Toast — для ресторанов, Lightspeed — розница и рестораны.\n"
      "🚀 <b>Преимущества Bito:</b> они созданы в основном для США, Канады и Европы — местные платёжные системы, налоговые требования и языки могут не поддерживаться; "
      "Bito — для нашего региона: касса + полноценная ERP, рассрочка, мультивалютность, BiOne, местная команда.\n"
      "💬 «В своих странах они отличные. На нашем рынке нужна система, которая знает местные условия.»",
      "<b>Bito ва POS-ҳои хориҷӣ</b> (Square, Shopify POS, Lightspeed, Toast, Clover)\n✅ <b>Тарафи қавӣ:</b> зебо ва қулай, қабули пардохт дар маҷмӯъ, мағозаҳои калони барномаҳо; "
      "Shopify — якҷоя бо мағозаи онлайн, Toast — барои тарабхонаҳо, Lightspeed — савдои чакана ва тарабхона.\n"
      "🚀 <b>Бартарии Bito:</b> онҳо асосан барои ИМА, Канада ва Аврупо сохта шудаанд — системаҳои пардохти маҳаллӣ, талаботи андоз ва забонҳо шояд дастгирӣ нашаванд; "
      "Bito барои минтақаи мо: хазина + ERP-и пурра, насия, чандасъора, BiOne, дастаи маҳаллӣ.\n"
      "💬 «Дар кишвари худ онҳо олӣ ҳастанд. Дар бозори мо системае лозим аст, ки шароити маҳаллиро медонад.»",
      "<b>Bito vs global POS systems</b> (Square, Shopify POS, Lightspeed, Toast, Clover)\n✅ <b>Strengths:</b> polished and easy, payments built in, large app stores; "
      "Shopify pairs with an online store, Toast is for restaurants, Lightspeed covers retail and restaurants.\n"
      "🚀 <b>Bito advantages:</b> they are built mainly for the US, Canada and Europe — local payment systems, tax rules and languages may not be supported; "
      "Bito is for our region: POS + full ERP, instalments, multi-currency, BiOne, a local team.\n"
      "💬 “They are great in their home countries. Our market needs a system that knows local conditions.”",
      more=("comp_world", "comp_loyverse", "m_pos")),

    E("comp_loyverse", "competitor",
      "loyverse, лойверс, лоиверс, loyverse pos, loyverse bilan farqi, bizda loyverse, у нас loyverse, чем лучше loyverse, мо loyverse дорем",
      ("Bito va Loyverse", "Bito и Loyverse", "Bito ва Loyverse", "Bito vs Loyverse"),
      "<b>Bito va Loyverse</b>\n✅ <b>Loyverse kuchli tomoni:</b> kichik do'kon va kafelar uchun bepul boshlanadigan POS ilovasi; telefon va planshetda ishlaydi, oddiy, dunyo bo'ylab mashhur; "
      "kengaytirilgan ombor va xodimlar hisobi — pullik qo'shimchalar.\n"
      "🚀 <b>Bito ustunligi:</b> to'liq ERP — ta'minot, ishlab chiqarish, distribyutsiya, moliya, CRM; nasiya grafigi va ko'p valyuta; BiOne keshbek ilovasi; "
      "mahalliy jamoa joriy etib, o'rgatadi; biznes o'sganda dastur almashtirish shart emas.\n"
      "💬 «Loyverse — birinchi kassa uchun yaxshi start. Bito — o'sishga tayyor biznes uchun.»",
      "<b>Bito и Loyverse</b>\n✅ <b>Сильная сторона Loyverse:</b> бесплатное для старта POS-приложение для небольших магазинов и кафе; работает на телефоне и планшете, простое, популярно во всём мире; "
      "расширенный склад и учёт сотрудников — платные дополнения.\n"
      "🚀 <b>Преимущества Bito:</b> полноценная ERP — снабжение, производство, дистрибуция, финансы, CRM; график рассрочки и мультивалютность; приложение кешбэка BiOne; "
      "местная команда внедряет и обучает; при росте бизнеса программу менять не нужно.\n"
      "💬 «Loyverse — хороший старт для первой кассы. Bito — для бизнеса, готового расти.»",
      "<b>Bito ва Loyverse</b>\n✅ <b>Тарафи қавии Loyverse:</b> барномаи POS барои мағоза ва қаҳвахонаҳои хурд, ки ройгон оғоз мешавад; дар телефон ва планшет кор мекунад, содда, дар ҷаҳон маъруф; "
      "анбори васеъ ва ҳисоби кормандон — иловаҳои пулакӣ.\n"
      "🚀 <b>Бартарии Bito:</b> ERP-и пурра — таъминот, истеҳсолот, дистрибутсия, молия, CRM; ҷадвали насия ва чандасъора; барномаи кэшбэки BiOne; "
      "дастаи маҳаллӣ ҷорӣ мекунад ва меомӯзонад; ҳангоми рушди тиҷорат барномаро иваз кардан лозим нест.\n"
      "💬 «Loyverse — оғози хуб барои хазинаи аввал. Bito — барои тиҷорати ба рушд омода.»",
      "<b>Bito vs Loyverse</b>\n✅ <b>Loyverse strengths:</b> a POS app for small shops and cafes that is free to start; runs on phones and tablets, simple, popular worldwide; "
      "advanced stock and staff management are paid add-ons.\n"
      "🚀 <b>Bito advantages:</b> a full ERP — purchasing, production, distribution, finance, CRM; instalment schedules and multi-currency; the BiOne cashback app; "
      "a local team implements and trains; no need to switch software as you grow.\n"
      "💬 “Loyverse is a good start for a first till. Bito is for a business ready to grow.”",
      more=("comp_cheap_pos", "growth", "m_pos")),

    E("comp_erpnext", "competitor",
      "erpnext, erp next, ерпнекст, frappe, dolibarr, долибарр, ochiq kodli erp, open source erp, erp с открытым кодом, erp-и кушодакод, erpnext bilan farqi, чем лучше erpnext",
      ("Ochiq kodli ERP'lar", "ERP с открытым кодом", "ERP-ҳои кушодакод", "Open-source ERP"),
      "<b>Bito va ochiq kodli ERP'lar</b> (ERPNext, Dolibarr)\n✅ <b>Kuchli tomoni:</b> litsenziyasi bepul, kodi ochiq — xohlaganingizcha o'zgartirasiz; "
      "ERPNext (Hindiston, Frappe) — to'liq ERP, Dolibarr (Fransiya) — kichik biznes uchun ERP/CRM.\n"
      "🚀 <b>Bito ustunligi:</b> ochiq kodli tizim o'z serveringiz, dasturchi va lokalizatsiya talab qiladi — asosiy xarajat litsenziyada emas, joriy etish va qo'llab-quvvatlashda; "
      "Bito tayyor bulutli tizim: kassa, nasiya, ko'p valyuta, BiOne qutidan tashqari, mahalliy jamoa sozlab beradi.\n"
      "💬 «Bepul kod — bepul tizim degani emas. Bito bilan dasturchi yollash shart emas.»",
      "<b>Bito и ERP с открытым кодом</b> (ERPNext, Dolibarr)\n✅ <b>Сильная сторона:</b> лицензия бесплатна, код открыт — меняете как хотите; "
      "ERPNext (Индия, Frappe) — полноценная ERP, Dolibarr (Франция) — ERP/CRM для малого бизнеса.\n"
      "🚀 <b>Преимущества Bito:</b> открытой системе нужны свой сервер, программист и локализация — основные затраты не в лицензии, а во внедрении и поддержке; "
      "Bito — готовая облачная система: касса, рассрочка, мультивалютность, BiOne «из коробки», настраивает местная команда.\n"
      "💬 «Бесплатный код — не значит бесплатная система. С Bito нанимать программиста не нужно.»",
      "<b>Bito ва ERP-ҳои кушодакод</b> (ERPNext, Dolibarr)\n✅ <b>Тарафи қавӣ:</b> литсензия ройгон, код кушода — ҳар тавр хоҳед тағйир медиҳед; "
      "ERPNext (Ҳиндустон, Frappe) — ERP-и пурра, Dolibarr (Фаронса) — ERP/CRM барои тиҷорати хурд.\n"
      "🚀 <b>Бартарии Bito:</b> системаи кушодакод сервери худ, барномасоз ва маҳаллисозиро талаб мекунад — хароҷоти асосӣ на дар литсензия, балки дар ҷорӣ кардан ва дастгирӣ; "
      "Bito системаи абрии тайёр аст: хазина, насия, чандасъора, BiOne аз аввал, дастаи маҳаллӣ танзим мекунад.\n"
      "💬 «Коди ройгон маънои системаи ройгонро надорад. Бо Bito барномасоз киро кардан лозим нест.»",
      "<b>Bito vs open-source ERP</b> (ERPNext, Dolibarr)\n✅ <b>Strengths:</b> free licence, open code you can change as you like; "
      "ERPNext (India, Frappe) is a full ERP, Dolibarr (France) an ERP/CRM for small business.\n"
      "🚀 <b>Bito advantages:</b> an open-source system needs your own server, a programmer and localisation — the main cost is implementation and support, not the licence; "
      "Bito is a ready cloud system: POS, instalments, multi-currency, BiOne out of the box, set up by a local team.\n"
      "💬 “Free code does not mean a free system. With Bito you do not need to hire a programmer.”",
      more=("comp_odoo", "comp_world", "o_own_soft")),

    # ------------------------------------------------------------------ mintaqa: Qozog'iston, O'zbekiston
    E("comp_kz", "competitor",
      "wipon, випон, umag, юмаг, умаг, rekassa, рекасса, webkassa, вебкасса, prosklad, просклад, qozog'iston dasturlari, "
      "wipon bilan farqi, umag bilan farqi, bizda wipon, bizda umag, чем лучше wipon, чем лучше umag, "
      "paloma365, палома365, paloma365 bilan farqi, чем лучше paloma365, "
      "казахстанские программы, программы казахстана, барномаҳои қазоқистон, kazakhstan software",
      ("Qozog'iston dasturlari", "Программы Казахстана", "Барномаҳои Қазоқистон", "Kazakhstan software"),
      "<b>Bito va Qozog'iston dasturlari</b> (Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365)\n✅ <b>Kuchli tomoni:</b> Qozog'iston onlayn-kassa va OFD talablariga tayyor, oddiy va tez boshlanadi; "
      "Wipon — 1C va ProSklad bilan integratsiya, Umag — kassa va ombor hisobi, Kaspi — to'lov ekotizimi.\n"
      "🚀 <b>Bito ustunligi:</b> ular Qozog'iston soliq tizimiga bog'langan; Bito Tojikiston, O'zbekiston va Qozog'istonda ishlaydi — kassa + to'liq ERP, nasiya, ko'p valyuta va BiOne bitta tizimda, "
      "mahalliy jamoa sozlab beradi.\n💬 «Qozog'iston kassasi — Qozog'iston uchun. Bito — mintaqadagi biznesingizni bitta tizimda boshqarish uchun.»",
      "<b>Bito и программы Казахстана</b> (Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365)\n✅ <b>Сильная сторона:</b> готовы к требованиям Казахстана по онлайн-кассам и ОФД, простой и быстрый старт; "
      "Wipon — интеграция с 1С и ProSklad, Umag — касса и складской учёт, Kaspi — платёжная экосистема.\n"
      "🚀 <b>Преимущества Bito:</b> они завязаны на налоговую систему Казахстана; Bito работает в Таджикистане, Узбекистане и Казахстане — касса + полноценная ERP, рассрочка, мультивалютность и BiOne в одной системе, "
      "настраивает местная команда.\n💬 «Казахстанская касса — для Казахстана. Bito — чтобы вести ваш бизнес в регионе в одной системе.»",
      "<b>Bito ва барномаҳои Қазоқистон</b> (Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365)\n✅ <b>Тарафи қавӣ:</b> ба талаботи Қазоқистон оид ба хазинаҳои онлайн ва ОФД тайёранд, оғози содда ва зуд; "
      "Wipon — интегратсия бо 1С ва ProSklad, Umag — хазина ва ҳисоби анбор, Kaspi — экосистемаи пардохт.\n"
      "🚀 <b>Бартарии Bito:</b> онҳо ба низоми андози Қазоқистон вобастаанд; Bito дар Тоҷикистон, Ӯзбекистон ва Қазоқистон кор мекунад — хазина + ERP-и пурра, насия, чандасъора ва BiOne дар як система, "
      "дастаи маҳаллӣ танзим мекунад.\n💬 «Хазинаи Қазоқистон — барои Қазоқистон. Bito — барои идораи тиҷорати шумо дар минтақа дар як система.»",
      "<b>Bito vs Kazakhstan software</b> (Wipon, Umag, reKassa, Webkassa, ProSklad, Paloma365)\n✅ <b>Strengths:</b> ready for Kazakhstan's online-till and fiscal data operator rules, simple and quick to start; "
      "Wipon integrates with 1C and ProSklad, Umag covers the till and stock, Kaspi is a payments ecosystem.\n"
      "🚀 <b>Bito advantages:</b> they are tied to Kazakhstan's tax system; Bito works in Tajikistan, Uzbekistan and Kazakhstan — POS + full ERP, instalments, multi-currency and BiOne in one system, "
      "set up by a local team.\n💬 “A Kazakh till is for Kazakhstan. Bito runs your business across the region in one system.”",
      more=("comp_russia", "where", "comp_cheap_pos")),

    E("comp_zifra", "competitor",
      "zifra, зифра, zifra pos, zifra bilan farqi, bizda zifra, zifra ishlataman, у нас зифра, у нас zifra, чем лучше zifra, inware, reca by inware",
      ("Bito va Zifra", "Bito и Zifra", "Bito ва Zifra", "Bito vs Zifra"),
      "<b>Bito va Zifra</b>\n✅ <b>Zifra kuchli tomoni:</b> O'zbekistonda (INWARE, Andijon; Reca nomi bilan ham) yaratilgan savdo va xizmat ko'rsatishni avtomatlashtirish dasturi — "
      "kassa va savdo hisobi, onlayn va oflayn sotuv; mahalliy texnik yordam.\n"
      "🚀 <b>Bito ustunligi:</b> Zifra savdo va xizmatga mo'ljallangan, ishlab chiqarish funksiyalarisiz; Bito'da kassa bilan birga ishlab chiqarish, distribyutsiya, moliya, CRM, "
      "nasiya grafigi, ko'p valyuta va BiOne bor; Bito Tojikistonda ham ishlaydi.\n"
      "💬 «Oddiy savdo uchun Zifra yetadi. Biznes kengaysa — Bito'da dastur almashtirmasdan o'sasiz.»\n<i>Zifra haqida ochiq ma'lumot kam — aniq taqqoslashni mutaxassis beradi.</i>",
      "<b>Bito и Zifra</b>\n✅ <b>Сильная сторона Zifra:</b> программа автоматизации торговли и услуг из Узбекистана (INWARE, Андижан; также под названием Reca) — "
      "касса и учёт продаж, онлайн- и офлайн-продажи; местная техподдержка.\n"
      "🚀 <b>Преимущества Bito:</b> Zifra рассчитана на торговлю и услуги, без функций производства; в Bito вместе с кассой есть производство, дистрибуция, финансы, CRM, "
      "график рассрочки, мультивалютность и BiOne; Bito работает и в Таджикистане.\n"
      "💬 «Для простой торговли Zifra хватит. Когда бизнес расширится — в Bito вы растёте без смены программы.»\n<i>Открытой информации о Zifra мало — точное сравнение даст специалист.</i>",
      "<b>Bito ва Zifra</b>\n✅ <b>Тарафи қавии Zifra:</b> барномаи худкорсозии савдо ва хизматрасонӣ аз Ӯзбекистон (INWARE, Андиҷон; бо номи Reca ҳам) — "
      "хазина ва ҳисоби фурӯш, фурӯши онлайн ва офлайн; дастгирии техникии маҳаллӣ.\n"
      "🚀 <b>Бартарии Bito:</b> Zifra барои савдо ва хизматрасонӣ пешбинӣ шудааст, бе функсияҳои истеҳсолот; дар Bito бо хазина истеҳсолот, дистрибутсия, молия, CRM, "
      "ҷадвали насия, чандасъора ва BiOne ҳаст; Bito дар Тоҷикистон ҳам кор мекунад.\n"
      "💬 «Барои савдои оддӣ Zifra басанда аст. Вақте тиҷорат васеъ шавад — дар Bito бе иваз кардани барнома рушд мекунед.»\n<i>Дар бораи Zifra маълумоти кушода кам аст — муқоисаи дақиқро мутахассис медиҳад.</i>",
      "<b>Bito vs Zifra</b>\n✅ <b>Zifra strengths:</b> a trade and services automation program from Uzbekistan (INWARE, Andijan; also sold as Reca) — "
      "till and sales accounting, online and offline sales; local technical support.\n"
      "🚀 <b>Bito advantages:</b> Zifra targets trade and services, without production features; Bito adds production, distribution, finance, CRM, "
      "instalment schedules, multi-currency and BiOne to the till; Bito also works in Tajikistan.\n"
      "💬 “For simple trade Zifra is enough. When the business expands, Bito lets you grow without switching software.”\n<i>There is little public information about Zifra — a specialist will give an exact comparison.</i>",
      more=("comp_uz_other", "comp_cheap_pos", "growth")),

    E("comp_uz_other", "competitor",
      "o'zbekiston dasturlari, o'zbek dasturlari, uzbek dasturlari, узбекские программы, программы узбекистана, барномаҳои ӯзбекистон, uzbekistan software, "
      "x2pos, busoft, бусофт, mirasoft, мирасофт, mirasoft erp, mirasoft bilan farqi, bizda mirasoft, чем лучше mirasoft, "
      "multikassa, мультикасса, multikassa bilan farqi, чем лучше multikassa",
      ("O'zbekiston dasturlari", "Программы Узбекистана", "Барномаҳои Ӯзбекистон", "Uzbekistan software"),
      "<b>O'zbekiston dasturlari</b>\n✅ Mahalliy bozor kuchli va raqobatli: <b>Billz</b>, <b>Smartup</b>, <b>Regos</b>, <b>mDokon</b>, <b>RAOS</b>, <b>PosPoint</b>, <b>Optimo</b>, "
      "<b>BirLiy</b>, <b>Zifra</b>, shuningdek x2pos, Busoft, Mirasoft ERP, Multikassa — har biri o'z segmentida yaxshi.\n"
      "🚀 <b>Bito farqi:</b> ko'pchiligi kassa yoki savdo hisobi bilan cheklanadi; Bito — kassa + to'liq ERP + CRM + BiOne bitta platformada, 2 000 dan ortiq kompaniya ishlatadi, "
      "Tojikiston va Qozog'istonda ham ishlaydi.\nQaysi biri bilan solishtiraylik? Har biri haqida alohida aytaman.",
      "<b>Программы Узбекистана</b>\n✅ Местный рынок сильный и конкурентный: <b>Billz</b>, <b>Smartup</b>, <b>Regos</b>, <b>mDokon</b>, <b>RAOS</b>, <b>PosPoint</b>, <b>Optimo</b>, "
      "<b>BirLiy</b>, <b>Zifra</b>, а также x2pos, Busoft, Mirasoft ERP, Multikassa — каждая хороша в своём сегменте.\n"
      "🚀 <b>Отличие Bito:</b> большинство ограничено кассой или торговым учётом; Bito — касса + полноценная ERP + CRM + BiOne на одной платформе, им пользуются более 2 000 компаний, "
      "работает также в Таджикистане и Казахстане.\nС какой сравним? Расскажу про каждую отдельно.",
      "<b>Барномаҳои Ӯзбекистон</b>\n✅ Бозори маҳаллӣ қавӣ ва рақобатнок аст: <b>Billz</b>, <b>Smartup</b>, <b>Regos</b>, <b>mDokon</b>, <b>RAOS</b>, <b>PosPoint</b>, <b>Optimo</b>, "
      "<b>BirLiy</b>, <b>Zifra</b>, инчунин x2pos, Busoft, Mirasoft ERP, Multikassa — ҳар кадом дар сегменти худ хуб аст.\n"
      "🚀 <b>Фарқи Bito:</b> аксарашон бо хазина ё ҳисоби савдо маҳдуданд; Bito — хазина + ERP-и пурра + CRM + BiOne дар як платформа, зиёда аз 2 000 ширкат истифода мебарад, "
      "дар Тоҷикистон ва Қазоқистон ҳам кор мекунад.\nБо кадомаш муқоиса кунем? Дар бораи ҳар кадом алоҳида мегӯям.",
      "<b>Uzbekistan software</b>\n✅ A strong, competitive local market: <b>Billz</b>, <b>Smartup</b>, <b>Regos</b>, <b>mDokon</b>, <b>RAOS</b>, <b>PosPoint</b>, <b>Optimo</b>, "
      "<b>BirLiy</b>, <b>Zifra</b>, plus x2pos, Busoft, Mirasoft ERP, Multikassa — each is good in its segment.\n"
      "🚀 <b>How Bito differs:</b> most are limited to the till or trade accounting; Bito is POS + full ERP + CRM + BiOne on one platform, used by over 2 000 companies, "
      "and also works in Tajikistan and Kazakhstan.\nWhich one shall we compare? I can cover each separately.",
      more=("comp_billz", "comp_smartup", "comp_zifra")),

    # ------------------------------------------------------------------ foydalanuvchi fayllaridan: tanlash va tizim turlari
    E("which_system", "product",
      "qaysi tizim kerak, qaysi tizim qachon kerak, qanday tizim kerak, menga qanday tizim kerak, menga qaysi tizim kerak, qaysi vaziyatda qaysi tizim, biznesimga qaysi tizim, "
      "какая система нужна, какая система мне нужна, какую систему выбрать, кадом система лозим, ба тиҷорати ман кадом система, which system do i need, what system do i need",
      ("Qaysi tizim kerak?", "Какая система нужна?", "Кадом система лозим?", "Which system do I need?"),
      "<b>Qaysi vaziyatda qaysi tizim kerak?</b>\n• Mijoz so'rovlari yo'qolyapti → <b>CRM</b>\n• Ombor qoldig'i, buyurtma va pul hisobi tartibsiz → <b>ERP</b>\n"
      "• Do'konda kassa va chek kerak → <b>POS</b>\n• Qo'ng'iroq va yozishmalar bitta joyda bo'lsin → CRM + telefoniya/messenjer\n"
      "• Hisobotlar o'zi tayyor bo'lsin → <b>BI</b> (dashboard)\n• Hammasi bitta tizimda bo'lsin → CRM moduli bor <b>ERP</b>\n"
      "✅ <b>Bito'da:</b> POS, ERP, CRM, hisobotlar va vazifalar bitta platformada — alohida dasturlarni ulash shart emas.\nSizda qaysi muammo bor? Aytsangiz, aniq tavsiya beraman.",
      "<b>Какая система нужна в какой ситуации?</b>\n• Заявки клиентов теряются → <b>CRM</b>\n• Остатки, заказы и деньги в беспорядке → <b>ERP</b>\n"
      "• В магазине нужны касса и чек → <b>POS</b>\n• Звонки и переписка в одном месте → CRM + телефония/мессенджеры\n"
      "• Отчёты должны собираться сами → <b>BI</b> (дашборд)\n• Всё в одной системе → <b>ERP</b> с модулем CRM\n"
      "✅ <b>В Bito:</b> POS, ERP, CRM, отчёты и задачи на одной платформе — связывать отдельные программы не нужно.\nКакая у вас проблема? Скажите — дам точную рекомендацию.",
      "<b>Дар кадом вазъият кадом система лозим аст?</b>\n• Дархостҳои мизоҷон гум мешаванд → <b>CRM</b>\n• Бақияи анбор, фармоиш ва ҳисоби пул бетартибанд → <b>ERP</b>\n"
      "• Дар мағоза хазина ва чек лозим аст → <b>POS</b>\n• Зангҳо ва мукотиба дар як ҷо бошанд → CRM + телефония/мессенҷер\n"
      "• Ҳисоботҳо худ ба худ тайёр шаванд → <b>BI</b> (дашборд)\n• Ҳама дар як система бошад → <b>ERP</b> бо модули CRM\n"
      "✅ <b>Дар Bito:</b> POS, ERP, CRM, ҳисоботҳо ва вазифаҳо дар як платформа — барномаҳои алоҳидаро пайваст кардан лозим нест.\nМушкили шумо чист? Гӯед — тавсияи дақиқ медиҳам.",
      "<b>Which system for which situation?</b>\n• Customer requests get lost → <b>CRM</b>\n• Stock, orders and money are a mess → <b>ERP</b>\n"
      "• The shop needs a till and receipts → <b>POS</b>\n• Calls and chats in one place → CRM + telephony/messengers\n"
      "• Reports should build themselves → <b>BI</b> (dashboard)\n• Everything in one system → an <b>ERP</b> with a CRM module\n"
      "✅ <b>In Bito:</b> POS, ERP, CRM, reports and tasks on one platform — no need to connect separate programs.\nWhat is your problem? Tell me and I will give an exact recommendation.",
      more=("fit_test", "products", "erp_crm")),

    E("comp_choose", "product",
      "dastur tanlash, dastur qanday tanlanadi, dastur tanlashda nimaga qarash kerak, tanlash mezonlari, erp tanlash, pos tanlash, "
      "как выбрать программу, как выбрать erp, критерии выбора, на что смотреть при выборе программы, "
      "чӣ тавр барнома интихоб кунем, интихоби барнома, how to choose erp, how to choose software",
      ("Dastur qanday tanlanadi?", "Как выбрать программу?", "Барномаро чӣ тавр интихоб кунем?", "How to choose software"),
      "<b>Dastur tanlashda nimalarga qarash kerak?</b>\n1. <b>Maqsad:</b> faqat kassa yoki butun biznes? — Bito ikkalasini qamraydi.\n"
      "2. <b>Mijoz kanallari:</b> Telegram, Instagram, sayt — Bito'da lid manbalari va Telegram-botlar bor.\n"
      "3. <b>Integratsiya:</b> to'lov, telefoniya, boshqa dasturlar — ochiq API va webhook.\n4. <b>Til va yordam:</b> mahalliy jamoa sozlab, o'rgatadi.\n"
      "5. <b>Narx modeli:</b> obuna shartlari biznesingiz auditidan keyin aytiladi.\n6. <b>Joriy etish muddati:</b> POS — bir necha kun, ERP — bir necha hafta.\n"
      "7. <b>Xavfsizlik:</b> ma'lumot qayerda saqlanadi, zaxira nusxa bormi — mutaxassisdan so'rang.\n✅ Maslahat: tanlashdan oldin demo'da o'z jarayoningizni sinab ko'ring.",
      "<b>На что смотреть при выборе программы?</b>\n1. <b>Цель:</b> только касса или весь бизнес? — Bito покрывает и то, и другое.\n"
      "2. <b>Каналы клиентов:</b> Telegram, Instagram, сайт — в Bito есть источники лидов и Telegram-боты.\n"
      "3. <b>Интеграции:</b> оплата, телефония, другие программы — открытый API и вебхуки.\n4. <b>Язык и поддержка:</b> настраивает и обучает местная команда.\n"
      "5. <b>Модель цены:</b> условия подписки называются после аудита вашего бизнеса.\n6. <b>Срок внедрения:</b> POS — несколько дней, ERP — несколько недель.\n"
      "7. <b>Безопасность:</b> где хранятся данные, есть ли резервные копии — спросите специалиста.\n✅ Совет: перед выбором проверьте свой процесс на демо.",
      "<b>Ҳангоми интихоби барнома ба чӣ бояд нигоҳ кард?</b>\n1. <b>Мақсад:</b> танҳо хазина ё тамоми тиҷорат? — Bito ҳардуро фаро мегирад.\n"
      "2. <b>Каналҳои мизоҷон:</b> Telegram, Instagram, сайт — дар Bito манбаъҳои лид ва Telegram-ботҳо ҳастанд.\n"
      "3. <b>Интегратсия:</b> пардохт, телефония, барномаҳои дигар — API-и кушода ва вебҳук.\n4. <b>Забон ва дастгирӣ:</b> дастаи маҳаллӣ танзим мекунад ва меомӯзонад.\n"
      "5. <b>Модели нарх:</b> шартҳои обуна пас аз аудити тиҷорати шумо гуфта мешаванд.\n6. <b>Мӯҳлати ҷорӣ кардан:</b> POS — чанд рӯз, ERP — чанд ҳафта.\n"
      "7. <b>Амният:</b> маълумот дар куҷо нигоҳ дошта мешавад, нусхаи эҳтиётӣ ҳаст — аз мутахассис пурсед.\n✅ Маслиҳат: пеш аз интихоб раванди худро дар демо санҷед.",
      "<b>What to look at when choosing software?</b>\n1. <b>Goal:</b> just a till or the whole business? — Bito covers both.\n"
      "2. <b>Customer channels:</b> Telegram, Instagram, website — Bito has lead sources and Telegram bots.\n"
      "3. <b>Integrations:</b> payments, telephony, other programs — open API and webhooks.\n4. <b>Language and support:</b> a local team sets it up and trains you.\n"
      "5. <b>Pricing model:</b> subscription terms are given after an audit of your business.\n6. <b>Implementation time:</b> POS — a few days, ERP — a few weeks.\n"
      "7. <b>Security:</b> where data is stored and whether there are backups — ask a specialist.\n✅ Tip: test your own process in a demo before choosing.",
      more=("trial_demo", "timeline", "security")),

    E("system_types", "about",
      "wms nima, wms, hrm nima, hrm, hris, bi nima, business intelligence, helpdesk, helpdesk nima, tiket tizimi, ip telefoniya, pbx, marketing avtomatizatsiyasi, saas nima, saas, "
      "что такое wms, что такое bi, что такое helpdesk, что такое saas, что такое hrm, wms чист, saas чист, what is wms, what is saas, what is bi",
      ("Tizim turlari: WMS, BI, SaaS", "Типы систем: WMS, BI, SaaS", "Навъҳои система: WMS, BI, SaaS", "System types: WMS, BI, SaaS"),
      "<b>Biznes tizimlari turlari</b>\n• <b>WMS</b> — ombor boshqaruvi: joylashuv, kirim-chiqim, inventarizatsiya\n• <b>HRM</b> — xodimlar: ish vaqti, oylik, baholash\n"
      "• <b>BI</b> — ma'lumotdan hisobot va grafiklar (dashboard)\n• <b>Helpdesk</b> — mijoz murojaatlarini tiket qilib yuritish\n"
      "• <b>IP-telefoniya (PBX)</b> — qo'ng'iroqlar, yozib olish, CRM bilan bog'lash\n• <b>SaaS</b> — dasturni obuna bilan internet orqali ishlatish\n"
      "• <b>Marketing avtomatizatsiyasi</b> — SMS/e-mail, kampaniyalar\n"
      "✅ <b>Bito'da:</b> ombor, xodimlar va oylik, hisobotlar va analitika, vazifalar, marketing va keshbek — bitta SaaS platformada.",
      "<b>Типы бизнес-систем</b>\n• <b>WMS</b> — управление складом: размещение, приход-расход, инвентаризация\n• <b>HRM</b> — персонал: рабочее время, зарплата, оценка\n"
      "• <b>BI</b> — отчёты и графики из данных (дашборды)\n• <b>Helpdesk</b> — обращения клиентов в виде тикетов\n"
      "• <b>IP-телефония (АТС)</b> — звонки, запись, связь с CRM\n• <b>SaaS</b> — программа по подписке через интернет\n"
      "• <b>Автоматизация маркетинга</b> — SMS/e-mail, кампании\n"
      "✅ <b>В Bito:</b> склад, персонал и зарплата, отчёты и аналитика, задачи, маркетинг и кешбэк — на одной SaaS-платформе.",
      "<b>Навъҳои системаҳои тиҷоратӣ</b>\n• <b>WMS</b> — идораи анбор: ҷойгиркунӣ, воридот ва содирот, бақиягирӣ\n• <b>HRM</b> — кормандон: вақти корӣ, музди меҳнат, баҳодиҳӣ\n"
      "• <b>BI</b> — ҳисобот ва графикҳо аз маълумот (дашборд)\n• <b>Helpdesk</b> — муроҷиатҳои мизоҷон ҳамчун тикет\n"
      "• <b>IP-телефония (АТС)</b> — зангҳо, сабт, пайваст бо CRM\n• <b>SaaS</b> — барнома бо обуна тавассути интернет\n"
      "• <b>Худкорсозии маркетинг</b> — SMS/e-mail, маъракаҳо\n"
      "✅ <b>Дар Bito:</b> анбор, кормандон ва музди меҳнат, ҳисобот ва таҳлил, вазифаҳо, маркетинг ва кэшбэк — дар як платформаи SaaS.",
      "<b>Types of business systems</b>\n• <b>WMS</b> — warehouse management: locations, receipts and issues, stock counts\n• <b>HRM</b> — staff: working time, payroll, reviews\n"
      "• <b>BI</b> — reports and charts from data (dashboards)\n• <b>Helpdesk</b> — customer requests handled as tickets\n"
      "• <b>IP telephony (PBX)</b> — calls, recording, CRM link\n• <b>SaaS</b> — software by subscription over the internet\n"
      "• <b>Marketing automation</b> — SMS/e-mail, campaigns\n"
      "✅ <b>In Bito:</b> stock, staff and payroll, reports and analytics, tasks, marketing and cashback — on one SaaS platform.",
      more=("glossary", "which_system", "m_analytics")),
]
