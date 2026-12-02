"""BITO haqida umumiy bilim: nima, kim uchun, platforma, tillar, integratsiya, qo'llab-quvvatlash, narx/muddat/soliq (admin bazasidan), e'tirozlar.

Manbalar: rasmiy sayt bito.uz (src="site" — javobga manba qatori qo'shiladi), TZ modullari (knowledge.MODULES), admin bazasi (data/admin_kb.json).
Tasdiqlanmagan narsa (Tojikiston narxi, soliq, texnik tafsilot) — "mutaxassis aniqlaydi".
"""
from __future__ import annotations

from .core import E

ENTRIES = [
    E("about", "about",
      "bito nima, bito haqida, bito kim, bu nima, nima bu dastur, dastur haqida, tizim haqida, bito tizimi, bito dasturi, "
      "что такое бито, бито это, о системе, о программе, расскажите о бито, что это за система, "
      "бито чист, бито чи аст, дар бораи бито, дар бораи система, "
      "what is bito, about bito, tell me about bito, what does bito do, bito erp",
      ("BITO nima?", "Что такое BITO?", "BITO чист?", "What is BITO?"),
      "<b>BITO</b> — biznesni to'liq avtomatlashtiradigan ERP tizimi va ekotizim (ERP, to'lovlar, AI).\n\n"
      "🧩 <b>Nimalarni qamraydi:</b> kassa (POS), ombor, xarid, savdo va CRM, narx va chegirmalar, moliya (foyda-zarar, cash-flow), ishlab chiqarish, "
      "distribyutsiya, restoran, xodimlar va KPI, tahlil va hisobotlar, marketing (SMS, keshbek), integratsiyalar (API).\n"
      "🏪 <b>Kimlar uchun:</b> chakana va ulgurji savdo, distribyutsiya, ishlab chiqarish, kafe-restoran, xizmat ko'rsatish.\n"
      "📱 <b>Qanday ishlaydi:</b> veb va mobil — telefon, kompyuter, planshet; onlayn va oflayn.\n"
      "🏢 <b>Kompaniya:</b> Toshkentda yaratilgan, asoschisi — Uchqun Tulavov; O'zbekiston, Qozog'iston va Tojikistonda ishlaydi. Tojikistonda — BITO Tajikistan jamoasi.\n"
      "👉 Narx biznesingizga qarab — bepul auditdan keyin mutaxassis aytadi (/start).",
      "<b>BITO</b> — ERP-система и экосистема для полной автоматизации бизнеса (ERP, платежи, AI).\n\n"
      "🧩 <b>Что охватывает:</b> касса (POS), склад, закупки, продажи и CRM, цены и скидки, финансы (прибыль и убытки, cash-flow), производство, "
      "дистрибуция, ресторан, сотрудники и KPI, аналитика и отчёты, маркетинг (SMS, кешбэк), интеграции (API).\n"
      "🏪 <b>Для кого:</b> розничная и оптовая торговля, дистрибуция, производство, кафе и рестораны, услуги.\n"
      "📱 <b>Как работает:</b> веб и мобильное приложение — телефон, компьютер, планшет; онлайн и офлайн.\n"
      "🏢 <b>Компания:</b> создана в Ташкенте, основатель — Учкун Тулавов; работает в Узбекистане, Казахстане и Таджикистане. В Таджикистане — команда BITO Tajikistan.\n"
      "👉 Цена — под ваш бизнес, её назовёт специалист после бесплатного аудита (/start).",
      "<b>BITO</b> — системаи ERP ва экосистема барои автоматикунонии пурраи тиҷорат (ERP, пардохтҳо, AI).\n\n"
      "🧩 <b>Чиро фаро мегирад:</b> хазина (POS), анбор, харид, фурӯш ва CRM, нарх ва тахфифҳо, молия (фоида ва зиён, cash-flow), истеҳсолот, "
      "дистрибутсия, тарабхона, кормандон ва KPI, таҳлил ва ҳисоботҳо, маркетинг (SMS, кешбэк), интегратсияҳо (API).\n"
      "🏪 <b>Барои кӣ:</b> савдои чаканаву яклухт, дистрибутсия, истеҳсолот, қаҳвахонаву тарабхона, хизматрасонӣ.\n"
      "📱 <b>Чӣ тавр кор мекунад:</b> веб ва мобилӣ — телефон, компютер, планшет; онлайн ва офлайн.\n"
      "🏢 <b>Ширкат:</b> дар Тошканд сохта шудааст, асосгузор — Учқун Тулавов; дар Ӯзбекистон, Қазоқистон ва Тоҷикистон кор мекунад. Дар Тоҷикистон — дастаи BITO Tajikistan.\n"
      "👉 Нарх мувофиқи тиҷорати шумо — баъди аудити ройгон мутахассис мегӯяд (/start).",
      "<b>BITO</b> is an ERP system and ecosystem that fully automates a business (ERP, payments, AI).\n\n"
      "🧩 <b>What it covers:</b> POS, warehouse, purchasing, sales and CRM, pricing and discounts, finance (P&amp;L, cash flow), production, "
      "distribution, restaurant, staff and KPI, analytics and reports, marketing (SMS, cashback), integrations (API).\n"
      "🏪 <b>Who it's for:</b> retail and wholesale, distribution, manufacturing, cafes and restaurants, services.\n"
      "📱 <b>How it works:</b> web and mobile — phone, computer, tablet; online and offline.\n"
      "🏢 <b>Company:</b> founded in Tashkent, founder — Uchkun Tulavov; works in Uzbekistan, Kazakhstan and Tajikistan. In Tajikistan — the BITO Tajikistan team.\n"
      "👉 The price fits your business — a specialist names it after the free audit (/start).",
      more=("company", "modules", "trial_demo"), src="site"),

    E("company", "about",
      "bito egasi, bito egalari, bito asoschisi, asoschisi kim, kim yaratgan, kim ochgan, bito kompaniyasi, bito qaysi davlatniki, bito qayerniki, bito tarixi, "
      "uchqun tulavov, tulavov, bito direktori, bito investorlari, bito academy, "
      "владелец бито, владельцы, основатель, кто создал, кто основал, чья компания, компания бито, история бито, откуда бито, директор, инвесторы, "
      "соҳиби бито, соҳибони бито, асосгузор, кӣ сохтааст, ширкати бито, таърихи бито, аз куҷост, "
      "who owns bito, owner, owners, founder of bito, founder, who created bito, bito company, bito history, where is bito from, ceo, investors",
      ("BITO kompaniyasi va asoschisi", "Компания и основатель", "Ширкат ва асосгузор", "Company and founder"),
      "<b>BITO kompaniyasi</b>\n🏢 BITO — Toshkentda (O'zbekiston) yaratilgan biznesni avtomatlashtirish ekotizimi: ERP, to'lov (FinTech) va AI yo'nalishlari.\n"
      "👤 Asoschisi va bosh direktori (Founder &amp; CEO) — <b>Uchqun Tulavov</b>.\n"
      "📅 Birinchi versiya 2019-yilda chiqqan; bulutli (SaaS) «Bito 2.0» — 2023-yil dekabrdan.\n"
      "📈 Kompaniya ma'lumotiga ko'ra 2 000 dan ortiq kompaniya va 14 000 foydalanuvchi ishlatadi (saytda — 2 500+ biznes).\n"
      "🤝 Investorlar: Aloqa Ventures, IT Park Ventures, MOST Ventures; Startup Garage va Plug and Play akseleratorlarida qatnashgan.\n"
      "🎓 Xodimlar va hamkorlarni o'qitish uchun «Bito Academy» bor.\n"
      "🌍 O'zbekiston, Qozog'iston va Tojikistonda ishlaydi; Tojikistonda joriy etishni BITO Tajikistan jamoasi amalga oshiradi.",
      "<b>Компания BITO</b>\n🏢 BITO — экосистема автоматизации бизнеса, созданная в Ташкенте (Узбекистан): ERP, платёжные (FinTech) и AI-направления.\n"
      "👤 Основатель и генеральный директор (Founder &amp; CEO) — <b>Учкун Тулавов</b>.\n"
      "📅 Первая версия вышла в 2019 году; облачная (SaaS) «Bito 2.0» — с декабря 2023 года.\n"
      "📈 По данным компании, ею пользуются более 2 000 компаний и 14 000 пользователей (на сайте — 2 500+ бизнесов).\n"
      "🤝 Инвесторы: Aloqa Ventures, IT Park Ventures, MOST Ventures; участвовала в акселераторах Startup Garage и Plug and Play.\n"
      "🎓 Для обучения сотрудников и партнёров есть «Bito Academy».\n"
      "🌍 Работает в Узбекистане, Казахстане и Таджикистане; в Таджикистане внедрение выполняет команда BITO Tajikistan.",
      "<b>Ширкати BITO</b>\n🏢 BITO — экосистемаи автоматикунонии тиҷорат, ки дар Тошканд (Ӯзбекистон) сохта шудааст: самтҳои ERP, пардохт (FinTech) ва AI.\n"
      "👤 Асосгузор ва директори генералӣ (Founder &amp; CEO) — <b>Учқун Тулавов</b>.\n"
      "📅 Версияи аввал соли 2019 баромад; «Bito 2.0»-и абрӣ (SaaS) — аз декабри соли 2023.\n"
      "📈 Ба гуфтаи ширкат, зиёда аз 2 000 ширкат ва 14 000 корбар истифода мебаранд (дар сайт — 2 500+ тиҷорат).\n"
      "🤝 Сармоягузорон: Aloqa Ventures, IT Park Ventures, MOST Ventures; дар акселераторҳои Startup Garage ва Plug and Play иштирок кардааст.\n"
      "🎓 Барои омӯзиши кормандон ва шарикон «Bito Academy» ҳаст.\n"
      "🌍 Дар Ӯзбекистон, Қазоқистон ва Тоҷикистон кор мекунад; дар Тоҷикистон ҷорӣ намуданро дастаи BITO Tajikistan иҷро мекунад.",
      "<b>BITO the company</b>\n🏢 BITO is a business-automation ecosystem founded in Tashkent (Uzbekistan): ERP, payments (FinTech) and AI.\n"
      "👤 Founder &amp; CEO — <b>Uchkun Tulavov</b>.\n"
      "📅 First version released in 2019; the cloud (SaaS) “Bito 2.0” since December 2023.\n"
      "📈 According to the company, more than 2 000 companies and 14 000 users use it (the site says 2 500+ businesses).\n"
      "🤝 Investors: Aloqa Ventures, IT Park Ventures, MOST Ventures; it took part in the Startup Garage and Plug and Play accelerators.\n"
      "🎓 “Bito Academy” trains staff and partners.\n"
      "🌍 Works in Uzbekistan, Kazakhstan and Tajikistan; in Tajikistan implementation is done by the BITO Tajikistan team.",
      more=("about", "scale", "where"), src="press"),

    E("who_for", "about",
      "kimlar uchun, kimga mos, qaysi biznes uchun, kim foydalanadi, qaysi sohalar, qaysi turdagi biznes, biznes turlari, soha, "
      "для кого, кому подходит, какие бизнесы, для какого бизнеса, какие сферы, отрасли, "
      "барои кӣ, барои кадом тиҷорат, кадом соҳа, соҳаҳо, "
      "who is it for, which businesses, what industries, who uses bito, suitable for, business types",
      ("Kimlar uchun?", "Для кого?", "Барои кӣ?", "Who is it for?"),
      "<b>Kimlar uchun?</b>\nBITO chakana va onlayn savdo, nasiya (bo'lib to'lash) savdosi, ulgurji va distribyutsiya hamda ishlab chiqarish uchun mo'ljallangan.\n"
      "Audit quyidagi sohalar uchun sozlangan: oziq-ovqat do'koni, qurilish mollari, kiyim-poyabzal, ulgurji/distribyutor, ishlab chiqarish, kafe/restoran, xizmat ko'rsatish.\n"
      "👉 Sohangizni yozing — qaysi modullar mos kelishini aytaman.",
      "<b>Для кого?</b>\nBITO рассчитан на розничную и онлайн-торговлю, продажи в рассрочку, опт и дистрибуцию, а также производство.\n"
      "Аудит настроен для сфер: продуктовый магазин, стройматериалы, одежда и обувь, опт/дистрибуция, производство, кафе/ресторан, услуги.\n"
      "👉 Напишите вашу сферу — подскажу, какие модули подойдут.",
      "<b>Барои кӣ?</b>\nBITO барои савдои чаканаву онлайн, фурӯш бо насия (пардохти қисмӣ), яклухтфурӯшӣ ва дистрибутсия ҳамчунин истеҳсолот пешбинӣ шудааст.\n"
      "Аудит барои соҳаҳои зерин танзим шудааст: мағозаи хӯрокворӣ, молҳои сохтмонӣ, либос ва пойафзол, яклухтфурӯшӣ/дистрибутор, истеҳсолот, қаҳвахона/тарабхона, хизматрасонӣ.\n"
      "👉 Соҳаатонро нависед — мегӯям, кадом модулҳо мувофиқанд.",
      "<b>Who is it for?</b>\nBITO is built for retail and online trade, instalment sales, wholesale and distribution, and manufacturing.\n"
      "The audit is tuned for: grocery shop, building materials, clothing and shoes, wholesale/distribution, production, cafe/restaurant, services.\n"
      "👉 Tell me your line of business and I will suggest the modules that fit.",
      more=("modular", "modules", "trial_demo"), src="site"),

    E("no_pharmacy", "about",
      "dorixona, apteka, dorixona uchun, apteka uchun, dorixonam bor, dori, dorilar, аптека, для аптеки, аптеку, лекарства, дорухона, дорихона, барои дорухона, дору, "
      "pharmacy, drugstore, for a pharmacy",
      ("Dorixona / apteka", "Аптека", "Дорухона", "Pharmacy"),
      "<b>Dorixona / apteka</b>\nBITO dorixona va aptekalar bilan ishlamaydi — bu soha uchun mo'ljallanmagan. Savdo, ombor, ishlab chiqarish yoki boshqa biznesingiz bo'lsa — bemalol so'rang 🙂",
      "<b>Аптека</b>\nBITO не работает с аптеками — система не предназначена для этой сферы. Если у вас торговля, склад, производство или другой бизнес — спрашивайте 🙂",
      "<b>Дорухона</b>\nBITO бо дорухонаҳо кор намекунад — система барои ин соҳа пешбинӣ нашудааст. Агар савдо, анбор, истеҳсолот ё тиҷорати дигар дошта бошед — бемалол пурсед 🙂",
      "<b>Pharmacy</b>\nBITO does not work with pharmacies — it is not designed for this sector. If you run trade, a warehouse, production or another business, just ask 🙂",
      more=("who_for", "modules")),

    E("modular", "about",
      "kichik biznes, kichik biznesga mosmi, kichik do'kon, faqat kerakli, modulli, bitta modul, faqat kassa, faqat ombor, "
      "малый бизнес, небольшой бизнес, маленький магазин, только нужное, модульная, подходит ли малому, "
      "барои тиҷорати хурд, тиҷорати хурд, мағозаи хурд, "
      "small business, small shop, only what i need, modular, is it suitable for small, start small",
      ("Kichik biznesga mosmi?", "Подходит малому бизнесу?", "Барои тиҷорати хурд?", "Good for small business?"),
      "<b>Kichik biznesga mosmi?</b>\nHa. BITO modulli: faqat kerakli funksiyalarni yoqasiz (masalan, kassa + ombor), biznes o'sgach — moliya, CRM, ishlab chiqarish, distribyutsiyani qo'shasiz.\n"
      "Narx biznesingizga qarab — auditdan keyin mutaxassis aytadi.",
      "<b>Подходит ли малому бизнесу?</b>\nДа. BITO модульный: включаете только нужные функции (например, касса + склад), а по мере роста добавляете финансы, CRM, производство, дистрибуцию.\n"
      "Цена — под ваш бизнес, её назовёт специалист после аудита.",
      "<b>Оё барои тиҷорати хурд мувофиқ аст?</b>\nҲа. BITO модулӣ аст: танҳо функсияҳои лозимиро фаъол мекунед (масалан, хазина + анбор) ва бо рушди тиҷорат молия, CRM, истеҳсолот, дистрибутсияро илова мекунед.\n"
      "Нарх — мувофиқи тиҷорати шумо, баъди аудит мутахассис мегӯяд.",
      "<b>Is it suitable for a small business?</b>\nYes. BITO is modular: you switch on only what you need (for example POS + warehouse) and add finance, CRM, production or distribution as you grow.\n"
      "The price fits your business — a specialist names it after the audit.",
      more=("price", "modules", "who_for"), src="site"),

    E("erp_crm", "about",
      "erp crm farqi, crm nima, crm va erp, erp bilan crm, crm kerakmi, erp nima uchun, erp nima, "
      "отличие erp от crm, что такое erp, что такое crm, зачем erp, crm и erp, "
      "фарқи erp ва crm, crm чист, erp чист, "
      "difference between erp and crm, what is crm, what is erp, crm vs erp",
      ("ERP va CRM farqi", "ERP и CRM: разница", "Фарқи ERP ва CRM", "ERP vs CRM"),
      "<b>ERP va CRM</b>\n• <b>CRM</b> — mijozlar va savdo bilan ishlash: baza, buyurtmalar, vazifalar.\n"
      "• <b>ERP</b> — CRM'ga qo'shimcha ombor, moliya, xarid, ishlab chiqarish va xodimlarni bitta tizimda birlashtiradi.\n"
      "BITO'da ikkalasi birga ishlaydi: mijoz → buyurtma → ombor → to'lov → hisobot.",
      "<b>ERP и CRM</b>\n• <b>CRM</b> — работа с клиентами и продажами: база, заказы, задачи.\n"
      "• <b>ERP</b> — помимо CRM объединяет склад, финансы, закупки, производство и сотрудников в одной системе.\n"
      "В BITO они работают вместе: клиент → заказ → склад → оплата → отчёт.",
      "<b>ERP ва CRM</b>\n• <b>CRM</b> — кор бо муштариён ва фурӯш: пойгоҳ, фармоишҳо, вазифаҳо.\n"
      "• <b>ERP</b> — ғайр аз CRM анбор, молия, харид, истеҳсолот ва кормандонро дар як система муттаҳид мекунад.\n"
      "Дар BITO ҳарду якҷоя кор мекунанд: муштарӣ → фармоиш → анбор → пардохт → ҳисобот.",
      "<b>ERP and CRM</b>\n• <b>CRM</b> — working with customers and sales: database, orders, tasks.\n"
      "• <b>ERP</b> — on top of CRM it joins warehouse, finance, purchasing, production and staff in one system.\n"
      "In BITO both work together: customer → order → warehouse → payment → report.",
      more=("m_crm", "modules"), src="site"),

    E("excel_switch", "about",
      "excel bilan farqi, exceldan farqi, чем лучше excel, чем лучше экселя, фарқ аз excel, excel, excelda yuritaman, exceldan o'tish, daftar, daftarda, excel yetarli, excel kifoya, nega erp, qachon erp kerak, excel ishlataman, menda excel bor, daftarda yozaman, "
      "эксель, excel хватает, тетрадь, когда нужен erp, зачем erp если есть excel, переход с excel, эксел, у меня excel, веду в тетради, "
      "дафтар, чаро erp, кай erp лозим, excel кифоя аст, дар дафтар менависам, "
      "when do i need erp, excel is enough, switch from excel, spreadsheet, notebook, i use excel",
      ("Excel yetmaydimi?", "Excel недостаточно?", "Excel кифоя нест?", "Is Excel enough?"),
      "<b>Excel yoki daftar yetmay qolganda</b>\nExcel'da hisob yuritayotganingiz yaxshi — demak tartibni qadrlaysiz. Lekin Excel kecha qaysi smenada kamomad chiqqanini, "
      "qaysi tovar 3 oydan beri sotilmayotganini, kim nasiyani o'tkazib yuborganini aytmaydi.\n"
      "• Excel'da bir vaqtda bitta odam ishlaydi — BITO'da kassirlar va omborchi bir vaqtda.\n• Faylni ochgan har kim tannarx va foydani ko'radi — BITO'da rollar bor.\n"
      "• Qatorni kim o'chirgani noma'lum — BITO'da amallar tarixi bor.\n• Fayl buziladi yoki kompyuter bilan yo'qoladi — BITO bulutda.\n"
      "• Excel o'zi ogohlantirmaydi — BITO tovar tugashi va qarz muddati haqida o'zi aytadi.\n"
      "Daftarda ham nasiya yo'qoladi. BITO telefonda ishlaydi, Excel ro'yxatingizni tizimga yuklab beramiz.\n👉 Hisobni hozir nimada yuritasiz — auditda aniq ko'rsataman.",
      "<b>Когда Excel или тетрадь уже не справляются</b>\nХорошо, что вы ведёте учёт в Excel — значит, цените порядок. Но Excel не скажет, в какую смену вчера была недостача, "
      "какой товар не продаётся 3 месяца и кто пропустил платёж по рассрочке.\n"
      "• В Excel одновременно работает один человек — в BITO кассиры и кладовщик одновременно.\n• Кто открыл файл, видит себестоимость и прибыль — в BITO есть роли.\n"
      "• Неизвестно, кто удалил строку — в BITO есть история действий.\n• Файл ломается или пропадает вместе с компьютером — BITO в облаке.\n"
      "• Excel сам не предупреждает — BITO сам сообщит, что товар заканчивается или подошёл срок долга.\n"
      "В тетради долги тоже теряются. BITO работает на телефоне, а ваш список из Excel мы загрузим в систему.\n👉 Напишите, в чём ведёте учёт сейчас — покажу на аудите конкретно.",
      "<b>Вақте ки Excel ё дафтар намерасад</b>\nХуб аст, ки ҳисобро дар Excel мебаред — пас тартибро қадр мекунед. Аммо Excel намегӯяд, ки дирӯз дар кадом смена камомад шуд, "
      "кадом мол 3 моҳ боз фурӯхта намешавад ва кӣ пардохти насияро гузаронд.\n"
      "• Дар Excel дар як вақт як нафар кор мекунад — дар BITO хазинадорон ва анбордор якҷоя.\n• Ҳар кӣ файлро кушояд, арзиши аслӣ ва фоидаро мебинад — дар BITO нақшҳо ҳаст.\n"
      "• Маълум нест, ки сатрро кӣ нест кард — дар BITO таърихи амалҳо ҳаст.\n• Файл вайрон мешавад ё бо компютер гум мешавад — BITO дар абр аст.\n"
      "• Excel худаш огоҳ намекунад — BITO дар бораи тамом шудани мол ва мӯҳлати қарз худаш мегӯяд.\n"
      "Дар дафтар ҳам насия гум мешавад. BITO дар телефон кор мекунад, рӯйхати Excel-и шуморо ба система бор мекунем.\n👉 Нависед, ки ҳоло ҳисобро дар чӣ мебаред — дар аудит мушаххас нишон медиҳам.",
      "<b>When Excel or a notebook is not enough</b>\nIt's good that you keep records in Excel — you value order. But Excel won't tell you which shift had a shortage yesterday, "
      "which item hasn't sold for 3 months, or who missed an instalment.\n"
      "• In Excel one person works at a time — in BITO cashiers and the storekeeper work at once.\n• Anyone who opens the file sees cost and profit — BITO has roles.\n"
      "• Nobody knows who deleted a row — BITO keeps an action history.\n• The file breaks or is lost with the computer — BITO is in the cloud.\n"
      "• Excel never warns you — BITO tells you when stock runs low or a debt is due.\n"
      "Notebooks lose debts too. BITO works on a phone, and we load your Excel list into the system.\n👉 Tell me what you use now — I will show it concretely in the audit.",
      more=("p_manual", "migration", "audit_log")),

    E("platforms", "about",
      "qaysi qurilmada, qurilma, telefon, telefonda, telefonda ishlaydi, telefonda ishlaydimi, kompyuter, kompyuterda, planshet, planshetda, mobil ilova, ilova, app, ios, android, iphone, web, veb, brauzer, windows, mac, linux, "
      "на каком устройстве, устройство, телефон, на телефоне, компьютер, на компьютере, планшет, мобильное приложение, приложение, веб, браузер, "
      "дар кадом дастгоҳ, барномаи мобилӣ, барнома, "
      "which device, mobile app, phone, tablet, computer, browser, web version, desktop",
      ("Qaysi qurilmalarda?", "На каких устройствах?", "Дар кадом дастгоҳҳо?", "Which devices?"),
      "<b>Qaysi qurilmalarda ishlaydi?</b>\n💻 Kompyuter (Windows, Mac, Linux) — brauzer orqali, hech narsa o'rnatish shart emas.\n"
      "📱 Telefon va planshet (Android, iOS) — «Bito 2.0» ilovasi: telefon kassa ham bo'ladi, hisobotlar ham ko'rinadi.\n"
      "🔌 Shtrix-kod skaneri (USB yoki Bluetooth), chek va etiketka printeri, tarozi ulanadi.\n"
      "Yangi qimmat jihoz olish shart emas — mavjud kompyuter yoki planshetingiz ham ishlaydi. Jihoz modellarini mutaxassis tasdiqlaydi.",
      "<b>На каких устройствах работает?</b>\n💻 Компьютер (Windows, Mac, Linux) — через браузер, ничего устанавливать не нужно.\n"
      "📱 Телефон и планшет (Android, iOS) — приложение «Bito 2.0»: телефон становится и кассой, и отчётами.\n"
      "🔌 Подключаются сканер штрихкодов (USB или Bluetooth), чековый и этикеточный принтер, весы.\n"
      "Покупать новое дорогое оборудование не обязательно — подойдёт ваш компьютер или планшет. Модели оборудования подтвердит специалист.",
      "<b>Дар кадом дастгоҳҳо кор мекунад?</b>\n💻 Компютер (Windows, Mac, Linux) — тавассути браузер, ҳеҷ чиз насб кардан лозим нест.\n"
      "📱 Телефон ва планшет (Android, iOS) — барномаи «Bito 2.0»: телефон ҳам хазина мешавад, ҳам ҳисоботҳо намоён мешаванд.\n"
      "🔌 Сканери штрих-код (USB ё Bluetooth), принтери чек ва этикетка, тарозу пайваст мешаванд.\n"
      "Харидани таҷҳизоти нави гарон шарт нест — компютер ё планшети мавҷудаи шумо ҳам кор мекунад. Моделҳои таҷҳизотро мутахассис тасдиқ мекунад.",
      "<b>Which devices does it run on?</b>\n💻 Computer (Windows, Mac, Linux) — in the browser, nothing to install.\n"
      "📱 Phone and tablet (Android, iOS) — the “Bito 2.0” app: the phone becomes a till and shows reports.\n"
      "🔌 Barcode scanners (USB or Bluetooth), receipt and label printers and scales connect.\n"
      "No need to buy expensive new equipment — your current computer or tablet works. A specialist will confirm device models.",
      more=("offline", "hardware", "bione")),

    E("offline", "about",
      "internet yo'q, internet o'chsa, internet bo'lmasa, oflayn, offline, internetsiz, tarmoq yo'q, internet uzilsa, "
      "без интернета, нет интернета, офлайн, оффлайн, если пропадёт интернет, работает ли без интернета, "
      "бе интернет, интернет набошад, офлайн кор мекунад, агар интернет қатъ шавад, "
      "no internet, internet down, works offline, without internet, offline mode",
      ("Internet o'chsa-chi?", "А если нет интернета?", "Агар интернет набошад?", "No internet?"),
      "<b>Internet o'chsa-chi?</b>\nRasmiy saytga ko'ra BITO onlayn va oflayn rejimda bir vaqtda ishlay oladi. Qaysi amallar oflayn bajarilishini va ma'lumot qanday sinxronlanishini mutaxassis sizning holatingiz uchun aniq tushuntiradi.",
      "<b>А если пропадёт интернет?</b>\nПо данным официального сайта, BITO может работать в онлайн и офлайн режимах одновременно. Какие операции доступны офлайн и как синхронизируются данные — специалист объяснит точно для вашего случая.",
      "<b>Агар интернет набошад?</b>\nБа гуфтаи сайти расмӣ, BITO метавонад ҳамзамон дар ҳолати онлайн ва офлайн кор кунад. Кадом амалҳо бе интернет иҷро мешаванд ва маълумот чӣ тавр ҳамоҳанг мегардад — мутахассис барои ҳолати шумо дақиқ мефаҳмонад.",
      "<b>What if the internet is down?</b>\nAccording to the official site, BITO can work online and offline at the same time. Which operations are available offline and how data syncs — a specialist will explain precisely for your case.",
      more=("platforms", "hardware", "trial_demo"), dyn="offline", src="site"),

    E("languages", "about",
      "qaysi tillar, tillar, o'zbekcha, ruscha, tojikcha, inglischa, interfeys tili, tojik tilida, tojik tili bormi, "
      "на каком языке, язык интерфейса, таджикский язык, на таджикском, русский язык, "
      "бо кадом забон, забонҳо, ба забони тоҷикӣ, забони интерфейс, "
      "which languages, language, tajik language, interface language, in tajik, in russian",
      ("Qaysi tillarda?", "На каких языках?", "Бо кадом забонҳо?", "Which languages?"),
      "<b>Tillar</b>\nRasmiy saytga ko'ra BITO o'zbek, rus va ingliz tillarida mavjud. Tojik tilidagi interfeys bo'yicha mutaxassisimiz aniq javob beradi.\n💬 Men (CORA) tojik, rus, o'zbek va ingliz tillarida gaplashaman.",
      "<b>Языки</b>\nПо данным официального сайта, BITO доступен на узбекском, русском и английском. По таджикскому интерфейсу точный ответ даст специалист.\n💬 Я (CORA) общаюсь на таджикском, русском, узбекском и английском.",
      "<b>Забонҳо</b>\nБа гуфтаи сайти расмӣ, BITO бо забонҳои ӯзбекӣ, русӣ ва англисӣ дастрас аст. Дар бораи интерфейс ба забони тоҷикӣ мутахассисамон ҷавоби дақиқ медиҳад.\n💬 Ман (CORA) бо забонҳои тоҷикӣ, русӣ, ӯзбекӣ ва англисӣ гап мезанам.",
      "<b>Languages</b>\nAccording to the official site BITO is available in Uzbek, Russian and English. For a Tajik interface a specialist will give you an exact answer.\n💬 I (CORA) speak Tajik, Russian, Uzbek and English.",
      more=("platforms", "training"), src="site"),

    E("where", "about",
      "qaysi mamlakatlarda, tojikistonda bormi, tojikistonda ishlaydimi, o'zbekiston, qozog'iston, mamlakat, "
      "в каких странах, работает в таджикистане, таджикистан, узбекистан, казахстан, страны, "
      "дар кадом кишварҳо, дар тоҷикистон, кишвар, "
      "which countries, in tajikistan, available in tajikistan, countries, kazakhstan, uzbekistan",
      ("Qaysi mamlakatlarda?", "В каких странах?", "Дар кадом кишварҳо?", "Which countries?"),
      "<b>Qaysi mamlakatlarda?</b>\nRasmiy saytga ko'ra BITO O'zbekistonda, shuningdek qo'shni Qozog'iston va Tojikistonda ishlaydi. Tojikistonda joriy etishni BITO Tajikistan jamoasi amalga oshiradi.",
      "<b>В каких странах?</b>\nПо данным официального сайта, BITO работает в Узбекистане, а также в соседних Казахстане и Таджикистане. В Таджикистане внедрение выполняет команда BITO Tajikistan.",
      "<b>Дар кадом кишварҳо?</b>\nБа гуфтаи сайти расмӣ, BITO дар Ӯзбекистон ва ҳамчунин дар Қазоқистон ва Тоҷикистони ҳамсоя кор мекунад. Дар Тоҷикистон ҷорӣ намуданро дастаи BITO Tajikistan иҷро мекунад.",
      "<b>Which countries?</b>\nAccording to the official site, BITO works in Uzbekistan and in neighbouring Kazakhstan and Tajikistan. In Tajikistan the BITO Tajikistan team handles implementation.",
      more=("cases", "contacts"), src="site"),

    E("scale", "about",
      "nechta kompaniya, qancha biznes foydalanadi, mijozlar soni, qancha mijoz, kimlar foydalanadi, ishonchlimi, tajriba, bozorda qancha, "
      "сколько компаний, сколько клиентов, кто пользуется, надёжно ли, опыт, сколько бизнесов, "
      "чанд ширкат, чанд муштарӣ, кӣ истифода мебарад, боэътимод, таҷриба, "
      "how many companies, how many customers, who uses it, is it reliable, track record, how many businesses",
      ("Qancha biznes foydalanadi?", "Сколько бизнесов?", "Чанд тиҷорат?", "How many businesses?"),
      "<b>Kimlar foydalanadi?</b>\nRasmiy saytda 2500 dan ortiq biznes BITO'dan foydalangani aytilgan (kompaniyaning o'z ma'lumoti). Tojikistondagi mijozlar va keyslar bo'yicha mutaxassisimiz aniq ma'lumot beradi.",
      "<b>Кто пользуется?</b>\nНа официальном сайте указано, что BITO пользовались более 2500 бизнесов (данные самой компании). По клиентам и кейсам в Таджикистане точную информацию даст специалист.",
      "<b>Кӣ истифода мебарад?</b>\nДар сайти расмӣ навишта шудааст, ки зиёда аз 2500 тиҷорат аз BITO истифода кардааст (маълумоти худи ширкат). Дар бораи муштариён ва кейсҳо дар Тоҷикистон мутахассис маълумоти дақиқ медиҳад.",
      "<b>Who uses it?</b>\nThe official site says more than 2500 businesses have used BITO (the company's own figure). For customers and cases in Tajikistan a specialist will give exact information.",
      more=("cases", "where"), src="site"),

    E("integrations", "about",
      "integratsiya, integratsiyalar, api, ochiq api, webhook, vidjet, amocrm, amo crm, oauth, endpoint, boshqa dastur bilan, 1c bilan ulash, sayt bilan ulash, marketpleys, to'lov tizimi, ulash, ulanadimi, "
      "amocrm bilan ishlaydimi, amocrm bilan ulanadimi, amocrm integratsiya, работает с amocrm, интеграция с amocrm, "
      "интеграция, апи, открытый api, вебхук, виджет, амосрм, с 1с, связать с сайтом, маркетплейс, платёжная система, подключить, "
      "интегратсия, api-и кушода, ба барномаҳои дигар пайваст, пайваст бо сайт, низоми пардохт, "
      "integration, integrations, open api, connect, with 1c, connect my website, marketplace, payment system, webhooks",
      ("Integratsiyalar va API", "Интеграции и API", "Интегратсияҳо ва API", "Integrations and API"),
      "<b>Integratsiyalar va API</b>\nBITO yopiq dastur emas:\n• Ochiq API — 464 endpoint: tovarlar, mijozlar, savdo, ombor, moliya, ishlab chiqarish, hisobotlar. Hujjatlar: docs.bito.uz.\n"
      "• Avtorizatsiya OAuth 2.0 — har bir ulanish o'z tokeniga ega.\n"
      "• Webhook — ma'lumot o'zgarganda xabar keladi; vidjetlar — tashqi dastur BITO paneli ichida ko'rinadi; tekshiruvdan o'tgan integratsiyalar marketpleysda chiqadi.\n"
      "• Tayyor: amoCRM, Telegram-botlar (mijoz va ta'minotchi uchun), xaridorlar ilovasi BiOne.\n"
      "Sizda sayt, CRM yoki boshqa dastur bo'lsa — BITO ular bilan ma'lumot almashadi.\n👉 To'lov tizimi, soliq yoki boshqa ulanishni mutaxassis tasdiqlaydi.",
      "<b>Интеграции и API</b>\nBITO — не закрытая программа:\n• Открытый API — 464 эндпоинта: товары, клиенты, продажи, склад, финансы, производство, отчёты. Документация: docs.bito.uz.\n"
      "• Авторизация OAuth 2.0 — у каждого подключения свой токен.\n"
      "• Webhook — уведомление при изменении данных; виджеты — внешняя программа показывается внутри панели BITO; проверенные интеграции выходят в маркетплейсе.\n"
      "• Готовые: amoCRM, Telegram-боты (для клиентов и поставщиков), приложение для покупателей BiOne.\n"
      "Если у вас есть сайт, CRM или другая программа — BITO обменивается с ними данными.\n👉 Платёжную систему, налоговую или другую связку подтвердит специалист.",
      "<b>Интегратсияҳо ва API</b>\nBITO барномаи пӯшида нест:\n• API-и кушода — 464 endpoint: молҳо, муштариён, фурӯш, анбор, молия, истеҳсолот, ҳисоботҳо. Ҳуҷҷатҳо: docs.bito.uz.\n"
      "• Авторизатсия OAuth 2.0 — ҳар пайвастшавӣ токени худро дорад.\n"
      "• Webhook — ҳангоми тағйири маълумот огоҳинома меояд; виҷетҳо — барномаи берунӣ дар дохили панели BITO намоён мешавад; интегратсияҳои санҷидашуда дар маркетплейс мебароянд.\n"
      "• Тайёр: amoCRM, ботҳои Telegram (барои муштариён ва таъминкунандагон), барномаи харидорон BiOne.\n"
      "Агар сайт, CRM ё барномаи дигар дошта бошед — BITO бо онҳо маълумот мубодила мекунад.\n👉 Низоми пардохт, андоз ё пайвасти дигарро мутахассис тасдиқ мекунад.",
      "<b>Integrations and API</b>\nBITO is not a closed program:\n• Open API — 464 endpoints: products, customers, sales, warehouse, finance, production, reports. Docs: docs.bito.uz.\n"
      "• OAuth 2.0 authorisation — each connection has its own token.\n"
      "• Webhooks notify you when data changes; widgets show an external app inside the BITO panel; reviewed integrations appear in the marketplace.\n"
      "• Ready-made: amoCRM, Telegram bots (for customers and suppliers), the BiOne shopper app.\n"
      "If you have a website, CRM or other software, BITO exchanges data with it.\n👉 A specialist will confirm payment-system, tax or other connections.",
      more=("export", "tg_bots", "bione")),

    E("export", "about",
      "eksport, excelga chiqarish, xlsx, xls, hisobotni yuklab olish, ma'lumotni yuklash, hujjatni chiqarish, "
      "экспорт, выгрузка, выгрузить в excel, скачать отчёт, экспорт данных, "
      "содирот, ба excel баровардан, боргирии ҳисобот, "
      "export, export to excel, download report, export data, download data",
      ("Eksport", "Экспорт данных", "Экспорти маълумот", "Data export"),
      "<b>Ma'lumotni eksport qilish</b>\nBITO'da ma'lumot eksporti bor: hisobot va hujjatlarni XLS shablon orqali chiqarish va boshqa tizimlarga uzatish mumkin. Qaysi hisobot qaysi formatda chiqishini demo'da ko'rsatamiz.",
      "<b>Экспорт данных</b>\nВ BITO есть экспорт данных: отчёты и документы можно выгружать по XLS-шаблону и передавать в другие системы. Какой отчёт в каком формате выгружается — покажем на демо.",
      "<b>Экспорти маълумот</b>\nДар BITO экспорти маълумот ҳаст: ҳисобот ва ҳуҷҷатҳоро аз рӯи шаблони XLS баровардан ва ба системаҳои дигар додан мумкин аст. Кадом ҳисобот бо кадом формат мебарояд — дар намоиш нишон медиҳем.",
      "<b>Data export</b>\nBITO has data export: reports and documents can be exported through an XLS template and passed to other systems. We will show which report comes out in which format at the demo.",
      more=("reports", "integrations"), src="site"),

    E("migration", "about",
      "ma'lumot ko'chirish, eski ma'lumot, exceldan yuklash, tovarlarni yuklash, boshqa dasturdan o'tish, 1cdan o'tish, bazani ko'chirish, "
      "перенос данных, перенести данные, загрузить товары, миграция, перейти с другой программы, "
      "интиқоли маълумот, маълумотро интиқол додан, аз барномаи дигар гузаштан, "
      "data migration, import data, migrate from, move my data, import products, switch from another system",
      ("Ma'lumotni ko'chirish", "Перенос данных", "Интиқоли маълумот", "Data migration"),
      "<b>Eski ma'lumotni ko'chirish</b>\nTovarlar, mijozlar va qoldiqlarni Excel yoki eski tizimdan ko'chirish joriy etishning bir qismi: «Biznes» paketi yo'nalishida «ma'lumot ko'chirish» ko'zda tutilgan. "
      "Qaysi formatdan va qancha vaqtda ko'chirilishini mutaxassis ma'lumotlaringizni ko'rib aniqlaydi.",
      "<b>Перенос старых данных</b>\nПеренос товаров, клиентов и остатков из Excel или старой системы — часть внедрения: в направлении пакета «Бизнес» предусмотрен «перенос данных». "
      "Из какого формата и за какое время — специалист определит, посмотрев ваши данные.",
      "<b>Интиқоли маълумоти кӯҳна</b>\nИнтиқоли мол, муштариён ва бақия аз Excel ё системаи кӯҳна — як қисми ҷорӣ намудан аст: дар самти пакети «Бизнес» «интиқоли маълумот» пешбинӣ шудааст. "
      "Аз кадом формат ва дар чанд вақт — мутахассис пас аз дидани маълумоти шумо муайян мекунад.",
      "<b>Migrating old data</b>\nMoving products, customers and stock from Excel or an old system is part of implementation: the “Business” package direction includes “data migration”. "
      "From which format and how fast — a specialist will determine after looking at your data.",
      more=("timeline", "price"), src=""),

    E("support", "about",
      "qo'llab-quvvatlash, yordam xizmati, texnik yordam, support, muammo bo'lsa kim yordam beradi, sotuvdan keyin, "
      "поддержка, техподдержка, служба поддержки, кто поможет, если проблема, после внедрения, "
      "дастгирӣ, кӯмаки техникӣ, агар мушкилӣ шавад, пас аз ҷорӣ, "
      "after sales, technical support, who helps if, customer support, help desk",
      ("Qo'llab-quvvatlash", "Поддержка", "Дастгирӣ", "Support"),
      "<b>Qo'llab-quvvatlash</b>\nRasmiy saytda tarifga qarab «asosiy + onlayn» yordam, Telegram-guruh yoki shaxsiy menejer ko'rsatilgan. Tojikistonda sizning paketingizga qanday hamrohlik kiritilganini (masalan, Enterprise'da 3 oylik hamrohlik) mutaxassis aniq aytadi.",
      "<b>Поддержка</b>\nНа официальном сайте в зависимости от тарифа указаны базовая + онлайн-поддержка, Telegram-группа или персональный менеджер. Какое сопровождение входит в ваш пакет в Таджикистане (например, 3 месяца в Enterprise) — точно скажет специалист.",
      "<b>Дастгирӣ</b>\nДар сайти расмӣ вобаста ба тариф дастгирии асосӣ + онлайн, гурӯҳи Telegram ё менеҷери шахсӣ нишон дода шудааст. Дар Тоҷикистон кадом ҳамроҳӣ ба пакети шумо дохил аст (масалан, 3 моҳ дар Enterprise) — мутахассис дақиқ мегӯяд.",
      "<b>Support</b>\nThe official site lists, depending on the plan, basic + online support, a Telegram group or a dedicated manager. Which accompaniment is included in your package in Tajikistan (for example 3 months in Enterprise) — a specialist will say exactly.",
      more=("training", "contacts"), src="site"),

    E("training", "about",
      "o'qitish, o'qit, o'qitasizmi, o'rgatish, o'rgat, xodimlarni o'rgatish, video dars, o'rganish qiyinmi, murakkabmi, xodimlar o'rgana oladimi, xodimlar o'rgana olmaydi, xodimlar qarshilik, "
      "обучение, обучить сотрудников, видеоуроки, сложно ли, сложная ли, смогут ли освоить, сотрудники не освоят, "
      "омӯзиш, омӯзонидани кормандон, видеодарс, мушкил аст, кормандон ёд гирифта наметавонанд, "
      "training, train staff, video lessons, hard to learn, difficult, learning curve, staff will not learn",
      ("O'qitish", "Обучение", "Омӯзиш", "Training"),
      "<b>O'qitish</b>\nStart paketiga asosiy o'qitish kiritilgan, Pro'da — to'liq joriy etish. Video darslar, tojik/rus tilida o'qitish va xodimlaringiz uchun alohida dastur bo'yicha mutaxassis aniq javob beradi — bu haqda o'ylab topmayman.",
      "<b>Обучение</b>\nВ пакет Start входит базовое обучение, в Pro — полное внедрение. По видеоурокам, обучению на таджикском/русском и отдельной программе для сотрудников точно ответит специалист — выдумывать не буду.",
      "<b>Омӯзиш</b>\nДар пакети Start омӯзиши асосӣ дохил аст, дар Pro — ҷорӣ намудани пурра. Дар бораи видеодарсҳо, омӯзиш бо забони тоҷикӣ/русӣ ва барномаи алоҳида барои кормандон мутахассис дақиқ ҷавоб медиҳад — аз худам наменависам.",
      "<b>Training</b>\nThe Start package includes basic training, Pro includes full implementation. For video lessons, training in Tajik/Russian and a separate programme for your staff a specialist will answer exactly — I will not guess.",
      more=("support", "trial_demo")),

    E("security", "about",
      "xavfsizlik, ma'lumotlar xavfsizmi, ma'lumotlar qayerda saqlanadi, server, bulut, zaxira nusxa, backup, shifrlash, himoya, "
      "безопасность, безопасно ли, где хранятся данные, сервер, облако, резервная копия, бэкап, шифрование, защита данных, "
      "амният, маълумот дар куҷо нигоҳ дошта мешавад, сервер, нусхаи эҳтиётӣ, ҳимоя, "
      "security, is my data safe, where is data stored, cloud, backup, encryption, data protection",
      ("Xavfsizlik", "Безопасность", "Амният", "Security"),
      "<b>Ma'lumotlar xavfsizligi</b>\nBITO serverlari qayerda joylashgani, zaxira nusxa va shifrlash bo'yicha tasdiqlangan ma'lumotim yo'q — o'ylab topmayman. Mutaxassisimiz bu savolga aniq javob beradi (demo'da so'rang).\n"
      "🔐 Shu botdagi suhbatingiz esa shifrlangan holda saqlanadi, istalgan payt /delete bilan o'chirasiz.",
      "<b>Безопасность данных</b>\nПодтверждённых данных о расположении серверов BITO, резервных копиях и шифровании у меня нет — выдумывать не буду. Точно ответит специалист (спросите на демо).\n"
      "🔐 А ваша переписка в этом боте хранится в зашифрованном виде, и её можно удалить командой /delete.",
      "<b>Амнияти маълумот</b>\nМаълумоти тасдиқшуда дар бораи ҷойгиршавии серверҳои BITO, нусхаи эҳтиётӣ ва рамзгузорӣ надорам — аз худам наменависам. Мутахассис дақиқ ҷавоб медиҳад (дар намоиш пурсед).\n"
      "🔐 Аммо мукотибаи шумо дар ин бот рамзгузоришуда нигоҳ дошта мешавад ва онро бо /delete нест кардан мумкин аст.",
      "<b>Data security</b>\nI have no confirmed information on where BITO servers are, on backups or encryption — I will not guess. A specialist will answer exactly (ask at the demo).\n"
      "🔐 Your chat in this bot, however, is stored encrypted and you can erase it any time with /delete.",
      more=("bot_privacy", "trial_demo")),

    E("bot_privacy", "about",
      "mening ma'lumotlarim, raqamim, mening raqamim, telefon raqamim qayerga ketadi, kim ko'radi, shaxsiy ma'lumot, ma'lumotlarimni o'chirish, maxfiylik, bot ma'lumotni saqlaydimi, "
      "мои данные, мой номер телефона, кто видит, личные данные, удалить мои данные, конфиденциальность, бот хранит, "
      "маълумоти ман, рақами телефони ман, махфият, нест кардани маълумот, "
      "my data, my phone number, who sees, privacy, delete my data, does the bot store",
      ("Mening ma'lumotlarim", "Мои данные", "Маълумоти ман", "My data"),
      "<b>Sizning ma'lumotlaringiz</b>\n🔐 Suhbat, ism va telefon raqamingiz shifrlangan holda saqlanadi; faqat BITO jamoasining mas'ul xodimlari ko'radi. Telefon raqami mutaxassis siz bilan bog'lanishi uchun kerak.\n"
      "🗑 Istalgan payt /delete yozing — ma'lumotlaringiz o'chiriladi.\n⏳ Saqlash muddati cheklangan: keyin ma'lumotlar avtomatik o'chiriladi.",
      "<b>Ваши данные</b>\n🔐 Переписка, имя и номер телефона хранятся в зашифрованном виде; видят их только ответственные сотрудники команды BITO. Номер нужен, чтобы специалист мог с вами связаться.\n"
      "🗑 В любой момент напишите /delete — данные будут удалены.\n⏳ Срок хранения ограничен: затем данные удаляются автоматически.",
      "<b>Маълумоти шумо</b>\n🔐 Мукотиба, ном ва рақами телефон рамзгузоришуда нигоҳ дошта мешавад; танҳо кормандони масъули дастаи BITO мебинанд. Рақам барои он лозим аст, ки мутахассис бо шумо тамос гирад.\n"
      "🗑 Ҳар вақт /delete нависед — маълумот нест карда мешавад.\n⏳ Мӯҳлати нигоҳдорӣ маҳдуд аст: баъд маълумот худкор нест мешавад.",
      "<b>Your data</b>\n🔐 Your chat, name and phone number are stored encrypted; only responsible BITO team members see them. The number is needed so a specialist can reach you.\n"
      "🗑 Type /delete any time and your data is erased.\n⏳ Retention is limited: data is deleted automatically afterwards.",
      more=("security",)),

    E("trial_demo", "about",
      "demo, demo uchrashuv, sinab ko'rish, bepul sinov, sinov muddati, test rejim, namoyish, bepulmi, ko'rsating, ko'rish mumkinmi, "
      "бесплатно, демо, демонстрация, попробовать, тестовый период, пробный период, бесплатный тест, показать, "
      "намоиш, санҷиш, ройгон, давраи санҷишӣ, нишон диҳед, "
      "demo, free trial, try it, test period, free demo, demonstration, can i see",
      ("Demo va sinov", "Демо и тест", "Намоиш ва санҷиш", "Demo and trial"),
      "<b>Demo va sinab ko'rish</b>\n📅 Mutaxassis bilan demo uchrashuv: sizning biznesingiz misolida BITO'ni ko'rsatadi va savollarga javob beradi. Demo vaqtini auditdan keyin tanlaysiz (bugun, ertaga, shu hafta yoki menejer o'zi qo'ng'iroq qiladi).\n"
      "🎁 Avval bepul mini-audit: 3 daqiqada pul qayerda yo'qolayotganini ko'rasiz (/start).\nBepul sinov muddati shartlarini mutaxassis aniqlaydi.",
      "<b>Демо и пробный период</b>\n📅 Демо-встреча со специалистом: покажет BITO на примере вашего бизнеса и ответит на вопросы. Время демо выберете после аудита (сегодня, завтра, на этой неделе или менеджер позвонит сам).\n"
      "🎁 Сначала бесплатный мини-аудит: за 3 минуты увидите, где теряются деньги (/start).\nУсловия бесплатного тестового периода уточнит специалист.",
      "<b>Намоиш ва санҷиш</b>\n📅 Вохӯрии намоишӣ бо мутахассис: BITO-ро дар мисоли тиҷорати шумо нишон медиҳад ва ба саволҳо ҷавоб мегӯяд. Вақти намоишро баъди аудит интихоб мекунед (имрӯз, фардо, ҳамин ҳафта ё мутахассис худаш занг мезанад).\n"
      "🎁 Аввал аудити хурди ройгон: дар 3 дақиқа мебинед, ки пул дар куҷо гум мешавад (/start).\nШартҳои давраи санҷишии ройгонро мутахассис аниқ мекунад.",
      "<b>Demo and trial</b>\n📅 A demo meeting with a specialist: they show BITO on your own business and answer questions. You pick the demo time after the audit (today, tomorrow, this week, or the manager calls you).\n"
      "🎁 First the free mini-audit: in 3 minutes you see where money is leaking (/start).\nTerms of a free trial period will be confirmed by a specialist.",
      more=("price", "contacts")),

    E("hardware", "about",
      "shtrix kod, shtrixkod, shtrix kod skaneri, штрих-код, штрихкод, штрих-коды, работает со штрих-кодами, сканер штрих-кода, "
      "printer, skaner, tarozi, kassa apparati, chek printer, shtrix kod, qurilma, jihoz, uskuna, fiskal apparat, planshet kassa, "
      "принтер, сканер, весы, кассовый аппарат, штрихкод, оборудование, фискальный регистратор, "
      "принтери чек, скенер, тарозу, дастгоҳ, таҷҳизот, штрихкод, "
      "printer, scanner, scales, barcode, hardware, equipment, cash register device, receipt printer, fiscal device",
      ("Jihozlar (printer, skaner)", "Оборудование", "Таҷҳизот", "Hardware"),
      "<b>Jihozlar</b>\nBITO'ning kassa (POS) modulida chek chop etish bor. Aniq qaysi printer, shtrix-kod skaneri, tarozi va fiskal apparatlar mos kelishi bo'yicha tasdiqlangan ro'yxatim yo'q — mutaxassis jihozlaringizni tekshirib javob beradi.\n"
      "👉 Hozirgi jihozlaringiz nomini yozing — mutaxassisga yetkazaman.",
      "<b>Оборудование</b>\nВ кассовом модуле (POS) BITO есть печать чеков. Точного подтверждённого списка принтеров, сканеров штрихкода, весов и фискальных аппаратов у меня нет — специалист проверит ваше оборудование и ответит.\n"
      "👉 Напишите, какое оборудование у вас сейчас — передам специалисту.",
      "<b>Таҷҳизот</b>\nДар модули хазинаи (POS) BITO чопи чек ҳаст. Рӯйхати тасдиқшудаи принтерҳо, скенери штрихкод, тарозу ва дастгоҳҳои фискалӣ надорам — мутахассис таҷҳизоти шуморо санҷида ҷавоб медиҳад.\n"
      "👉 Нависед, ҳоло кадом таҷҳизот доред — ба мутахассис мерасонам.",
      "<b>Hardware</b>\nBITO's POS module can print receipts. I have no confirmed list of compatible printers, barcode scanners, scales or fiscal devices — a specialist will check your equipment and answer.\n"
      "👉 Tell me what equipment you use now and I will pass it to a specialist.",
      more=("m_pos", "fiscal")),

    E("tg_bots", "about",
      "telegram bot, mijozlar uchun bot, yetkazib beruvchi bot, supplier bot, buyurtma boti, telegram orqali buyurtma, "
      "телеграм бот, бот для клиентов, бот для поставщиков, заказ через телеграм, "
      "боти телеграм, боти муштариён, боти таъминкунанда, "
      "telegram bot for customers, supplier bot, customer bot, order via telegram",
      ("Telegram-botlar", "Telegram-боты", "Ботҳои Telegram", "Telegram bots"),
      "<b>Telegram-botlar</b>\nRasmiy sayt tariflarida mijozlar uchun Telegram-bot va yetkazib beruvchi bot imkoniyatlari ko'rsatilgan; BITO bot uchun savdo/buyurtma endpointlarini ham beradi (API). Tojikiston paketlarida aynan qaysilari borligini mutaxassis aniqlaydi.",
      "<b>Telegram-боты</b>\nВ тарифах на официальном сайте указаны Telegram-бот для клиентов и бот для поставщиков; BITO также даёт эндпоинты продаж/заказов для ботов (API). Что именно входит в пакеты Таджикистана — уточнит специалист.",
      "<b>Ботҳои Telegram</b>\nДар тарифҳои сайти расмӣ боти Telegram барои муштариён ва боти таъминкунандагон нишон дода шудааст; BITO инчунин барои бот эндпойнтҳои фурӯш/фармоиш медиҳад (API). Дар пакетҳои Тоҷикистон кадомаш дохил аст — мутахассис аниқ мекунад.",
      "<b>Telegram bots</b>\nThe official site's plans list a Telegram bot for customers and a supplier bot; BITO also provides sales/order endpoints for bots (API). What exactly is in the Tajikistan packages — a specialist will confirm.",
      more=("integrations", "price"), src="site"),

    E("ai", "about",
      "ai, sun'iy intellekt, ai imkoniyatlari, aqlli tizim, avtomatik tahlil, "
      "ии, искусственный интеллект, ai функции, умная система, нейросеть, "
      "зеҳни сунъӣ, ai имкониятҳо, "
      "artificial intelligence, ai features, ai assistant, smart analytics",
      ("AI imkoniyatlari", "AI-функции", "Имкониятҳои AI", "AI features"),
      "<b>AI imkoniyatlari</b>\nRasmiy sayt tariflarida «AI imkoniyatlari»ni ko'rsatadi, kompaniya esa «ERP, FinTech va AI» yo'nalishlarida rivojlanayotganini aytadi. Aynan qaysi AI funksiyalari Tojikistondagi paketlarga kirishini mutaxassis aytadi.",
      "<b>AI-функции</b>\nНа официальном сайте в тарифах указаны «AI-функции», а компания развивается в направлениях «ERP, FinTech и AI». Какие именно AI-функции входят в пакеты Таджикистана — скажет специалист.",
      "<b>Имкониятҳои AI</b>\nСайти расмӣ дар тарифҳо «имкониятҳои AI»-ро нишон медиҳад, ширкат бошад дар самтҳои «ERP, FinTech ва AI» рушд мекунад. Кадом функсияҳои AI ба пакетҳои Тоҷикистон дохил мешаванд — мутахассис мегӯяд.",
      "<b>AI features</b>\nThe official site lists “AI features” in its plans and the company develops in “ERP, FinTech and AI”. Which AI functions are in the Tajikistan packages — a specialist will tell you.",
      more=("modules", "price"), src="site"),

    E("cora", "about",
      "sen kimsan, siz kimsiz, cora nima, nima qila olasan, nima qila olasiz, nimaga yordam bera olasan, bot nima qiladi, sen botmisan, "
      "ты кто, кто ты, что ты умеешь, что умеет бот, чем поможешь, ты бот, "
      "ту кӣ ҳастӣ, шумо кӣ ҳастед, чӣ кор карда метавонӣ, ту бот ҳастӣ, "
      "who are you, what can you do, what are you, what is cora, how can you help, are you a bot",
      ("CORA kim?", "Кто такая CORA?", "CORA кист?", "Who is CORA?"),
      "<b>Men CORA</b> — BITO Tajikistan'ning raqamli yordamchisiman 🤖\n"
      "• 3 daqiqalik <b>bepul mini-audit</b>: biznesingizda pul qayerda yo'qolayotganini topaman va BITO'ning qaysi moduli yordam berishini ko'rsataman.\n"
      "• <b>BITO bo'yicha savollarga</b> javob beraman: modullar, muammolar va yechimlar, imkoniyatlar.\n"
      "• Kerak bo'lsa — mutaxassisga ulayman («operator»).\nSavolingizni shu yerga yozing yoki /start bilan auditni boshlang.",
      "<b>Я CORA</b> — цифровой помощник BITO Tajikistan 🤖\n"
      "• <b>Бесплатный мини-аудит</b> за 3 минуты: найду, где в бизнесе теряются деньги, и покажу, какой модуль BITO поможет.\n"
      "• Отвечаю на <b>вопросы о BITO</b>: модули, проблемы и решения, возможности.\n"
      "• При необходимости подключу специалиста («оператор»).\nПишите вопрос сюда или начните аудит командой /start.",
      "<b>Ман CORA</b> — ёрдамчии рақамии BITO Tajikistan 🤖\n"
      "• <b>Аудити хурди ройгон</b> дар 3 дақиқа: мепайдо мекунам, ки дар тиҷорат пул дар куҷо гум мешавад ва нишон медиҳам, кадом модули BITO кумак мекунад.\n"
      "• Ба <b>саволҳо дар бораи BITO</b> ҷавоб медиҳам: модулҳо, мушкилот ва ҳалли онҳо, имкониятҳо.\n"
      "• Агар лозим шавад — мутахассисро пайваст мекунам («оператор»).\nСаволатонро ба ин ҷо нависед ё аудитро бо /start оғоз кунед.",
      "<b>I am CORA</b> — the digital assistant of BITO Tajikistan 🤖\n"
      "• A <b>free 3-minute mini-audit</b>: I find where your business loses money and show which BITO module helps.\n"
      "• I answer <b>questions about BITO</b>: modules, problems and solutions, features.\n"
      "• If needed I connect a specialist (“operator”).\nWrite your question here or start the audit with /start.",
      more=("modules", "trial_demo", "price")),

    # --------------------------------------------------------------------------- admin bazasidan (dyn); baza bo'sh bo'lsa — halol matn
    E("price", "admin",
      "narx, narxi, narxlar, narx qancha, narxi qancha, narxi necha, qancha turadi, qancha turadi bito, qancha bo'ladi, necha pul, tarif, tariflar, paket, paketlar, qancha to'lash kerak, qimmatmi, byudjet, litsenziya narxi, oylik to'lov, narxi qancha, "
      "цена, цены, сколько стоит, какая цена, цена какая, стоимость, тариф, тарифы, пакет, пакеты, сколько будет, бюджет, лицензия, абонентская плата, сколько платить, "
      "нарх, нархҳо, нарх чанд, нархаш чанд, нарх чанд аст, чанд пул, чанд мешавад, тариф, пакет, бюҷа, литсензия, чанд пул лозим, "
      "price, prices, how much, how much does it cost, how much is it, what is the price, cost, pricing, tariff, tariffs, package, packages, budget, license, subscription, fee",
      ("Narx", "Цена", "Нарх", "Price"),
      "<b>Narx</b>\n💰 Narx har bir biznes uchun alohida belgilanadi: qaysi modullar kerakligi, filiallar va xodimlar soniga bog'liq. "
      "Shuning uchun narxni oldindan aytmaymiz — avval biznesingizni bepul audit qilib o'rganamiz, keyin mutaxassis sizga mos aniq narxni aytadi.\n"
      "👉 Auditni boshlash: /start · Mutaxassis bilan: «operator»",
      "<b>Цена</b>\n💰 Цена определяется для каждого бизнеса отдельно: зависит от нужных модулей, количества филиалов и сотрудников. "
      "Поэтому заранее цену не называем — сначала бесплатно проведём аудит и изучим ваш бизнес, затем специалист назовёт точную цену именно для вас.\n"
      "👉 Начать аудит: /start · Связаться со специалистом: «оператор»",
      "<b>Нарх</b>\n💰 Нарх барои ҳар тиҷорат алоҳида муайян карда мешавад: аз модулҳои лозимӣ, шумораи филиалҳо ва кормандон вобаста аст. "
      "Барои ҳамин нархро пешакӣ намегӯем — аввал тиҷорати шуморо ройгон аудит карда меомӯзем, баъд мутахассис нархи дақиқро барои шумо мегӯяд.\n"
      "👉 Оғози аудит: /start · Бо мутахассис: «оператор»",
      "<b>Price</b>\n💰 The price is set individually for each business: it depends on the modules you need and the number of branches and staff. "
      "So we don't quote prices upfront — first we study your business in a free audit, then a specialist gives you the exact price.\n"
      "👉 Start the audit: /start · Talk to a specialist: “operator”",
      more=("trial_demo", "modular", "contacts")),

    E("timeline", "admin",
      "qancha vaqtda o'rnatiladi, joriy etish muddati, qancha vaqt oladi, qachon ishga tushadi, o'rnatish, joriy qilish, muddat, qancha kun, "
      "сроки внедрения, как долго внедряется, за сколько внедрите, сколько времени займёт, установка, запуск, срок, сколько дней, "
      "мӯҳлати ҷорӣ, чанд вақт мегирад, насб, оғози кор, мӯҳлат, чанд рӯз, "
      "implementation time, how long to implement, setup time, how long does it take, launch time, go live, timeline",
      ("Joriy etish muddati", "Сроки внедрения", "Мӯҳлати ҷорӣ", "Implementation time"),
      "<b>Joriy etish muddati</b>\n⏱ Odatda: Bito POS — 1–3 kun; Bito ERP — biznes hajmiga qarab 1–4 hafta; xaridorlar ilovasi BiOne do'kon ulangach darhol ishlaydi.\n"
      "Mutaxassis akkauntni biznesingizga moslab topshiradi: tovarlar, filiallar, kassalar, xodimlar, to'lov turlari. Aniq muddatni auditdan keyin aytadi.",
      "<b>Сроки внедрения</b>\n⏱ Обычно: Bito POS — 1–3 дня; Bito ERP — 1–4 недели в зависимости от размера бизнеса; приложение для покупателей BiOne работает сразу после подключения магазина.\n"
      "Специалист настраивает аккаунт под ваш бизнес: товары, филиалы, кассы, сотрудники, виды оплаты. Точный срок назовёт после аудита.",
      "<b>Мӯҳлати ҷорӣ намудан</b>\n⏱ Одатан: Bito POS — 1–3 рӯз; Bito ERP — вобаста ба ҳаҷми тиҷорат 1–4 ҳафта; барномаи харидорон BiOne баъди пайваст шудани мағоза дарҳол кор мекунад.\n"
      "Мутахассис аккаунтро ба тиҷорати шумо мутобиқ карда месупорад: молҳо, филиалҳо, хазинаҳо, кормандон, намудҳои пардохт. Мӯҳлати дақиқро баъди аудит мегӯяд.",
      "<b>Implementation time</b>\n⏱ Usually: Bito POS — 1–3 days; Bito ERP — 1–4 weeks depending on business size; the BiOne shopper app works as soon as the shop is connected.\n"
      "A specialist sets up the account for your business: products, branches, cash desks, staff, payment types. The exact time is given after the audit.",
      more=("connect", "migration", "price"), dyn="timeline"),

    E("fiscal", "admin",
      "qqs, qqs hisoblaydimi, qqs bormi, qqs hisobi, soliq hisoblaydimi, soliq stavkasi, ндс, ндс считает, ставка ндс, vat, tax rate, "
      "soliq, fiskal, fiskal kassa, soliq hisoboti, qqs, soliq bilan integratsiya, soliq qo'mitasi, soliq to'lash, "
      "налог, налоги, фискальный, фискальная касса, ндс, налоговая отчётность, налоговый комитет, интеграция с налоговой, "
      "андоз, фискалӣ, ҳисоботи андоз, комитети андоз, пайвастшавӣ бо андоз, "
      "tax, taxes, fiscal, vat, tax report, tax authority, tax integration",
      ("Soliq va fiskal", "Налоги и фискал", "Андоз ва фискалӣ", "Tax and fiscal"),
      "<b>Soliq va fiskal hisob</b>\n🧾 BITO'da soliq stavkalari sozlanadi, lekin Tojikistondagi soliq va fiskal talablar (fiskal kassa, soliq hisoboti) bilan integratsiya bo'yicha tasdiqlangan ma'lumotim yo'q — o'ylab topmayman. Mutaxassis aniq javob beradi.",
      "<b>Налоги и фискальный учёт</b>\n🧾 В BITO настраиваются налоговые ставки, но подтверждённых данных об интеграции с налоговыми и фискальными требованиями Таджикистана (фискальная касса, налоговая отчётность) у меня нет — выдумывать не буду. Точно ответит специалист.",
      "<b>Андоз ва ҳисоби фискалӣ</b>\n🧾 Дар BITO меъёрҳои андоз танзим мешаванд, аммо маълумоти тасдиқшуда дар бораи пайвастшавӣ бо талаботи андоз ва фискалии Тоҷикистон (хазинаи фискалӣ, ҳисоботи андоз) надорам — аз худам наменависам. Мутахассис дақиқ ҷавоб медиҳад.",
      "<b>Tax and fiscal accounting</b>\n🧾 BITO lets you configure tax rates, but I have no confirmed information on integration with Tajikistan's tax and fiscal requirements (fiscal cash register, tax reporting) — I will not guess. A specialist will answer exactly.",
      more=("hardware", "contacts"), dyn="fiscal"),

    E("cases", "admin",
      "keys, keyslar, mijozlar tajribasi, misollar, ishlatayotganlar, kimlar ishlatadi tojikistonda, namuna, natija, fikrlar, "
      "кейсы, примеры, результаты клиентов, кто использует в таджикистане, опыт клиентов, отзывы, "
      "кейс, мисолҳо, натиҷа, таҷрибаи муштариён, шарҳҳо, "
      "case study, case studies, examples, customer results, references, reviews, testimonials",
      ("Keyslar", "Кейсы", "Кейсҳо", "Case studies"),
      "<b>Keyslar</b>\n🏆 Tojikistondagi mijozlar keyslari hali tasdiqlanib bazaga kiritilmagan — o'ylab topmayman. Mutaxassis sohangizga yaqin misollarni demo'da ko'rsatadi.",
      "<b>Кейсы</b>\n🏆 Кейсы клиентов в Таджикистане пока не утверждены и не внесены в базу — выдумывать не буду. Специалист покажет близкие к вашей сфере примеры на демо.",
      "<b>Кейсҳо</b>\n🏆 Кейсҳои муштариён дар Тоҷикистон ҳоло тасдиқ ва ба пойгоҳ ворид нашудаанд — аз худам наменависам. Мутахассис мисолҳои ба соҳаи шумо наздикро дар намоиш нишон медиҳад.",
      "<b>Case studies</b>\n🏆 Customer cases in Tajikistan are not yet approved and entered — I will not make any up. A specialist will show examples close to your line of business at the demo.",
      more=("scale", "trial_demo"), dyn="cases"),

    E("promo", "admin",
      "aksiya, aksiya bormi, chegirma bormi, bonus bormi, sovg'a, promokod, maxsus taklif, "
      "акция, акции, есть ли акции, скидки есть, есть ли скидка, бонус, подарок, промокод, спецпредложение, "
      "аксия, аксия ҳаст, тахфиф ҳаст, бонус, тӯҳфа, промокод, пешниҳоди махсус, "
      "promo, promotion, any discount, is there a discount, bonus, offer, special offer, coupon",
      ("Aksiyalar", "Акции", "Аксияҳо", "Promotions"),
      "<b>Aksiyalar</b>\n🎁 Hozir faol aksiya yo'q. Yangi takliflar haqida mutaxassisdan so'rang.",
      "<b>Акции</b>\n🎁 Сейчас активных акций нет. О новых предложениях спросите у специалиста.",
      "<b>Аксияҳо</b>\n🎁 Ҳоло аксияи фаъол нест. Дар бораи пешниҳодҳои нав аз мутахассис пурсед.",
      "<b>Promotions</b>\n🎁 There is no active promotion right now. Ask a specialist about new offers.",
      more=("price", "contacts"), dyn="promo"),

    E("contacts", "admin",
      "aloqa, bog'lanish, ofisingiz, ofisingiz qayerda, manzilingiz, raqamingiz, telefon raqamingiz, raqamingizni bering, telefon raqami, manzil, ish vaqti, qachon ishlaysiz, qayerda joylashgan, ofis, telegram, kontakt, qanday bog'lanaman, "
      "контакты, связаться, ваш номер, ваш телефон, номер телефона, адрес, время работы, когда работаете, где находитесь, офис, телеграм, как связаться, "
      "тамос, рақами телефонатон, телефонатон, рақаматон, рақами телефон, суроға, вақти кор, дафтар, чӣ тавр тамос гирам, "
      "contacts, contact, your phone number, your number, phone number, address, working hours, office, telegram, how to reach you, how to contact",
      ("Aloqa", "Контакты", "Тамос", "Contacts"),
      "<b>Aloqa</b>\n📞 Aloqa ma'lumotlari hali kiritilmagan. «operator» deb yozing — mutaxassis siz bilan bog'lanadi.",
      "<b>Контакты</b>\n📞 Контактные данные пока не внесены. Напишите «оператор» — специалист свяжется с вами.",
      "<b>Тамос</b>\n📞 Маълумоти тамос ҳоло ворид нашудааст. «оператор» нависед — мутахассис бо шумо тамос мегирад.",
      "<b>Contacts</b>\n📞 Contact details are not entered yet. Type “operator” and a specialist will reach out.",
      more=("trial_demo", "price"), dyn="contacts"),

    # --------------------------------------------------------------------------- e'tirozlar (halol, bosimsiz — prompts.py "OBJECTION LIBRARY")
    E("o_expensive", "objection",
      "qimmat, juda qimmat, qimmat ekan, arzonroq, pulim yo'q, byudjetim kam, qimmat emasmi, "
      "дорого, слишком дорого, дешевле, нет денег, бюджет маленький, "
      "қимат, хеле қимат, арзонтар, пул нест, бюҷа кам, "
      "too expensive, expensive, cheaper, no budget, can't afford, costly",
      ("Qimmat ekan", "Дорого", "Қимат аст", "Too expensive"),
      "<b>Narx haqida</b>\nTushunaman. To'g'ri solishtirish — narxni siz hozir yo'qotayotgan pul bilan solishtirish: mini-audit buni sizning raqamlaringiz bilan hisoblab beradi.\n"
      "Byudjet kam bo'lsa — to'liq tizim shart emas: <b>Start</b> (kassa + ombor) dan boshlab, keyin modul qo'shib borish mumkin.\n👉 Auditni boshlaymizmi? /start",
      "<b>О цене</b>\nПонимаю. Правильное сравнение — цена против денег, которые вы теряете сейчас: мини-аудит посчитает это по вашим цифрам.\n"
      "Если бюджет небольшой — полная система не обязательна: начните со <b>Start</b> (касса + склад), а модули добавляйте по мере роста.\n👉 Начнём аудит? /start",
      "<b>Дар бораи нарх</b>\nМефаҳмам. Муқоисаи дуруст — нарх бо пуле, ки ҳоло аз даст медиҳед: аудити хурд инро аз рӯи рақамҳои шумо ҳисоб мекунад.\n"
      "Агар бюҷа кам бошад — системаи пурра шарт нест: аз <b>Start</b> (хазина + анбор) оғоз кунед, баъд модул илова кунед.\n👉 Аудитро оғоз кунем? /start",
      "<b>About the price</b>\nI understand. The fair comparison is the price against the money you lose now: the mini-audit calculates it from your own numbers.\n"
      "If the budget is small you do not need the full system: start with <b>Start</b> (POS + warehouse) and add modules as you grow.\n👉 Shall we start the audit? /start",
      more=("price", "modular", "trial_demo")),

    E("o_1c", "objection",
      "1c bor, 1c da ishlayman, 1c dan farqi, 1c yaxshi, 1c bilan solishtirish, 1c dan qanday farq qiladi, 1c ishlataman, 1c ishlatamiz, "
      "1c da ishlaymiz, 1c da ishlayapmiz, 1c ga o'xshaydimi, 1c ga o'xshash, "
      "у меня 1с, чем лучше 1с, отличие от 1с, мы работаем в 1с, 1с или bito, сравнение с 1с, у нас 1с, "
      "ман 1c дорам, аз 1c фарқ, фарқи бо 1c, 1c истифода мебарам, "
      "i have 1c, difference from 1c, we use 1c, 1c vs bito, compare with 1c",
      ("1C bilan farqi", "Отличие от 1С", "Фарқ аз 1C", "vs 1C"),
      "<b>BITO va 1C</b>\n✅ <b>1C kuchli tomoni:</b> buxgalteriya va soliq hisoboti.\n🚀 <b>BITO ustunligi — boshqaruv hisobida:</b>\n"
      "• Bulutda: server kerak emas; yangilanishlar bepul va avtomatik (1C'da — pullik xizmat yoki dasturchi).\n"
      "• Joriy qilish — kunlardan 4 haftagacha (1C'da — haftalardan oylargacha).\n"
      "• Telefonda to'liq ishlaydi; o'zgartirish sozlamalar va API orqali, dasturchisiz.\n• Kassir bir kunda o'rganadi.\n"
      "💬 «1C'ni buxgalter uchun qoldiring. Rahbar, kassir va omborchi uchun — BITO: telefonda, real vaqtda, dasturchisiz.» Ma'lumotlarni 1C'dan ko'chirib beramiz.",
      "<b>BITO и 1С</b>\n✅ <b>Сильная сторона 1С:</b> бухгалтерия и налоговая отчётность.\n🚀 <b>Преимущества BITO — в управленческом учёте:</b>\n"
      "• В облаке: сервер не нужен; обновления бесплатные и автоматические (в 1С — платные услуги или программист).\n"
      "• Внедрение — от нескольких дней до 4 недель (в 1С — от недель до месяцев).\n"
      "• Полноценно работает на телефоне; изменения через настройки и API, без программиста.\n• Кассир осваивает за один день.\n"
      "💬 «Оставьте 1С бухгалтеру. Руководителю, кассиру и кладовщику — BITO: в телефоне, в реальном времени, без программиста.» Данные из 1С перенесём.",
      "<b>BITO ва 1C</b>\n✅ <b>Тарафи қавии 1C:</b> баҳисобгирӣ ва ҳисоботи андоз.\n🚀 <b>Бартарии BITO — дар ҳисоби идоракунӣ:</b>\n"
      "• Дар абр: сервер лозим нест; навсозиҳо ройгон ва худкор (дар 1C — хизмати пулакӣ ё барномасоз).\n"
      "• Ҷорӣ намудан — аз чанд рӯз то 4 ҳафта (дар 1C — аз ҳафтаҳо то моҳҳо).\n"
      "• Дар телефон пурра кор мекунад; тағйирот тавассути танзимот ва API, бе барномасоз.\n• Хазинадор дар як рӯз меомӯзад.\n"
      "💬 «1C-ро барои муҳосиб гузоред. Барои роҳбар, хазинадор ва анбордор — BITO: дар телефон, дар вақти воқеӣ, бе барномасоз.» Маълумотро аз 1C интиқол медиҳем.",
      "<b>BITO vs 1C</b>\n✅ <b>1C strengths:</b> accounting and tax reporting.\n🚀 <b>BITO advantages — in management accounting:</b>\n"
      "• Cloud: no server; free automatic updates (in 1C — paid services or a programmer).\n"
      "• Implementation from a few days to 4 weeks (1C — weeks to months).\n"
      "• Works fully on a phone; changes via settings and API, no programmer.\n• A cashier learns it in one day.\n"
      "💬 “Keep 1C for your accountant. For the owner, cashiers and storekeeper — BITO: on the phone, in real time, no programmer.” We migrate your data from 1C.",
      more=("migration", "comp_overview", "trial_demo")),

    E("o_think", "objection",
      "o'ylab ko'raman, keyinroq, hozir emas, vaqtim yo'q, hozir kerak emas, keyin gaplashamiz, "
      "подумаю, позже, не сейчас, нет времени, потом, сейчас не нужно, "
      "фикр мекунам, баъдтар, ҳоло не, вақт надорам, ҳоло лозим нест, "
      "i'll think, think about it, later, not now, no time, maybe later",
      ("O'ylab ko'raman", "Подумаю", "Фикр мекунам", "I'll think about it"),
      "<b>Tushunarli</b> 🙂 Shoshilmaymiz.\nNima ko'proq o'ylantiryapti: <b>narx</b>, <b>vaqt</b> yoki <b>natija</b>? Aytsangiz, shu bo'yicha aniq javob beraman.\n"
      "Vaqtingiz kam bo'lsa — 15 daqiqalik demo uchun o'zingizga qulay vaqtni tanlang yoki «operator» deb yozing.",
      "<b>Понимаю</b> 🙂 Не торопим.\nЧто больше смущает: <b>цена</b>, <b>время</b> или <b>результат</b>? Скажите — отвечу по существу.\n"
      "Если мало времени — выберите удобное время для 15-минутного демо или напишите «оператор».",
      "<b>Мефаҳмам</b> 🙂 Шитоб намекунем.\nЧӣ бештар андеша медиҳад: <b>нарх</b>, <b>вақт</b> ё <b>натиҷа</b>? Бигӯед — аниқ ҷавоб медиҳам.\n"
      "Агар вақт кам бошад — барои намоиши 15-дақиқагӣ вақти қулайро интихоб кунед ё «оператор» нависед.",
      "<b>Understood</b> 🙂 No rush.\nWhat worries you more: <b>price</b>, <b>time</b> or <b>result</b>? Tell me and I will answer precisely.\n"
      "If time is short, pick a convenient time for a 15-minute demo or type “operator”.",
      more=("trial_demo", "price")),

    E("o_competitor", "objection",
      "boshqa dastur yaxshiroq, boshqa tizim bilan farqi, boshqa dasturlar, boshqa erp, boshqa dastur ishlataman, "
      "другие программы, другая программа лучше, другая система, другие erp, "
      "барномаҳои дигар, барномаи дигар беҳтар, системаи дигар, "
      "other software, other program is better, another system, vs other erp, alternatives",
      ("Boshqa tizimlar bilan", "Сравнение с другими", "Муқоиса бо дигарон", "Vs other systems"),
      "<b>Boshqa tizimlar bilan solishtirish</b>\nRaqobatchilarni yomonlamayman — avval ularning kuchli tomonini tan olaman, keyin faktlar.\n"
      "BITO'ning asosiy farqi: bitta platformada kassa (POS), to'liq ERP va xaridorlar ilovasi BiOne — biznes o'sganda dasturni almashtirmaysiz, ma'lumotlarni ko'chirib beramiz.\n"
      "Batafsil solishtiruv bor: Billz, MoySklad, 1C, Smartup, Regos, Odoo, mDokon, RAOS, PosPoint, Optimo, BirLiy. Qaysi dastur bilan solishtiraylik?",
      "<b>Сравнение с другими системами</b>\nКонкурентов не критикую — сначала признаю их сильные стороны, потом факты.\n"
      "Главное отличие BITO: в одной платформе касса (POS), полноценная ERP и приложение для покупателей BiOne — при росте бизнеса программу менять не нужно, данные перенесём.\n"
      "Есть подробные сравнения: Billz, МойСклад, 1С, Smartup, Regos, Odoo, mDokon, RAOS, PosPoint, Optimo, BirLiy. С какой программой сравним?",
      "<b>Муқоиса бо системаҳои дигар</b>\nРақибонро бад намегӯям — аввал тарафи қавии онҳоро эътироф мекунам, баъд далелҳо.\n"
      "Фарқи асосии BITO: дар як платформа хазина (POS), ERP-и пурра ва барномаи харидорон BiOne — ҳангоми рушди тиҷорат барномаро иваз намекунед, маълумотро интиқол медиҳем.\n"
      "Муқоисаи муфассал ҳаст: Billz, MoySklad, 1C, Smartup, Regos, Odoo, mDokon, RAOS, PosPoint, Optimo, BirLiy. Бо кадом барнома муқоиса кунем?",
      "<b>Comparing with other systems</b>\nI don't badmouth competitors — first I acknowledge their strengths, then the facts.\n"
      "BITO's main difference: one platform with a POS, a full ERP and the BiOne shopper app — you don't switch software as you grow, and we migrate your data.\n"
      "Detailed comparisons are available: Billz, MoySklad, 1C, Smartup, Regos, Odoo, mDokon, RAOS, PosPoint, Optimo, BirLiy. Which one shall we compare?",
      more=("comp_overview", "o_1c", "comp_cheap_pos")),
]
