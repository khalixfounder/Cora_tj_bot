"""Raqobatchilar bilan solishtiruv («Bito analizi» hujjati, 19-bo'lim).

Qoidalar: raqobatchi YOMONLANMAYDI — avval kuchli tomoni tan olinadi, keyin Bito ustunligi faktlar bilan; NARXLAR AYTILMAYDI
(siyosat: narx auditdan keyin mutaxassis aytadi). Raqobatchilar ma'lumoti ularning ochiq saytlari va matbuotdan (noyabr 2026).
"""
from __future__ import annotations

from .core import E

ENTRIES = [
    E("comp_overview", "competitor",
      "raqobatchilar, boshqa dasturlar bilan solishtirish, bito boshqalardan nimasi bilan farq qiladi, nega bito, bitoning ustunligi, raqobatchilardan farqi, qaysi dastur yaxshi, "
      "конкуренты, сравнение с другими программами, чем bito лучше, почему bito, преимущества bito, какая программа лучше, "
      "рақибон, муқоиса бо барномаҳои дигар, чаро bito, бартарии bito, кадом барнома беҳтар, "
      "competitors, compare with other software, why bito, bito advantages, which software is better",
      ("Raqobatchilardan farqi", "Отличие от конкурентов", "Фарқ аз рақибон", "Vs competitors"),
      "<b>Bito va raqobatchilar</b>\nBito'ning asosiy kuchi — bitta platformada <b>kassa (POS)</b>, <b>to'liq ERP</b> (ombor, ta'minot, ishlab chiqarish, distribyutsiya, moliya, CRM) "
      "va xaridorlar ilovasi <b>BiOne</b>.\n• Oddiy kassa dasturlari faqat kassa va qoldiqni beradi — biznes o'sganda dasturni almashtirishga to'g'ri keladi.\n"
      "• 1C va Odoo kuchli, lekin joriy qilish uzoq va dasturchi yoki integratorga bog'liq.\n"
      "• Bito: kassalar soni cheklanmagan, ochiq API, telefonda to'liq ishlaydi, nasiya va ko'p valyuta qutidan tashqari.\n"
      "Qaysi dastur bilan solishtiraylik? 1C, MoySklad, iiko, Poster, Bitrix24, amoCRM, Billz, Smartup, Regos, Odoo, SAP, Loyverse — Rossiya, MDH va dunyodagi mashhur tizimlar haqida aytaman.",
      "<b>Bito и конкуренты</b>\nГлавная сила Bito — в одной платформе <b>касса (POS)</b>, <b>полноценная ERP</b> (склад, снабжение, производство, дистрибуция, финансы, CRM) "
      "и приложение для покупателей <b>BiOne</b>.\n• Простые кассовые программы дают только кассу и остатки — при росте бизнеса программу приходится менять.\n"
      "• 1С и Odoo сильные, но внедрение долгое и зависит от программиста или интегратора.\n"
      "• Bito: кассы без ограничений, открытый API, полноценная работа с телефона, рассрочка и мультивалютность «из коробки».\n"
      "С какой программой сравним? 1С, МойСклад, iiko, Poster, Битрикс24, amoCRM, Billz, Smartup, Regos, Odoo, SAP, Loyverse — расскажу о популярных системах России, СНГ и мира.",
      "<b>Bito ва рақибон</b>\nҚуввати асосии Bito — дар як платформа <b>хазина (POS)</b>, <b>ERP-и пурра</b> (анбор, таъминот, истеҳсолот, дистрибутсия, молия, CRM) "
      "ва барномаи харидорон <b>BiOne</b>.\n• Барномаҳои оддии хазина танҳо хазина ва бақияро медиҳанд — ҳангоми рушди тиҷорат барномаро иваз кардан лозим мешавад.\n"
      "• 1C ва Odoo тавонояд, вале ҷорӣ намудан дароз аст ва аз барномасоз ё интегратор вобаста аст.\n"
      "• Bito: шумораи хазинаҳо маҳдуд нест, API-и кушода, аз телефон пурра кор мекунад, насия ва чандасъора аз аввал ҳаст.\n"
      "Бо кадом барнома муқоиса кунем? 1C, MoySklad, iiko, Poster, Bitrix24, amoCRM, Billz, Smartup, Regos, Odoo, SAP, Loyverse — дар бораи системаҳои маъруфи Русия, ИДМ ва ҷаҳон мегӯям.",
      "<b>Bito and competitors</b>\nBito's main strength is one platform with a <b>POS</b>, a <b>full ERP</b> (warehouse, purchasing, production, distribution, finance, CRM) "
      "and the <b>BiOne</b> shopper app.\n• Simple POS programs only cover the till and stock — when the business grows you have to switch software.\n"
      "• 1C and Odoo are strong, but implementation is long and depends on a programmer or integrator.\n"
      "• Bito: unlimited cash desks, open API, works fully on a phone, instalments and multi-currency out of the box.\n"
      "Which program shall we compare? 1C, MoySklad, iiko, Poster, Bitrix24, amoCRM, Billz, Smartup, Regos, Odoo, SAP, Loyverse — I can cover popular systems from Russia, the CIS and the world.",
      more=("o_1c", "comp_moysklad", "excel_switch", "comp_iiko", "comp_russia", "comp_world")),

    E("comp_billz", "competitor",
      "billz ishlataman, billz, billz bilan farqi, billz yaxshimi, billz ishlataman, bizda billz, биллз, билз, billz или bito, у нас billz, чем лучше billz, billz vs bito, mo'ljal billz",
      ("Bito va Billz", "Bito и Billz", "Bito ва Billz", "Bito vs Billz"),
      "<b>Bito va Billz</b>\n✅ <b>Billz kuchli tomoni:</b> 2017-yildan bozorda, taxminan 5 000 mijoz, ayniqsa kiyim chakanasida mashhur; 2025-yilda TBC Bank guruhi asosiy ulushni sotib olgan.\n"
      "🚀 <b>Bito ustunligi:</b> ishlab chiqarish (texkarta, bosqichlar), distribyutsiya va agentlar, to'liq moliya (cash-flow, foyda-zarar, balans), ta'minotchi Telegram-boti, "
      "xaridorlar ilovasi BiOne, ochiq API; mijozlar bazasi cheklanmagan.\n"
      "💬 «Billz — do'kon uchun yaxshi dastur. Bito — do'kondan zavodgacha: biznesingiz o'sib, ishlab chiqarish yoki ulgurji kerak bo'lsa, dasturni almashtirmaysiz.» "
      "Ma'lumotlaringizni Billz'dan ko'chirib beramiz.",
      "<b>Bito и Billz</b>\n✅ <b>Сильная сторона Billz:</b> на рынке с 2017 года, около 5 000 клиентов, особенно популярен в рознице одежды; в 2025 году основную долю купила группа TBC Bank.\n"
      "🚀 <b>Преимущества Bito:</b> производство (техкарты, этапы), дистрибуция и агенты, полные финансы (cash-flow, прибыли и убытки, баланс), Telegram-бот для поставщиков, "
      "приложение для покупателей BiOne, открытый API; база клиентов без ограничений.\n"
      "💬 «Billz — хорошая программа для магазина. Bito — от магазина до завода: когда понадобятся производство или опт, программу менять не придётся.» "
      "Данные из Billz перенесём.",
      "<b>Bito ва Billz</b>\n✅ <b>Тарафи қавии Billz:</b> аз соли 2017 дар бозор, тақрибан 5 000 муштарӣ, махсусан дар савдои чаканаи либос машҳур; соли 2025 гурӯҳи TBC Bank ҳиссаи асосиро харидааст.\n"
      "🚀 <b>Бартарии Bito:</b> истеҳсолот (харитаи техникӣ, марҳилаҳо), дистрибутсия ва агентҳо, молияи пурра (cash-flow, фоида ва зиён, баланс), боти Telegram барои таъминкунандагон, "
      "барномаи харидорон BiOne, API-и кушода; пойгоҳи муштариён маҳдуд нест.\n"
      "💬 «Billz — барномаи хуб барои мағоза. Bito — аз мағоза то завод: агар истеҳсолот ё яклухтфурӯшӣ лозим шавад, барномаро иваз намекунед.» "
      "Маълумотро аз Billz интиқол медиҳем.",
      "<b>Bito vs Billz</b>\n✅ <b>Billz strengths:</b> on the market since 2017, about 5 000 clients, especially popular in clothing retail; in 2025 TBC Bank group bought the main stake.\n"
      "🚀 <b>Bito advantages:</b> production (tech maps, steps), distribution and agents, full finance (cash flow, P&amp;L, balance sheet), supplier Telegram bot, "
      "the BiOne shopper app, open API; unlimited customer base.\n"
      "💬 “Billz is a good program for a shop. Bito goes from shop to factory: when you need production or wholesale, you don't switch software.” "
      "We migrate your data from Billz.",
      more=("comp_overview", "migration", "bione")),

    E("comp_moysklad", "competitor",
      "bizda moysklad, moysklad ishlataman, moysklad, moy sklad, мойсклад, мой склад, moysklad bilan farqi, у нас мойсклад, чем лучше мойсклад, moysklad vs bito",
      ("Bito va MoySklad", "Bito и МойСклад", "Bito ва MoySklad", "Bito vs MoySklad"),
      "<b>Bito va MoySklad</b>\n✅ <b>MoySklad kuchli tomoni:</b> 2008-yildan bulutli servis, ko'p integratsiya (marketpleyslar, onlayn kassa ilovalari), Toshkentda vakolatxonasi bor.\n"
      "🚀 <b>Bito ustunligi:</b> mintaqa uchun yaratilgan mahsulot va mahalliy qo'llab-quvvatlash; nasiya grafigi, ko'p valyuta, ishlab chiqarish, moliya va CRM qutidan tashqari "
      "(MoySklad'da ularning ko'pi qo'shimcha opsiya yoki ilova orqali); BiOne; hamkor joyida sozlab beradi.\n"
      "💬 «MoySklad Rossiya bozori uchun yaratilgan — ko'p narsani qo'shimcha ilovalar bilan to'ldirasiz. Bito bizning mintaqa biznesi uchun yozilgan.»",
      "<b>Bito и МойСклад</b>\n✅ <b>Сильная сторона МойСклад:</b> облачный сервис с 2008 года, много интеграций (маркетплейсы, приложения онлайн-касс), есть представительство в Ташкенте.\n"
      "🚀 <b>Преимущества Bito:</b> продукт для нашего региона и местная поддержка; график рассрочки, мультивалютность, производство, финансы и CRM «из коробки» "
      "(в МойСклад многое — платные опции или приложения); BiOne; партнёр настраивает на месте.\n"
      "💬 «МойСклад создан для российского рынка — многое придётся докупать приложениями. Bito написан для бизнеса нашего региона.»",
      "<b>Bito ва MoySklad</b>\n✅ <b>Тарафи қавии MoySklad:</b> аз соли 2008 хидмати абрӣ, интегратсияҳои зиёд (маркетплейсҳо, барномаҳои хазинаи онлайн), дар Тошканд намояндагӣ дорад.\n"
      "🚀 <b>Бартарии Bito:</b> маҳсулот барои минтақаи мо ва дастгирии маҳаллӣ; ҷадвали насия, чандасъора, истеҳсолот, молия ва CRM аз аввал ҳаст "
      "(дар MoySklad бисёре аз онҳо — опсия ё барномаи иловагӣ); BiOne; шарик дар ҷой танзим мекунад.\n"
      "💬 «MoySklad барои бозори Русия сохта шудааст — бисёр чизро бо барномаҳои иловагӣ пур мекунед. Bito барои тиҷорати минтақаи мо навишта шудааст.»",
      "<b>Bito vs MoySklad</b>\n✅ <b>MoySklad strengths:</b> cloud service since 2008, many integrations (marketplaces, online cash-register apps), an office in Tashkent.\n"
      "🚀 <b>Bito advantages:</b> built for our region with local support; instalment schedules, multi-currency, production, finance and CRM out of the box "
      "(in MoySklad many are paid options or add-on apps); BiOne; the partner sets it up on site.\n"
      "💬 “MoySklad was built for the Russian market — you fill gaps with add-on apps. Bito is written for businesses in our region.”",
      more=("comp_overview", "migration")),

    E("comp_smartup", "competitor",
      "чем лучше smartup, bizda smartup, smartup ishlataman, smartup, smart up, смартап, смартап эрп, smartup bilan farqi, у нас smartup, distribyutsiya dasturi smartup",
      ("Bito va Smartup", "Bito и Smartup", "Bito ва Smartup", "Bito vs Smartup"),
      "<b>Bito va Smartup</b>\n✅ <b>Smartup kuchli tomoni:</b> 14 yillik tajriba, FMCG distribyutorlarida yetakchi, savdo agentlari va B2B kuchli.\n"
      "🚀 <b>Bito ustunligi:</b> chakana kassa + distribyutsiya + ishlab chiqarish bitta tizimda; kichik va o'rta biznes uchun ham qulay; xaridorlar ilovasi BiOne.\n"
      "💬 «Smartup katta distribyutorlar uchun yaxshi. Sizda do'kon, ombor va ishlab chiqarish ham bo'lsa — Bito hammasini bitta tizimda beradi, ikki dastur orasida ma'lumot tashimaysiz.»",
      "<b>Bito и Smartup</b>\n✅ <b>Сильная сторона Smartup:</b> 14 лет опыта, лидер среди FMCG-дистрибьюторов, сильны торговые агенты и B2B.\n"
      "🚀 <b>Преимущества Bito:</b> розничная касса + дистрибуция + производство в одной системе; удобно и малому, и среднему бизнесу; приложение для покупателей BiOne.\n"
      "💬 «Smartup хорош для крупных дистрибьюторов. Если у вас ещё магазины, склад и производство — Bito даёт всё в одной системе, без переноса данных между двумя программами.»",
      "<b>Bito ва Smartup</b>\n✅ <b>Тарафи қавии Smartup:</b> 14 сол таҷриба, пешсаф дар байни дистрибуторҳои FMCG, агентҳои фурӯш ва B2B қавӣ.\n"
      "🚀 <b>Бартарии Bito:</b> хазинаи чакана + дистрибутсия + истеҳсолот дар як система; барои тиҷорати хурд ва миёна ҳам қулай; барномаи харидорон BiOne.\n"
      "💬 «Smartup барои дистрибуторҳои калон хуб аст. Агар мағоза, анбор ва истеҳсолот ҳам дошта бошед — Bito ҳамаро дар як система медиҳад, маълумотро байни ду барнома намекашед.»",
      "<b>Bito vs Smartup</b>\n✅ <b>Smartup strengths:</b> 14 years of experience, a leader among FMCG distributors, strong in sales agents and B2B.\n"
      "🚀 <b>Bito advantages:</b> retail POS + distribution + production in one system; fits small and mid-size businesses too; the BiOne shopper app.\n"
      "💬 “Smartup is good for large distributors. If you also have shops, a warehouse and production, Bito covers it all in one system — no moving data between two programs.”",
      more=("comp_overview", "m_distribution")),

    E("comp_regos", "competitor",
      "чем лучше regos, bizda regos, regos ishlataman, regos, регос, regos bilan farqi, у нас regos, regos supermarket, selfpos",
      ("Bito va Regos", "Bito и Regos", "Bito ва Regos", "Bito vs Regos"),
      "<b>Bito va Regos</b>\n✅ <b>Regos kuchli tomoni:</b> supermarketlarda tajriba, SelfPOS (xaridor o'zi to'laydigan kassa).\n"
      "🚀 <b>Bito ustunligi:</b> bulutda ishlaydi — server va dastur o'rnatish shart emas; kassalar soni cheklanmagan (Regos'da har bir qo'shimcha kassa, ombor va foydalanuvchi alohida hisoblanadi); "
      "ERP modullari — ishlab chiqarish, distribyutsiya, CRM; xaridorlar ilovasi BiOne.\n💬 «Bito'da yangi kassa yoki filial qo'shish oson — tizim biznes bilan birga o'sadi.»",
      "<b>Bito и Regos</b>\n✅ <b>Сильная сторона Regos:</b> опыт в супермаркетах, SelfPOS (касса самообслуживания).\n"
      "🚀 <b>Преимущества Bito:</b> работает в облаке — не нужны сервер и установка программы; кассы без ограничений (в Regos каждая дополнительная касса, склад и пользователь считаются отдельно); "
      "модули ERP — производство, дистрибуция, CRM; приложение для покупателей BiOne.\n💬 «В Bito легко добавить новую кассу или филиал — система растёт вместе с бизнесом.»",
      "<b>Bito ва Regos</b>\n✅ <b>Тарафи қавии Regos:</b> таҷриба дар супермаркетҳо, SelfPOS (хазинае, ки харидор худаш пардохт мекунад).\n"
      "🚀 <b>Бартарии Bito:</b> дар абр кор мекунад — сервер ва насби барнома лозим нест; шумораи хазинаҳо маҳдуд нест (дар Regos ҳар хазина, анбор ва корбари иловагӣ алоҳида ҳисоб мешавад); "
      "модулҳои ERP — истеҳсолот, дистрибутсия, CRM; барномаи харидорон BiOne.\n💬 «Дар Bito илова кардани хазина ё филиали нав осон аст — система бо тиҷорат якҷоя рушд мекунад.»",
      "<b>Bito vs Regos</b>\n✅ <b>Regos strengths:</b> experience in supermarkets, SelfPOS (self-checkout).\n"
      "🚀 <b>Bito advantages:</b> runs in the cloud — no server or software installation; unlimited cash desks (in Regos each extra cash desk, warehouse and user is counted separately); "
      "ERP modules — production, distribution, CRM; the BiOne shopper app.\n💬 “In Bito adding a new cash desk or branch is easy — the system grows with your business.”",
      more=("comp_overview", "cashdesks")),

    E("comp_odoo", "competitor",
      "чем лучше odoo, bizda odoo, odoo, одоо, odoo bilan farqi, odoo erp, у нас odoo, odoo yoki bito",
      ("Bito va Odoo", "Bito и Odoo", "Bito ва Odoo", "Bito vs Odoo"),
      "<b>Bito va Odoo</b>\n✅ <b>Odoo kuchli tomoni:</b> xalqaro ERP, juda moslashuvchan.\n"
      "🚀 <b>Bito ustunligi:</b> mahalliy jarayonlar (nasiya, ko'p valyuta, mahalliy to'lovlar) qutidan tashqari; joriy qilish oylar emas — kunlar yoki haftalar; xarajatlar oldindan ma'lum; "
      "mahalliy tilda qo'llab-quvvatlash.\n💬 «Odoo'ni moslash uchun integratorga alohida loyiha kerak bo'ladi. Bito allaqachon mintaqa biznesiga moslangan.»",
      "<b>Bito и Odoo</b>\n✅ <b>Сильная сторона Odoo:</b> международная ERP, очень гибкая.\n"
      "🚀 <b>Преимущества Bito:</b> местные процессы (рассрочка, мультивалютность, местные платежи) «из коробки»; внедрение не месяцы, а дни или недели; расходы известны заранее; "
      "поддержка на местном языке.\n💬 «Чтобы адаптировать Odoo, нужен отдельный проект с интегратором. Bito уже настроен под бизнес региона.»",
      "<b>Bito ва Odoo</b>\n✅ <b>Тарафи қавии Odoo:</b> ERP-и байналмилалӣ, хеле чандир.\n"
      "🚀 <b>Бартарии Bito:</b> равандҳои маҳаллӣ (насия, чандасъора, пардохтҳои маҳаллӣ) аз аввал ҳаст; ҷорӣ намудан на моҳҳо, балки рӯзҳо ё ҳафтаҳо; хароҷот пешакӣ маълум; "
      "дастгирӣ бо забони маҳаллӣ.\n💬 «Барои мутобиқ кардани Odoo лоиҳаи алоҳида бо интегратор лозим аст. Bito аллакай ба тиҷорати минтақа мутобиқ шудааст.»",
      "<b>Bito vs Odoo</b>\n✅ <b>Odoo strengths:</b> an international ERP, very flexible.\n"
      "🚀 <b>Bito advantages:</b> local processes (instalments, multi-currency, local payments) out of the box; implementation takes days or weeks, not months; costs are known upfront; "
      "support in local languages.\n💬 “Adapting Odoo needs a separate integrator project. Bito is already tuned for businesses in our region.”",
      more=("comp_overview", "timeline")),

    E("comp_mdokon", "competitor",
      "чем лучше mdokon, bizda mdokon, mdokon, m dokon, мдокон, м-докон, mdokon bilan farqi, у нас mdokon",
      ("Bito va mDokon", "Bito и mDokon", "Bito ва mDokon", "Bito vs mDokon"),
      "<b>Bito va mDokon</b>\n✅ <b>mDokon kuchli tomoni:</b> oziq-ovqat do'konlari uchun kassa, fiskalizatsiya, tez ishga tushadi.\n"
      "🚀 <b>Bito ustunligi:</b> barcha sohalar uchun; mijoz qarzi va keshbek, ishlab chiqarish, distribyutsiya, to'liq moliya (cash-flow, foyda-zarar); bir nechta do'kon bitta tizimda.\n"
      "⚠️ Bito'da onlayn-kassa (fiskal) integratsiyasi holatini mutaxassis aniqlaydi.\n💬 «mDokon asosan oziq-ovqat chakanasi uchun. Bito do'kondan butun biznesgacha o'sadi.»",
      "<b>Bito и mDokon</b>\n✅ <b>Сильная сторона mDokon:</b> касса для продуктовых магазинов, фискализация, быстрый запуск.\n"
      "🚀 <b>Преимущества Bito:</b> для любых сфер; долги клиентов и кешбэк, производство, дистрибуция, полные финансы (cash-flow, прибыли и убытки); несколько магазинов в одной системе.\n"
      "⚠️ Статус фискальной интеграции (онлайн-касса) в Bito уточнит специалист.\n💬 «mDokon в основном для продуктовой розницы. Bito растёт от магазина до всего бизнеса.»",
      "<b>Bito ва mDokon</b>\n✅ <b>Тарафи қавии mDokon:</b> хазина барои мағозаҳои хӯрокворӣ, фискализатсия, зуд оғоз мешавад.\n"
      "🚀 <b>Бартарии Bito:</b> барои ҳамаи соҳаҳо; қарзи муштарӣ ва кешбэк, истеҳсолот, дистрибутсия, молияи пурра (cash-flow, фоида ва зиён); якчанд мағоза дар як система.\n"
      "⚠️ Ҳолати интегратсияи фискалӣ (хазинаи онлайн)-ро дар Bito мутахассис аниқ мекунад.\n💬 «mDokon асосан барои савдои чаканаи хӯрокворӣ. Bito аз мағоза то тамоми тиҷорат рушд мекунад.»",
      "<b>Bito vs mDokon</b>\n✅ <b>mDokon strengths:</b> a POS for grocery shops, fiscalisation, quick launch.\n"
      "🚀 <b>Bito advantages:</b> for any sector; customer debts and cashback, production, distribution, full finance (cash flow, P&amp;L); several shops in one system.\n"
      "⚠️ A specialist will confirm Bito's fiscal (online cash register) integration status.\n💬 “mDokon is mainly for grocery retail. Bito grows from a shop to the whole business.”",
      more=("comp_cheap_pos", "fiscal")),

    E("comp_raos", "competitor",
      "чем лучше raos, bizda raos, raos, раос, raos bilan farqi, у нас raos, raos kassa",
      ("Bito va RAOS", "Bito и RAOS", "Bito ва RAOS", "Bito vs RAOS"),
      "<b>Bito va RAOS</b>\n✅ <b>RAOS kuchli tomoni:</b> kassa, oflayn ishlash, soliq integratsiyasi.\n"
      "🚀 <b>Bito ustunligi:</b> to'liq ERP — ombor, ta'minot, ishlab chiqarish, distribyutsiya va CRM; xaridorlar ilovasi BiOne (tekin).\n"
      "⚠️ Bito'da soliq integratsiyasi holatini mutaxassis aniqlaydi.\n💬 «RAOS — kassa va asosiy hisob. Bito — kassa ustiga butun biznes.»",
      "<b>Bito и RAOS</b>\n✅ <b>Сильная сторона RAOS:</b> касса, офлайн-работа, налоговая интеграция.\n"
      "🚀 <b>Преимущества Bito:</b> полноценная ERP — склад, снабжение, производство, дистрибуция и CRM; приложение для покупателей BiOne (бесплатно).\n"
      "⚠️ Статус налоговой интеграции в Bito уточнит специалист.\n💬 «RAOS — это касса и базовый учёт. Bito — касса плюс весь бизнес.»",
      "<b>Bito ва RAOS</b>\n✅ <b>Тарафи қавии RAOS:</b> хазина, кор бе интернет, интегратсия бо андоз.\n"
      "🚀 <b>Бартарии Bito:</b> ERP-и пурра — анбор, таъминот, истеҳсолот, дистрибутсия ва CRM; барномаи харидорон BiOne (ройгон).\n"
      "⚠️ Ҳолати интегратсия бо андозро дар Bito мутахассис аниқ мекунад.\n💬 «RAOS — хазина ва ҳисоби асосӣ. Bito — хазина ва тамоми тиҷорат.»",
      "<b>Bito vs RAOS</b>\n✅ <b>RAOS strengths:</b> POS, offline work, tax integration.\n"
      "🚀 <b>Bito advantages:</b> a full ERP — warehouse, purchasing, production, distribution and CRM; the BiOne shopper app (free).\n"
      "⚠️ A specialist will confirm Bito's tax integration status.\n💬 “RAOS is a till plus basic accounting. Bito is a till plus the whole business.”",
      more=("comp_cheap_pos", "fiscal")),

    E("comp_pospoint", "competitor",
      "чем лучше pospoint, bizda pospoint, pospoint, pos point, поспоинт, пос поинт, pospoint bilan farqi, у нас pospoint",
      ("Bito va PosPoint", "Bito и PosPoint", "Bito ва PosPoint", "Bito vs PosPoint"),
      "<b>Bito va PosPoint</b>\n✅ <b>PosPoint kuchli tomoni:</b> arzon kassa, onlayn kassa tarifga kiritilgan.\n"
      "🚀 <b>Bito ustunligi:</b> kassalar soni cheklanmagan; ishlab chiqarish, distribyutsiya, ta'minotchi boti; to'liq moliya va tahlil; o'sish uchun ERP.\n"
      "💬 «PosPoint kichik nuqta uchun. Bito — kassa ustiga butun biznes: ombor, ta'minot, nasiya grafigi, moliya.»",
      "<b>Bito и PosPoint</b>\n✅ <b>Сильная сторона PosPoint:</b> недорогая касса, онлайн-касса включена в тариф.\n"
      "🚀 <b>Преимущества Bito:</b> кассы без ограничений; производство, дистрибуция, бот для поставщиков; полные финансы и аналитика; ERP для роста.\n"
      "💬 «PosPoint — для небольшой точки. Bito — касса плюс весь бизнес: склад, снабжение, график рассрочки, финансы.»",
      "<b>Bito ва PosPoint</b>\n✅ <b>Тарафи қавии PosPoint:</b> хазинаи арзон, хазинаи онлайн ба тариф дохил аст.\n"
      "🚀 <b>Бартарии Bito:</b> шумораи хазинаҳо маҳдуд нест; истеҳсолот, дистрибутсия, боти таъминкунандагон; молия ва таҳлили пурра; ERP барои рушд.\n"
      "💬 «PosPoint барои нуқтаи хурд. Bito — хазина ва тамоми тиҷорат: анбор, таъминот, ҷадвали насия, молия.»",
      "<b>Bito vs PosPoint</b>\n✅ <b>PosPoint strengths:</b> an inexpensive POS with an online cash register included in the plan.\n"
      "🚀 <b>Bito advantages:</b> unlimited cash desks; production, distribution, a supplier bot; full finance and analytics; an ERP to grow into.\n"
      "💬 “PosPoint fits a small point of sale. Bito is a till plus the whole business: warehouse, purchasing, instalment schedules, finance.”",
      more=("comp_cheap_pos", "growth")),

    E("comp_optimo", "competitor",
      "чем лучше optimo, bizda optimo, optimo, оптимо, optimo bilan farqi, у нас optimo, optimo kassa",
      ("Bito va Optimo", "Bito и Optimo", "Bito ва Optimo", "Bito vs Optimo"),
      "<b>Bito va Optimo</b>\n✅ <b>Optimo kuchli tomoni:</b> oddiy kassa dasturi.\n"
      "🚀 <b>Bito ustunligi:</b> imkoniyatlar keng — ombor, nasiya, moliya, CRM, keshbek, ishlab chiqarish va distribyutsiya; biznes o'sishiga tayyor.\n"
      "💬 «Oddiy kassa bugun ishlaydi. Ikkinchi do'kon yoki ombor ochsangiz, Bito bilan dasturni almashtirishingiz shart emas.»",
      "<b>Bito и Optimo</b>\n✅ <b>Сильная сторона Optimo:</b> простая кассовая программа.\n"
      "🚀 <b>Преимущества Bito:</b> широкие возможности — склад, рассрочка, финансы, CRM, кешбэк, производство и дистрибуция; готов к росту бизнеса.\n"
      "💬 «Простая касса работает сегодня. Откроете второй магазин или склад — с Bito программу менять не придётся.»",
      "<b>Bito ва Optimo</b>\n✅ <b>Тарафи қавии Optimo:</b> барномаи оддии хазина.\n"
      "🚀 <b>Бартарии Bito:</b> имкониятҳои васеъ — анбор, насия, молия, CRM, кешбэк, истеҳсолот ва дистрибутсия; барои рушди тиҷорат омода.\n"
      "💬 «Хазинаи оддӣ имрӯз кор мекунад. Агар мағозаи дуюм ё анбор кушоед, бо Bito барномаро иваз кардан лозим нест.»",
      "<b>Bito vs Optimo</b>\n✅ <b>Optimo strengths:</b> a simple POS program.\n"
      "🚀 <b>Bito advantages:</b> broad features — warehouse, instalments, finance, CRM, cashback, production and distribution; ready for growth.\n"
      "💬 “A simple till works today. When you open a second shop or a warehouse, with Bito you don't have to switch software.”",
      more=("comp_cheap_pos", "growth")),

    E("comp_birliy", "competitor",
      "чем лучше birliy, bizda birliy, birliy, bir liy, бирлий, бирлиӣ, birliy bilan farqi, у нас birliy, telefon kassa birliy",
      ("Bito va BirLiy", "Bito и BirLiy", "Bito ва BirLiy", "Bito vs BirLiy"),
      "<b>Bito va BirLiy</b>\n✅ <b>BirLiy kuchli tomoni:</b> telefonda ishlaydigan kassa, juda arzon start.\n"
      "🚀 <b>Bito ustunligi:</b> telefon ham kassa bo'ladi, lekin ustiga ombor, filiallar, moliya, CRM, BiOne va ERP — mikro do'kondan katta biznesgacha.\n"
      "💬 «BirLiy mikro do'kon uchun. Biznesingiz o'ssa, Bito bilan bir marta boshlab, o'sib boraverasiz.»",
      "<b>Bito и BirLiy</b>\n✅ <b>Сильная сторона BirLiy:</b> касса на телефоне, очень дешёвый старт.\n"
      "🚀 <b>Преимущества Bito:</b> телефон тоже становится кассой, но плюс склад, филиалы, финансы, CRM, BiOne и ERP — от микро-магазина до крупного бизнеса.\n"
      "💬 «BirLiy — для микро-магазина. Если бизнес растёт, с Bito вы начинаете один раз и растёте дальше.»",
      "<b>Bito ва BirLiy</b>\n✅ <b>Тарафи қавии BirLiy:</b> хазина дар телефон, оғози хеле арзон.\n"
      "🚀 <b>Бартарии Bito:</b> телефон ҳам хазина мешавад, вале илова бар ин анбор, филиалҳо, молия, CRM, BiOne ва ERP — аз мағозаи хурд то тиҷорати калон.\n"
      "💬 «BirLiy барои мағозаи хурд. Агар тиҷорат рушд кунад, бо Bito як бор оғоз карда, рушд мекунед.»",
      "<b>Bito vs BirLiy</b>\n✅ <b>BirLiy strengths:</b> a POS on the phone with a very cheap start.\n"
      "🚀 <b>Bito advantages:</b> the phone becomes a till too, plus warehouse, branches, finance, CRM, BiOne and ERP — from a micro shop to a large business.\n"
      "💬 “BirLiy suits a micro shop. If the business grows, with Bito you start once and keep growing.”",
      more=("comp_cheap_pos", "growth")),

    E("comp_cheap_pos", "competitor",
      "vkassa bilan farqi, bizda vkassa, у нас вкасса, чем лучше вкасса, arzon kassa dasturlari, arzon kassa dasturi, oddiy kassa dasturi, vkassa, вкасса, v kassa, дешёвые кассовые программы, дешёвая касса, простая касса, "
      "барномаҳои арзони хазина, хазинаи арзон, cheap pos, cheap cash register software, simple pos",
      ("Arzon kassa dasturlari", "Дешёвые кассы", "Хазинаҳои арзон", "Cheap POS apps"),
      "<b>Arzon kassa dasturlari</b> (mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa)\n✅ <b>Kuchli tomoni:</b> oddiy, tez ishga tushadi; ba'zilarida onlayn kassa kiritilgan.\n"
      "🚀 <b>Bito ustunligi:</b> o'sishga tayyor (filial, ombor, ishlab chiqarish, distribyutsiya), to'liq moliya va tahlil, CRM, keshbek va BiOne, ochiq API.\n"
      "💬 «Arzon kassa bugun ishlaydi. Ikkinchi do'kon yoki ombor ochsangiz, dasturni almashtirib, hammasini qaytadan kiritasiz. Bito bilan bir marta boshlaysiz va o'sasiz.»",
      "<b>Дешёвые кассовые программы</b> (mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa)\n✅ <b>Сильная сторона:</b> просто, быстрый запуск; в некоторых включена онлайн-касса.\n"
      "🚀 <b>Преимущества Bito:</b> готов к росту (филиалы, склад, производство, дистрибуция), полные финансы и аналитика, CRM, кешбэк и BiOne, открытый API.\n"
      "💬 «Дешёвая касса работает сегодня. Откроете второй магазин или склад — смените программу и введёте всё заново. С Bito начинаете один раз и растёте.»",
      "<b>Барномаҳои арзони хазина</b> (mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa)\n✅ <b>Тарафи қавӣ:</b> оддӣ, зуд оғоз мешавад; дар баъзеҳо хазинаи онлайн дохил аст.\n"
      "🚀 <b>Бартарии Bito:</b> ба рушд омода (филиал, анбор, истеҳсолот, дистрибутсия), молия ва таҳлили пурра, CRM, кешбэк ва BiOne, API-и кушода.\n"
      "💬 «Хазинаи арзон имрӯз кор мекунад. Мағозаи дуюм ё анбор кушоед — барномаро иваз карда, ҳамаро аз нав ворид мекунед. Бо Bito як бор оғоз мекунед ва рушд мекунед.»",
      "<b>Cheap POS programs</b> (mDokon, RAOS, PosPoint, Optimo, BirLiy, VKassa)\n✅ <b>Strengths:</b> simple, quick to launch; some include an online cash register.\n"
      "🚀 <b>Bito advantages:</b> ready for growth (branches, warehouse, production, distribution), full finance and analytics, CRM, cashback and BiOne, open API.\n"
      "💬 “A cheap till works today. Open a second shop or a warehouse and you switch software and re-enter everything. With Bito you start once and grow.”",
      more=("growth", "comp_overview")),
]
