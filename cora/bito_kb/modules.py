"""BITO modullari (TZ 2-bo'lim: knowledge.MODULES) + rasmiy sayt (logistika, markirovka) + hisobotlar, nasiya, valyuta.

Har bir modul: nima qiladi · qaysi muammoni yopadi · kimga mos. Faqat TZ/sayt/BITO API imkoniyatlari — boshqa narsa o'ylab topilmaydi.
"""
from __future__ import annotations

from .core import E

ENTRIES = [
    E("modules", "module",
      "qanday modullar bor, modullar, funksiyalar, imkoniyatlar, nima qila oladi, nimalar bor, bito nima qila oladi, ro'yxat, nimalardan iborat, "
      "какие модули, модули, функции, возможности, что умеет, что входит, список функций, из чего состоит, "
      "кадом модулҳо, модулҳо, имкониятҳо, функсияҳо, аз чӣ иборат аст, "
      "what modules, modules, features, capabilities, what can it do, what's included, feature list, what does it include",
      ("Modullar ro'yxati", "Список модулей", "Рӯйхати модулҳо", "List of modules"),
      "<b>BITO modullari</b>\n🧾 Kassa (POS) · 📦 Ombor · 🚚 Xarid va yetkazib beruvchilar · 🤝 Savdo va CRM · 🏷 Narx va chegirma · 💰 Moliya · 🏭 Ishlab chiqarish · "
      "🛵 Distribyutsiya · 🍽 Restoran · 👥 Xodimlar · 📊 Tahlil · 📣 Marketing · 🔌 Integratsiya.\n"
      "Rasmiy sayt qo'shimcha ravishda logistika (yetkazib berish nazorati) va markirovka (tovarni belgi bilan kuzatish)ni ham ko'rsatadi.\nBittasini tanlang yoki nomini yozing 👇",
      "<b>Модули BITO</b>\n🧾 Касса (POS) · 📦 Склад · 🚚 Закупки и поставщики · 🤝 Продажи и CRM · 🏷 Цены и скидки · 💰 Финансы · 🏭 Производство · "
      "🛵 Дистрибуция · 🍽 Ресторан · 👥 Сотрудники · 📊 Аналитика · 📣 Маркетинг · 🔌 Интеграции.\n"
      "Официальный сайт также называет логистику (контроль доставки) и маркировку (отслеживание товара по меткам).\nВыберите модуль или напишите его название 👇",
      "<b>Модулҳои BITO</b>\n🧾 Хазина (POS) · 📦 Анбор · 🚚 Харид ва таъминкунандагон · 🤝 Фурӯш ва CRM · 🏷 Нарх ва тахфиф · 💰 Молия · 🏭 Истеҳсолот · "
      "🛵 Дистрибутсия · 🍽 Тарабхона · 👥 Кормандон · 📊 Таҳлил · 📣 Маркетинг · 🔌 Интегратсия.\n"
      "Сайти расмӣ ҳамчунин логистика (назорати расонидан) ва маркировка (пайгирии мол аз рӯи нишонаҳо)-ро нишон медиҳад.\nЯкеро интихоб кунед ё номашро нависед 👇",
      "<b>BITO modules</b>\n🧾 POS · 📦 Warehouse · 🚚 Purchasing and suppliers · 🤝 Sales and CRM · 🏷 Pricing and discounts · 💰 Finance · 🏭 Production · "
      "🛵 Distribution · 🍽 Restaurant · 👥 Staff · 📊 Analytics · 📣 Marketing · 🔌 Integrations.\n"
      "The official site also lists logistics (delivery control) and marking (tracing items by marks).\nPick one or type its name 👇",
      more=("m_pos", "m_warehouse", "m_finance"), src="site"),

    E("m_pos", "module",
      "kassa, pos, pos nima, pos bu nima, kassir, kassa smenasi, smena, chek, kassa dasturi, savdo nuqtasi, kassa moduli, kassa qanday ishlaydi, "
      "касса, пос, что такое pos, что такое пос, pos чист, what is pos, кассир, кассовая смена, смена, чек, кассовая программа, точка продаж, кассовый модуль, "
      "хазина, пос, хазинадор, мубодила, нуқтаи фурӯш, модули хазина, "
      "pos, cash register, cashier, shift, receipt, point of sale, checkout, till, pos module",
      ("Kassa (POS)", "Касса (POS)", "Хазина (POS)", "POS / Cashier"),
      "<b>Kassa (POS)</b>\nKassa smenalari, to'lov turlari, chek, qaytarish, nasiya (bo'lib to'lash) va kassir reytingi. Telefon, kompyuter yoki planshetdan ishlaydi.\n"
      "✅ Yopadi: kassada o'g'irlik, smena oxirida pul to'g'ri kelmasligi, daftarda qolgan nasiya.\n🏪 Mos: do'kon, market, kafe.",
      "<b>Касса (POS)</b>\nКассовые смены, виды оплаты, чек, возвраты, рассрочка и рейтинг кассиров. Работает с телефона, компьютера или планшета.\n"
      "✅ Закрывает: кражи на кассе, расхождение денег в конце смены, долги «в тетради».\n🏪 Подходит: магазин, маркет, кафе.",
      "<b>Хазина (POS)</b>\nМубодилаҳои хазина, намудҳои пардохт, чек, баргардонӣ, насия (пардохти қисмӣ) ва рейтинги хазинадор. Аз телефон, компютер ё планшет кор мекунад.\n"
      "✅ Бартараф мекунад: дуздӣ дар хазина, нобаробарии пул дар охири мубодила, насияи дар дафтар монда.\n🏪 Мувофиқ аст: мағоза, маркет, қаҳвахона.",
      "<b>POS / Cashier</b>\nCash shifts, payment types, receipts, refunds, instalments and cashier rating. Works from a phone, computer or tablet.\n"
      "✅ Closes: theft at the till, cash that does not match at shift end, debts kept in a notebook.\n🏪 Fits: shop, market, cafe.",
      more=("p_cashier", "installments", "hardware")),

    E("m_warehouse", "module",
      "partiya hisobi, partiyalar, partiya bo'yicha, партионный учёт, партии товара, учёт партий, ҳисоби партия, "
      "ombor, omborxona, ombor moduli, ko'p ombor, qoldiq, zaxira, partiya, tovar hisobi, ombor hisobi, ombor nazorati, "
      "склад, складской учёт, складской модуль, несколько складов, остаток, запас, партия, учёт товара, контроль склада, "
      "анбор, ҳисоби анбор, модули анбор, якчанд анбор, бақия, захира, партия, ҳисоби мол, назорати анбор, "
      "warehouse, stock, inventory, multi warehouse, batch, stock control, warehouse module, stock levels",
      ("Ombor", "Склад", "Анбор", "Warehouse"),
      "<b>Ombor</b>\nKo'p ombor, real vaqtdagi qoldiq va ogohlantirishlar, reviziya (inventarizatsiya), sabab bilan hisobdan chiqarish, omborlararo va tashkilotlararo ko'chirish, partiya va markirovka.\n"
      "✅ Yopadi: qoldiq noma'lum, yo'qotish, «Excelda yuritamiz».\n🏪 Mos: ulgurji, distribyutor, chakana tarmoq.",
      "<b>Склад</b>\nНесколько складов, остатки в реальном времени и предупреждения, ревизия (инвентаризация), списание с указанием причины, перемещения между складами и организациями, партии и маркировка.\n"
      "✅ Закрывает: остатки неизвестны, потери, «ведём в Excel».\n🏪 Подходит: опт, дистрибуция, розничная сеть.",
      "<b>Анбор</b>\nЯкчанд анбор, бақияи вақти воқеӣ ва огоҳиҳо, баррасии бақия (ревизия), хориҷ аз ҳисоб бо нишон додани сабаб, интиқол байни анборҳо ва ташкилотҳо, партия ва маркировка.\n"
      "✅ Бартараф мекунад: бақия номаълум, талафот, «дар Excel мебарем».\n🏪 Мувофиқ аст: яклухтфурӯшӣ, дистрибутор, шабакаи чакана.",
      "<b>Warehouse</b>\nMultiple warehouses, live stock levels and early warnings, stock counts (revision), write-offs with a reason, transfers between warehouses and organizations, batches and marking.\n"
      "✅ Closes: unknown stock, losses, “we keep it in Excel”.\n🏪 Fits: wholesale, distribution, retail chains.",
      more=("p_stock", "h_revision", "h_writeoff"), src="site"),

    E("m_purchasing", "module",
      "xarid, xaridlar, yetkazib beruvchi, yetkazib beruvchilar, xarid buyurtmasi, supplier, xarid moduli, tannarx xarajat, "
      "закупки, закупка, поставщик, поставщики, заказ поставщику, модуль закупок, себестоимость расходы, "
      "харид, таъминкунанда, таъминкунандагон, фармоиш ба таъминкунанда, модули харид, "
      "purchasing, procurement, supplier, suppliers, purchase order, purchase module, supply",
      ("Xarid va yetkazib beruvchi", "Закупки и поставщики", "Харид ва таъминкунанда", "Purchasing"),
      "<b>Xarid va yetkazib beruvchilar</b>\nXarid buyurtmalari va xaridlar, qaytarish, yetkazib beruvchi qarzi, solishtirma akt (akt-sverka), qo'shimcha xarajatlarni tannarxga qo'shish. Rasmiy sayt xarid tahlili va xavf ogohlantirishlarini ham ko'rsatadi.\n"
      "✅ Yopadi: tannarx noaniq, yetkazib beruvchi bilan qarz chalkash.\n🏪 Mos: barcha savdo.",
      "<b>Закупки и поставщики</b>\nЗаказы поставщикам и закупки, возвраты, долг перед поставщиком, акт сверки, включение дополнительных расходов в себестоимость. Официальный сайт упоминает также анализ закупок и предупреждения о рисках.\n"
      "✅ Закрывает: неясная себестоимость, путаница в долгах с поставщиками.\n🏪 Подходит: вся торговля.",
      "<b>Харид ва таъминкунандагон</b>\nФармоиш ба таъминкунандагон ва харидҳо, баргардонӣ, қарз ба таъминкунанда, акти муқоиса, илова кардани хароҷоти иловагӣ ба арзиши аслӣ. Сайти расмӣ таҳлили харид ва огоҳии хатарро низ номбар мекунад.\n"
      "✅ Бартараф мекунад: арзиши аслии номаълум, ошуфтагии қарз бо таъминкунандагон.\n🏪 Мувофиқ аст: тамоми савдо.",
      "<b>Purchasing and suppliers</b>\nPurchase orders and purchases, returns, supplier debt, reconciliation act, adding extra costs to the cost price. The official site also mentions procurement analysis and risk warnings.\n"
      "✅ Closes: unclear cost price, confusion over supplier debts.\n🏪 Fits: all trade.",
      more=("p_suppliers", "h_reconciliation"), src="site"),

    E("m_crm", "module",
      "mijoz kartasi, mijoz kartasida nima bor, mijoz toifalari, mijozlarni toifalarga ajratish, mijoz teglari, mijozlarga teg, mijozlar segmenti, "
      "карточка клиента, что есть в карточке клиента, категории клиентов, теги клиентов, сегменты клиентов, корти муштарӣ, категорияи муштариён, "
      "crm, mijozlar bazasi, mijozlar, savdo buyurtmalari, voronka, lid, lidlar, vazifalar, teglar, manbalar, savdo moduli, mijoz kategoriyalari, "
      "црм, база клиентов, клиенты, заказы, воронка, лид, лиды, задачи, теги, источники, модуль продаж, категории клиентов, "
      "црм, пойгоҳи муштариён, муштариён, фармоишҳо, воронка, лид, вазифаҳо, тегҳо, манбаъҳо, модули фурӯш, "
      "crm, customer database, customers, sales orders, funnel, pipeline, lead, leads, tasks, tags, sources, sales module",
      ("Savdo va CRM", "Продажи и CRM", "Фурӯш ва CRM", "Sales and CRM"),
      "<b>Savdo va CRM</b>\nMijozlar bazasi va kategoriyalar, savdo buyurtmalari holat-voronkada, vazifalar, lid-formalar, teglar va manbalar. Rasmiy sayt savdoni real vaqtda nazorat qilish va sotuvchilar reytingini ham ko'rsatadi.\n"
      "✅ Yopadi: mijoz yo'qolishi, menejer nazoratsiz, takroriy savdo yo'q.\n🏪 Mos: B2B, ulgurji, xizmat.",
      "<b>Продажи и CRM</b>\nБаза клиентов и категории, заказы в воронке статусов, задачи, лид-формы, теги и источники. Официальный сайт также указывает контроль продаж в реальном времени и рейтинг продавцов.\n"
      "✅ Закрывает: потеря клиентов, менеджеры без контроля, нет повторных продаж.\n🏪 Подходит: B2B, опт, услуги.",
      "<b>Фурӯш ва CRM</b>\nПойгоҳи муштариён ва категорияҳо, фармоишҳои фурӯш дар воронкаи ҳолатҳо, вазифаҳо, шаклҳои лид, тегҳо ва манбаъҳо. Сайти расмӣ ҳамчунин назорати фурӯш дар вақти воқеӣ ва рейтинги фурӯшандагонро нишон медиҳад.\n"
      "✅ Бартараф мекунад: аз даст рафтани муштарӣ, менеҷерон бе назорат, фурӯши такрорӣ нест.\n🏪 Мувофиқ аст: B2B, яклухтфурӯшӣ, хизматрасонӣ.",
      "<b>Sales and CRM</b>\nCustomer database and categories, sales orders in a status funnel, tasks, lead forms, tags and sources. The official site also lists real-time sales control and seller rating.\n"
      "✅ Closes: lost customers, unsupervised managers, no repeat sales.\n🏪 Fits: B2B, wholesale, services.",
      more=("p_leads", "h_leadform", "erp_crm"), src="site"),

    E("m_pricing", "module",
      "narx va chegirma, narx moduli, ko'p narx turi, narx turlari, chakana narx, ulgurji narx, narx ro'yxati, narx og'ishi, "
      "цены и скидки, модуль цен, несколько цен, виды цен, розничная цена, оптовая цена, прайс-лист, отклонение цены, "
      "нарх ва тахфиф, модули нарх, якчанд нарх, намудҳои нарх, нархи чаканаи, нархи яклухт, нархнома, "
      "pricing, price types, price list, retail price, wholesale price, price deviation, pricing module",
      ("Narx va chegirma", "Цены и скидки", "Нарх ва тахфиф", "Pricing and discounts"),
      "<b>Narx va chegirma</b>\nKo'p narx turi (chakana, ulgurji...), chegirmalar, keshbek sozlamalari va narx og'ishi nazorati.\n"
      "✅ Yopadi: sotuvchi o'zboshimcha narx qo'yadi.\n🏪 Mos: chakana, ulgurji.",
      "<b>Цены и скидки</b>\nНесколько видов цен (розница, опт...), скидки, настройки кешбэка и контроль отклонения цены.\n"
      "✅ Закрывает: продавец ставит цену самовольно.\n🏪 Подходит: розница, опт.",
      "<b>Нарх ва тахфиф</b>\nЯкчанд намуди нарх (чакана, яклухт...), тахфифҳо, танзимоти кешбэк ва назорати фарқи нарх.\n"
      "✅ Бартараф мекунад: фурӯшанда нархро худсарона мегузорад.\n🏪 Мувофиқ аст: чакана, яклухт.",
      "<b>Pricing and discounts</b>\nMultiple price types (retail, wholesale...), discounts, cashback settings and price-deviation control.\n"
      "✅ Closes: sellers setting prices on their own.\n🏪 Fits: retail, wholesale.",
      more=("p_prices", "h_discount", "h_cashback")),

    E("m_finance", "module",
      "foyda va zarar, foyda zarar hisoboti, pul oqimi, pul oqimi hisoboti, cash flow, kassalar bo'yicha kirim chiqim, "
      "отчёт о прибылях и убытках, прибыли и убытки, движение денежных средств, приход и расход по кассам, фоида ва зарар, гардиши пул, "
      "moliya, moliya moduli, kirim chiqim, kassalar va hisoblar, balans, foyda zarar, p&l, cash flow, pul oqimi, buxgalteriya, moliyaviy hisobot, "
      "финансы, финансовый модуль, приход расход, кассы и счета, баланс, прибыль и убытки, денежный поток, бухгалтерия, финансовая отчётность, "
      "молия, модули молия, воридот ва содирот, хазинаҳо ва ҳисобҳо, баланс, фоида ва зиён, ҷараёни пул, ҳисобдорӣ, ҳисоботи молиявӣ, "
      "finance, finance module, income expense, balance sheet, profit and loss, cashflow, accounting, financial reports",
      ("Moliya", "Финансы", "Молия", "Finance"),
      "<b>Moliya</b>\nKirim/chiqim, kassalar va hisoblar, valyuta ayirboshlash, Foyda-zarar (P&amp;L), pul oqimi (Cash-flow), balans, debitor va kreditor qarz. Kunlik, haftalik, oylik va yillik hisobotlar.\n"
      "✅ Yopadi: egasi real foydani bilmaydi.\n🏪 Mos: barcha biznes.",
      "<b>Финансы</b>\nПриход/расход, кассы и счета, обмен валют, отчёт о прибылях и убытках (P&amp;L), денежный поток (Cash-flow), баланс, дебиторская и кредиторская задолженность. Отчёты за день, неделю, месяц и год.\n"
      "✅ Закрывает: владелец не знает реальной прибыли.\n🏪 Подходит: любой бизнес.",
      "<b>Молия</b>\nВоридот/содирот, хазинаҳо ва ҳисобҳо, табдили асъор, ҳисоботи фоида ва зиён (P&amp;L), ҷараёни пул (Cash-flow), баланс, қарзи дебитор ва кредитор. Ҳисоботҳо барои рӯз, ҳафта, моҳ ва сол.\n"
      "✅ Бартараф мекунад: соҳиб фоидаи воқеиро намедонад.\n🏪 Мувофиқ аст: ҳар тиҷорат.",
      "<b>Finance</b>\nIncome/expense, cash desks and accounts, currency exchange, profit and loss (P&amp;L), cash flow, balance sheet, receivables and payables. Daily, weekly, monthly and yearly reports.\n"
      "✅ Closes: the owner does not know the real profit.\n🏪 Fits: any business.",
      more=("p_profit", "multi_currency", "reports"), src="site"),

    E("m_production", "module",
      "ishlab chiqarish rejasi, yillik reja, yarim tayyor mahsulot, yarim fabrikat, ishlab chiqarish bosqichlari, "
      "план производства, производственный план, полуфабрикат, полуфабрикаты, учёт полуфабрикатов, этапы производства, нақшаи истеҳсолот, "
      "ishlab chiqarish, ishlab chiqarish moduli, sex, texkarta, retsept, marshrut varaqasi, xomashyo, tayyor mahsulot, ishlab chiqarish rejasi, "
      "производство, модуль производства, цех, техкарта, рецептура, маршрутная карта, сырьё, готовая продукция, план производства, "
      "истеҳсолот, модули истеҳсолот, корхона, харитаи техникӣ, рецепт, ашёи хом, маҳсулоти тайёр, нақшаи истеҳсолот, "
      "production, production module, workshop, tech map, recipe, route sheet, raw material, finished goods, production plan, manufacturing",
      ("Ishlab chiqarish", "Производство", "Истеҳсолот", "Production"),
      "<b>Ishlab chiqarish</b>\nTexkarta (retsept), marshrut varaqasi, bosqich/operatsiya, ishlab chiqarish buyurtmalari, yillik reja, vazifalar va xomashyo sarfi tavsiyasi — xomashyodan tayyor mahsulotgacha. Rasmiy tariflarda Basic va Pro darajalari bor.\n"
      "✅ Yopadi: xomashyo sarfi va tannarx noma'lum.\n🏪 Mos: sex, non, mebel, tikuv, oziq-ovqat.",
      "<b>Производство</b>\nТехкарта (рецептура), маршрутная карта, этап/операция, производственные заказы, годовой план, задачи и рекомендация по расходу сырья — от сырья до готовой продукции. В тарифах на официальном сайте есть уровни Basic и Pro.\n"
      "✅ Закрывает: расход сырья и себестоимость неизвестны.\n🏪 Подходит: цех, хлеб, мебель, пошив, продукты.",
      "<b>Истеҳсолот</b>\nХаритаи техникӣ (рецепт), варақаи масир, марҳила/амалиёт, фармоишҳои истеҳсолот, нақшаи солона, вазифаҳо ва тавсияи масрафи ашёи хом — аз ашёи хом то маҳсулоти тайёр. Дар тарифҳои сайти расмӣ сатҳҳои Basic ва Pro ҳаст.\n"
      "✅ Бартараф мекунад: масрафи ашёи хом ва арзиши аслӣ номаълум.\n🏪 Мувофиқ аст: корхона, нон, мебел, дӯзандагӣ, хӯрокворӣ.",
      "<b>Production</b>\nTech map (recipe), route sheet, step/operation, production orders, annual plan, tasks and a raw-material usage recommendation — from raw material to finished product. The official site's plans have Basic and Pro levels.\n"
      "✅ Closes: raw-material usage and cost price unknown.\n🏪 Fits: workshop, bakery, furniture, tailoring, food.",
      more=("p_raw", "h_techmap", "p_planning"), src="site"),

    E("m_distribution", "module",
      "distribyutsiya, distribyutsiya moduli, agentlar, savdo agentlari, tarqatish, kategoriya kesimida, agent savdosi, vositachi, mediator, "
      "дистрибуция, модуль дистрибуции, агенты, торговые агенты, развоз, по категориям, продажи агентов, посредник, "
      "дистрибутсия, модули дистрибутсия, агентҳо, агентҳои фурӯш, тақсимот, аз рӯи категория, фурӯши агент, миёнраҳ, "
      "distribution, distribution module, agents, sales agents, by category, agent sales, mediator, intermediary",
      ("Distribyutsiya", "Дистрибуция", "Дистрибутсия", "Distribution"),
      "<b>Distribyutsiya</b>\nAgentlar bo'yicha savdo, kategoriya kesimida hisobotlar, KPI sozlamalari; vositachi (mediator) kanallari bo'yicha tushum va prognoz.\n"
      "✅ Yopadi: agent ishini o'lchab bo'lmaydi.\n🏪 Mos: distribyutor, ulgurji.",
      "<b>Дистрибуция</b>\nПродажи по агентам, отчёты в разрезе категорий, настройки KPI; выручка и прогноз по каналам посредников (медиаторов).\n"
      "✅ Закрывает: работу агента нельзя измерить.\n🏪 Подходит: дистрибьютор, опт.",
      "<b>Дистрибутсия</b>\nФурӯш аз рӯи агентҳо, ҳисоботҳо аз рӯи категория, танзимоти KPI; даромад ва пешгӯӣ аз рӯи роҳҳои миёнравон (медиатор).\n"
      "✅ Бартараф мекунад: кори агентро андоза кардан мумкин нест.\n🏪 Мувофиқ аст: дистрибутор, яклухтфурӯшӣ.",
      "<b>Distribution</b>\nSales by agent, reports by category, KPI settings; revenue and forecast by mediator channels.\n"
      "✅ Closes: an agent's work cannot be measured.\n🏪 Fits: distributor, wholesale.",
      more=("p_agents", "m_staff")),

    E("m_restaurant", "module",
      "restoran moduli, stol, stollar, stol bron qilish, bron, ochiq chek, ochiq cheklar, bo'limlar, ofitsiant, stol hisobi, "
      "модуль ресторана, стол, столы, бронирование столов, бронь стола, открытые чеки, отделы, официант, счёт стола, "
      "модули тарабхона, миз, мизҳо, брони миз, чекҳои кушода, шӯъбаҳо, пешхизмат, "
      "restaurant module, table, tables, table booking, open tickets, table tabs, sections, waiter",
      ("Restoran", "Ресторан", "Тарабхона", "Restaurant"),
      "<b>Restoran</b>\nStol bron qilish, ochiq cheklar (stol hisobi) va bo'limlar. Ombor va kassa bilan birga ishlaydi.\n"
      "✅ Yopadi: stol va buyurtma tartibsizligi.\n🏪 Mos: kafe, restoran.",
      "<b>Ресторан</b>\nБронирование столов, открытые чеки (счета столов) и отделы. Работает вместе со складом и кассой.\n"
      "✅ Закрывает: беспорядок со столами и заказами.\n🏪 Подходит: кафе, ресторан.",
      "<b>Тарабхона</b>\nБрони мизҳо, чекҳои кушода (ҳисоби мизҳо) ва шӯъбаҳо. Якҷоя бо анбор ва хазина кор мекунад.\n"
      "✅ Бартараф мекунад: бетартибии миз ва фармоишҳо.\n🏪 Мувофиқ аст: қаҳвахона, тарабхона.",
      "<b>Restaurant</b>\nTable booking, open tickets (table tabs) and sections. Works together with warehouse and POS.\n"
      "✅ Closes: chaos with tables and orders.\n🏪 Fits: cafe, restaurant.",
      more=("m_pos", "sector_horeca")),

    E("m_staff", "module",
      "xodimlar, xodimlar moduli, lavozim, rollar, huquqlar, ruxsatlar, xodim bo'yicha savdo, kadrlar, hr, xodim qo'shish, kim nima qilgan, "
      "сотрудники, модуль сотрудников, должность, роли, права, доступы, продажи по сотрудникам, кадры, hr, добавить сотрудника, кто что делал, "
      "кормандон, модули кормандон, вазифа, нақшҳо, ҳуқуқҳо, иҷозатҳо, фурӯш аз рӯи корманд, кадрҳо, илова кардани корманд, кӣ чӣ кардааст, "
      "staff, staff module, position, roles, permissions, access rights, sales by employee, hr, add employee, who did what",
      ("Xodimlar", "Сотрудники", "Кормандон", "Staff"),
      "<b>Xodimlar</b>\nXodim va lavozimlar, rollar va huquqlar (kim nimani ko'ra oladi va qila oladi), xodim bo'yicha savdo. Rasmiy sayt xodimlar samaradorligini o'lchash va baholashni ham ko'rsatadi.\n"
      "✅ Yopadi: kim nima qilgani noma'lum.\n🏪 Mos: barcha biznes.",
      "<b>Сотрудники</b>\nСотрудники и должности, роли и права (кто что может видеть и делать), продажи по сотрудникам. Официальный сайт также называет измерение и оценку эффективности персонала.\n"
      "✅ Закрывает: неизвестно, кто что делал.\n🏪 Подходит: любой бизнес.",
      "<b>Кормандон</b>\nКормандон ва вазифаҳо, нақшҳо ва ҳуқуқҳо (кӣ чиро дида ва карда метавонад), фурӯш аз рӯи корманд. Сайти расмӣ ҳамчунин андозагирӣ ва баҳодиҳии самаранокии кормандонро нишон медиҳад.\n"
      "✅ Бартараф мекунад: маълум нест, ки кӣ чӣ кардааст.\n🏪 Мувофиқ аст: ҳар тиҷорат.",
      "<b>Staff</b>\nEmployees and positions, roles and permissions (who can see and do what), sales by employee. The official site also lists measuring and appraising staff performance.\n"
      "✅ Closes: nobody knows who did what.\n🏪 Fits: any business.",
      more=("p_staff", "h_kpi", "p_theft"), src="site"),

    E("m_analytics", "module",
      "top tovarlar, eng ko'p sotilgan, eng ko'p sotiladigan, топ товаров, топ товары, отчёт по топ товарам, самые продаваемые, "
      "tahlil, analitika, dashboard, abc tahlil, xyz tahlil, abc xyz, mijoz sog'lig'i, sotilmagan tovarlar, eng ko'p sotilgan, prognoz, ko'rsatkichlar, "
      "аналитика, дашборд, abc анализ, xyz анализ, abc xyz, здоровье клиента, непроданные товары, самые продаваемые, прогноз, показатели, "
      "таҳлил, аналитика, дашборд, таҳлили abc, саломатии муштарӣ, моли нафурӯхташуда, бештар фурӯхташуда, пешгӯӣ, нишондиҳандаҳо, "
      "analytics, dashboard, abc analysis, xyz analysis, customer health score, unsold goods, best sellers, forecast, metrics",
      ("Tahlil (dashboard)", "Аналитика", "Таҳлил", "Analytics"),
      "<b>Tahlil</b>\nDashboard, mahsulot va mijoz bo'yicha ABC/XYZ tahlil, mijoz «sog'lik balli» (xarid chastotasi, oxirgi xarid vaqti va summasi), sotilmagan va eng ko'p sotilgan tovarlar; rasmiy sayt ko'rsatkichlar va prognozni ham ko'rsatadi.\n"
      "✅ Yopadi: qaror sezgi bilan qabul qilinadi.\n🏪 Mos: barcha biznes.",
      "<b>Аналитика</b>\nДашборд, ABC/XYZ-анализ по товарам и клиентам, «здоровье» клиента (частота, давность и сумма покупок), непроданные и самые продаваемые товары; официальный сайт также называет показатели и прогнозы.\n"
      "✅ Закрывает: решения принимаются «на глаз».\n🏪 Подходит: любой бизнес.",
      "<b>Таҳлил</b>\nДашборд, таҳлили ABC/XYZ аз рӯи мол ва муштарӣ, «саломатии» муштарӣ (басомад, вақти охирин ва маблағи харид), моли нафурӯхташуда ва бештар фурӯхташуда; сайти расмӣ ҳамчунин нишондиҳандаҳо ва пешгӯиро нишон медиҳад.\n"
      "✅ Бартараф мекунад: қарор «бо ҳис» қабул мешавад.\n🏪 Мувофиқ аст: ҳар тиҷорат.",
      "<b>Analytics</b>\nDashboard, ABC/XYZ analysis by product and customer, customer “health score” (purchase frequency, recency and value), unsold and best-selling goods; the official site also lists metrics and forecasts.\n"
      "✅ Closes: decisions made by gut feeling.\n🏪 Fits: any business.",
      more=("reports", "p_profit", "p_loyalty"), src="site"),

    E("m_marketing", "module",
      "marketing, sms, sms shablon, eslatma, sms yuborish, xabar yuborish, keshbek, reklama, "
      "маркетинг, смс, смс шаблон, напоминание, рассылка, отправить смс, кешбэк, реклама, "
      "маркетинг, смс, шаблони смс, ёдраскунӣ, фиристодани смс, кешбэк, таблиғот, "
      "marketing, sms, sms template, reminder, send sms, mailing, cashback, advertising",
      ("Marketing (SMS)", "Маркетинг (SMS)", "Маркетинг (SMS)", "Marketing (SMS)"),
      "<b>Marketing</b>\nSMS shablonlar, eslatmalar va keshbek.\n✅ Yopadi: mijozni qaytarish yo'q.\n🏪 Mos: chakana, xizmat.",
      "<b>Маркетинг</b>\nSMS-шаблоны, напоминания и кешбэк.\n✅ Закрывает: нет работы по возврату клиентов.\n🏪 Подходит: розница, услуги.",
      "<b>Маркетинг</b>\nШаблонҳои SMS, ёдраскуниҳо ва кешбэк.\n✅ Бартараф мекунад: баргардонидани муштарӣ нест.\n🏪 Мувофиқ аст: чакана, хизматрасонӣ.",
      "<b>Marketing</b>\nSMS templates, reminders and cashback.\n✅ Closes: no work on winning customers back.\n🏪 Fits: retail, services.",
      more=("p_loyalty", "h_cashback")),

    E("m_logistics", "module",
      "logistika, yetkazib berish, dostavka, kuryer, yetkazib berishni nazorat, haydovchi, "
      "логистика, доставка, курьер, контроль доставки, водитель, "
      "логистика, расонидан, доставка, курер, назорати расонидан, ронанда, "
      "logistics, delivery, courier, delivery control, driver, shipping",
      ("Logistika", "Логистика", "Логистика", "Logistics"),
      "<b>Logistika</b>\nRasmiy sayt yetkazib berishni real vaqtda nazorat qilishni BITO imkoniyati sifatida ko'rsatadi. Qaysi darajada (marshrut, kuryer, holat kuzatuvi) va qaysi paketda borligini mutaxassis aniqlaydi.",
      "<b>Логистика</b>\nОфициальный сайт называет контроль доставки в реальном времени возможностью BITO. В каком объёме (маршруты, курьеры, отслеживание статуса) и в каком пакете — уточнит специалист.",
      "<b>Логистика</b>\nСайти расмӣ назорати расониданро дар вақти воқеӣ ҳамчун имконияти BITO нишон медиҳад. Дар кадом дараҷа (масир, курер, пайгирии ҳолат) ва дар кадом пакет — мутахассис аниқ мекунад.",
      "<b>Logistics</b>\nThe official site lists real-time delivery control as a BITO capability. To what extent (routes, couriers, status tracking) and in which package — a specialist will confirm.",
      more=("m_distribution", "modules"), src="site"),

    E("m_marking", "module",
      "markirovka, belgi, kod bilan kuzatish, tovarni kuzatish, seriya raqami, marka, kuzatuv, datamatrix, "
      "маркировка, метки, отслеживание товара, серийный номер, прослеживаемость, "
      "маркировка, нишона, пайгирии мол, рақами силсилавӣ, пайгирӣ, "
      "marking, marks, traceability, serial number, item tracing, track each item",
      ("Markirovka", "Маркировка", "Маркировка", "Marking"),
      "<b>Markirovka</b>\nRasmiy sayt har bir mahsulotni belgilar orqali belgilash va kuzatishni ko'rsatadi; BITO'da hisobdan chiqarish va ko'chirish hujjatlarida ham markirovka kodlari ko'rsatiladi. Qaysi turdagi kodlar (masalan, davlat markirovkasi) qo'llab-quvvatlanishini mutaxassis tasdiqlaydi.",
      "<b>Маркировка</b>\nОфициальный сайт называет маркировку и отслеживание каждой единицы товара по меткам; в BITO коды маркировки указываются и в документах списания и перемещения. Какие типы кодов поддерживаются (например, государственная маркировка) — подтвердит специалист.",
      "<b>Маркировка</b>\nСайти расмӣ нишонагузорӣ ва пайгирии ҳар як воҳиди молро аз рӯи нишонаҳо нишон медиҳад; дар BITO рамзҳои маркировка дар ҳуҷҷатҳои хориҷ аз ҳисоб ва интиқол низ нишон дода мешаванд. Кадом навъи рамзҳо дастгирӣ мешавад (масалан, маркировкаи давлатӣ) — мутахассис тасдиқ мекунад.",
      "<b>Marking</b>\nThe official site lists marking and tracing each item by marks; in BITO marking codes are also entered on write-off and transfer documents. Which code types are supported (for example state marking) — a specialist will confirm.",
      more=("m_warehouse", "p_expiry"), src="site"),

    E("multi_currency", "module",
      "valyuta, ko'p valyuta, dollar, somoni, rubl, valyuta kursi, ayirboshlash, valyutada hisob, kurs, "
      "валюта, мультивалюта, доллар, сомони, рубль, курс валют, обмен валют, учёт в валюте, курс, "
      "асъор, чандасъора, доллар, сомонӣ, рубл, қурби асъор, табдили асъор, ҳисоб бо асъор, қурб, "
      "currency, multi currency, dollar, somoni, ruble, exchange rate, currency exchange, accounting in currency",
      ("Ko'p valyuta", "Мультивалютность", "Чандасъора", "Multi-currency"),
      "<b>Ko'p valyuta</b>\nBITO ko'p valyutali hisobni ko'rsatadi: valyutalar va kurslar sozlanadi, valyuta ayirboshlash hujjatlari yuritiladi. Tojikiston uchun somoni va dollar bilan ishlash sozlamasini mutaxassis aniq tasdiqlaydi.",
      "<b>Мультивалютность</b>\nBITO поддерживает учёт в нескольких валютах: настраиваются валюты и курсы, ведутся документы обмена валют. Работу в сомони и долларах для Таджикистана точно подтвердит специалист.",
      "<b>Чандасъора</b>\nBITO ҳисобро бо якчанд асъор дастгирӣ мекунад: асъорҳо ва қурбҳо танзим мешаванд, ҳуҷҷатҳои табдили асъор нигоҳ дошта мешаванд. Кор бо сомонӣ ва доллар барои Тоҷикистонро мутахассис дақиқ тасдиқ мекунад.",
      "<b>Multi-currency</b>\nBITO supports multi-currency accounting: currencies and rates are configured and currency-exchange documents are kept. A specialist will confirm exactly how somoni and dollars are handled for Tajikistan.",
      more=("m_finance", "fiscal"), src="site"),

    E("reports", "module",
      "xodimlar bo'yicha savdo hisoboti, xodim bo'yicha hisobot, sotuvchilar bo'yicha hisobot, отчёт продаж по сотрудникам, отчёт по сотрудникам, "
      "отчёт по продавцам, ҳисобот аз рӯи кормандон, "
      "hisobotlar, hisobotlar ro'yxati, qanday hisobotlar bor, savdo hisoboti, hisobot turlari, kunlik hisobot, oylik hisobot, "
      "отчёты, список отчётов, какие отчёты есть, отчёт по продажам, виды отчётов, дневной отчёт, месячный отчёт, "
      "ҳисоботҳо, рӯйхати ҳисоботҳо, кадом ҳисоботҳо ҳаст, ҳисоботи фурӯш, намудҳои ҳисобот, ҳисоботи рӯзона, ҳисоботи моҳона, "
      "reports, list of reports, what reports, sales report, report types, daily report, monthly report",
      ("Hisobotlar", "Отчёты", "Ҳисоботҳо", "Reports"),
      "<b>Hisobotlar</b>\n📊 <b>Savdo:</b> xodim, kategoriya, mijoz, tovar, to'lov usuli, yetkazib beruvchi va vositachi bo'yicha.\n"
      "💰 <b>Moliya:</b> Foyda-zarar (P&amp;L), Cash-flow, balans, debitor/kreditor qarz, nasiya rejalari.\n"
      "📦 <b>Ombor:</b> qoldiq, ko'chirishlar, sabab bo'yicha hisobdan chiqarishlar, sotilmagan tovarlar.\n"
      "🧾 <b>Kassa:</b> smena, kirim-chiqim, xodim va tovar reytingi.\n🧠 <b>Tahlil:</b> ABC/XYZ, mijoz «sog'lik balli», narx og'ishi.\nKunlik, haftalik, oylik va yillik ko'rinishda; Excel'ga eksport mumkin.",
      "<b>Отчёты</b>\n📊 <b>Продажи:</b> по сотрудникам, категориям, клиентам, товарам, способам оплаты, поставщикам и посредникам.\n"
      "💰 <b>Финансы:</b> прибыли и убытки (P&amp;L), Cash-flow, баланс, дебиторка/кредиторка, планы рассрочки.\n"
      "📦 <b>Склад:</b> остатки, перемещения, списания по причинам, непроданные товары.\n"
      "🧾 <b>Касса:</b> смены, приход-расход, рейтинг сотрудников и товаров.\n🧠 <b>Аналитика:</b> ABC/XYZ, «здоровье» клиента, отклонение цены.\nЗа день, неделю, месяц и год; экспорт в Excel.",
      "<b>Ҳисоботҳо</b>\n📊 <b>Фурӯш:</b> аз рӯи корманд, категория, муштарӣ, мол, усули пардохт, таъминкунанда ва миёнрав.\n"
      "💰 <b>Молия:</b> фоида ва зиён (P&amp;L), Cash-flow, баланс, қарзи дебитор/кредитор, нақшаҳои насия.\n"
      "📦 <b>Анбор:</b> бақия, интиқолҳо, хориҷ аз ҳисоб аз рӯи сабаб, моли нафурӯхташуда.\n"
      "🧾 <b>Хазина:</b> мубодила, воридот-содирот, рейтинги корманд ва мол.\n🧠 <b>Таҳлил:</b> ABC/XYZ, «саломатии» муштарӣ, фарқи нарх.\nБарои рӯз, ҳафта, моҳ ва сол; экспорт ба Excel.",
      "<b>Reports</b>\n📊 <b>Sales:</b> by employee, category, customer, product, payment method, supplier and mediator.\n"
      "💰 <b>Finance:</b> profit and loss (P&amp;L), cash flow, balance, receivables/payables, instalment plans.\n"
      "📦 <b>Warehouse:</b> stock, transfers, write-offs by reason, unsold goods.\n"
      "🧾 <b>POS:</b> shifts, income-expense, employee and product ranking.\n🧠 <b>Analytics:</b> ABC/XYZ, customer “health score”, price deviation.\nDaily, weekly, monthly and yearly; export to Excel.",
      more=("m_analytics", "export", "m_finance"), src="site"),

    E("installments", "module",
      "nasiyaga sotish, nasiyaga sotsa, nasiyaga savdo, nasiya savdo, muddatli to'lov, продажа в рассрочку, фурӯш ба насия, "
      "nasiya, bo'lib to'lash, muddatli to'lov, rassrochka, nasiya savdo, nasiya hisobi, kreditga sotish, "
      "рассрочка, в рассрочку, продажа в кредит, учёт рассрочки, платёж по частям, "
      "насия, пардохти қисмӣ, фурӯш бо насия, ҳисоби насия, пардохт ба қисмҳо, "
      "instalments, installments, pay in parts, credit sales, pay later, installment plan",
      ("Nasiya (bo'lib to'lash)", "Рассрочка", "Насия", "Instalments"),
      "<b>Nasiya (bo'lib to'lash)</b>\nKassada nasiya savdosi yuritiladi, bo'lib to'lash rejalari va hisobotlari bor (jami, to'langan, muddati o'tgan). Rasmiy sayt BITO'ni nasiyaga savdo qiluvchi bizneslar uchun ham mo'ljallangan deb ko'rsatadi.\n"
      "✅ Yopadi: nasiya daftarda qolib ketadi, kim qancha qarzdorligi noma'lum.",
      "<b>Рассрочка</b>\nНа кассе ведутся продажи в рассрочку, есть планы рассрочки и отчёты по ним (всего, оплачено, просрочено). Официальный сайт называет BITO подходящим и для бизнеса, продающего в рассрочку.\n"
      "✅ Закрывает: долги остаются в тетради, неизвестно, кто сколько должен.",
      "<b>Насия</b>\nДар хазина фурӯш бо насия мешавад, нақшаҳои пардохти қисмӣ ва ҳисоботҳо ҳаст (ҷамъ, пардохтшуда, мӯҳлаташ гузашта). Сайти расмӣ BITO-ро барои тиҷоратҳои бо насия фурӯшанда низ мувофиқ нишон медиҳад.\n"
      "✅ Бартараф мекунад: насия дар дафтар мемонад, маълум нест, ки кӣ чӣ қадар қарздор аст.",
      "<b>Instalments</b>\nInstalment sales are handled at the POS, with instalment plans and reports (total, paid, overdue). The official site names businesses selling on instalments among BITO's target segments.\n"
      "✅ Closes: debts stay in a notebook, nobody knows who owes how much.",
      more=("p_debts", "m_pos", "m_finance"), src="site"),
]
