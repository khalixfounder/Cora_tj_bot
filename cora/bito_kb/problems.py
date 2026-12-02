"""Biznes muammolari → BITO'dagi yechim (TZ 5-bo'lim PAINS qoidalari + modullar) va "qanday qilinadi" (BITO API imkoniyatlari asosida).

Muammo yozuvlari mijozning o'z so'zlari bilan topiladi ("qoldiq mos kelmaydi", "кассир ворует", "қарз бармегардонанд").
"Qanday qilinadi" yozuvlari jarayonni tushuntiradi; menyu nomlari va tugmalar versiyaga qarab farq qilishi mumkin — joriy etishda mutaxassis ko'rsatadi.
"""
from __future__ import annotations

from .core import E

_UI_NOTE = {
    "uz": "Menyu nomlari versiyaga qarab farq qilishi mumkin — joriy etishda mutaxassis ko'rsatib beradi.",
    "ru": "Названия меню могут отличаться в зависимости от версии — при внедрении специалист покажет.",
    "tj": "Номҳои меню вобаста ба версия метавонанд фарқ кунанд — ҳангоми ҷорӣ намудан мутахассис нишон медиҳад.",
    "en": "Menu names may differ between versions — a specialist will show you during implementation.",
}

ENTRIES = [
    # ------------------------------------------------------------------------------------------- muammolar
    E("p_stock", "problem",
      "qoldiq mos kelmaydi, qoldiq mos kelmayapti, qoldiq noma'lum, qoldiqni bilmayman, tovar yo'qoladi, tovar yo'qolyapti, tovar yo'qolmoqda, tovar kam chiqyapti, tovar yetishmayapti, kamomad, ombor tartibsiz, nechta tovar borligini bilmayman, hisob mos kelmaydi, "
      "остатки не сходятся, не знаю остатки, товар пропадает, недостача, на складе бардак, пересортица, не сходится учёт, "
      "бақия мувофиқ намеояд, бақияро намедонам, мол гум мешавад, камомад, анбор бетартиб, ҳисоб мувофиқ намеояд, "
      "stock does not match, don't know my stock, goods disappear, shortage, warehouse chaos, stock mismatch",
      ("Qoldiq mos kelmaydi", "Остатки не сходятся", "Бақия мувофиқ нест", "Stock does not match"),
      "<b>Qoldiq mos kelmaydi / tovar yo'qoladi</b>\n✅ BITO'da: qoldiq real vaqtda ko'rinadi, kirim-chiqim hujjatlar bilan yoziladi; reviziya haqiqiy va hisobdagi qoldiqni solishtiradi; "
      "yo'qotish faqat sabab va mas'ul xodim ko'rsatilgan hisobdan chiqarish bilan rasmiylashadi.\n📌 Modullar: Ombor + Kassa + Xodimlar (huquqlar).\n💡 Sizning holatingiz uchun aniq hisobni mini-auditda ko'rsataman (/start).",
      "<b>Остатки не сходятся / товар пропадает</b>\n✅ В BITO: остатки видны в реальном времени, приход и расход фиксируются документами; ревизия сверяет фактические и учётные остатки; "
      "потери оформляются только списанием с причиной и ответственным.\n📌 Модули: Склад + Касса + Сотрудники (права).\n💡 Расчёт для вашего случая покажу на мини-аудите (/start).",
      "<b>Бақия мувофиқ намеояд / мол гум мешавад</b>\n✅ Дар BITO: бақия дар вақти воқеӣ намоён аст, воридот ва содирот бо ҳуҷҷат сабт мешавад; баррасӣ бақияи воқеӣ ва ҳисобиро муқоиса мекунад; "
      "талафот танҳо бо хориҷ аз ҳисоб бо сабаб ва шахси масъул расмӣ мешавад.\n📌 Модулҳо: Анбор + Хазина + Кормандон (ҳуқуқҳо).\n💡 Ҳисоби дақиқро барои ҳолати шумо дар аудити хурд нишон медиҳам (/start).",
      "<b>Stock does not match / goods disappear</b>\n✅ In BITO: stock is visible in real time, every receipt and issue is a document; a stock count compares actual and book stock; "
      "losses are recorded only as write-offs with a reason and a responsible person.\n📌 Modules: Warehouse + POS + Staff (permissions).\n💡 I'll show the numbers for your case in the mini-audit (/start).",
      more=("h_revision", "h_writeoff", "m_warehouse")),

    E("p_theft", "problem",
      "o'g'irlik, o'g'irlayapti, o'g'rilik, kassir o'g'irlayapti, kassir pul o'g'irlaydi, tovar o'g'irlanyapti, pul o'g'irlanyapti, xodim o'g'irlayapti, sotuvchi o'g'irlaydi, "
      "воровство, воруют, кража, сотрудники воруют, продавцы воруют, пропадают деньги, "
      "дуздӣ, медузданд, кормандон медузданд, фурӯшанда медуздад, пул гум мешавад, "
      "theft, stealing, employees steal, staff theft, shrinkage, money disappears",
      ("O'g'irlik", "Воровство", "Дуздӣ", "Theft"),
      "<b>O'g'irlik va yo'qotish</b>\nBITO o'g'irlikni sehrli tarzda «to'xtatmaydi», lekin uni ko'rinadigan va isbotlanadigan qiladi:\n"
      "• har bir kirim-chiqim, qaytarish va chegirma hujjat bilan yoziladi;\n• kassa smenalari va kassir reytingi — smena oxiridagi farq darhol ko'rinadi;\n"
      "• hisobdan chiqarish faqat sabab va mas'ul xodim bilan, reviziya haqiqiy qoldiqni solishtiradi;\n• rollar va huquqlar: xodim faqat o'ziga ruxsat berilgan amalni bajaradi.\n📌 Modullar: Ombor + Kassa + Xodimlar.",
      "<b>Воровство и потери</b>\nBITO не «останавливает» воровство волшебным образом, но делает его видимым и доказуемым:\n"
      "• каждый приход, расход, возврат и скидка оформляются документом;\n• кассовые смены и рейтинг кассиров — расхождение в конце смены видно сразу;\n"
      "• списание только с причиной и ответственным, ревизия сверяет фактические остатки;\n• роли и права: сотрудник выполняет только разрешённые действия.\n📌 Модули: Склад + Касса + Сотрудники.",
      "<b>Дуздӣ ва талафот</b>\nBITO дуздиро ба таври ҷодуӣ «қатъ намекунад», вале онро намоён ва исботпазир мегардонад:\n"
      "• ҳар воридот, содирот, баргардонӣ ва тахфиф бо ҳуҷҷат сабт мешавад;\n• мубодилаҳои хазина ва рейтинги хазинадор — фарқ дар охири мубодила фавран намоён аст;\n"
      "• хориҷ аз ҳисоб танҳо бо сабаб ва шахси масъул, баррасӣ бақияи воқеиро муқоиса мекунад;\n• нақшҳо ва ҳуқуқҳо: корманд танҳо амалҳои иҷозатдодашударо иҷро мекунад.\n📌 Модулҳо: Анбор + Хазина + Кормандон.",
      "<b>Theft and losses</b>\nBITO does not magically “stop” theft, but it makes it visible and provable:\n"
      "• every receipt, issue, refund and discount is a document;\n• cash shifts and cashier rating — a gap at shift end is seen at once;\n"
      "• write-offs only with a reason and a responsible person; stock counts compare actual stock;\n• roles and permissions: staff can do only what they are allowed to.\n📌 Modules: Warehouse + POS + Staff.",
      more=("p_cashier", "p_stock", "m_staff")),

    E("p_cashier", "problem",
      "kassa nazorati, kassada pul to'g'ri kelmaydi, kassir pul oladi, smena oxirida kamomad, kassirni nazorat, kassa farqi, kassada farq, "
      "контроль кассы, не сходится касса, кассир берёт деньги, недостача в кассе, контроль кассиров, расхождение в кассе, "
      "назорати хазина, хазина мувофиқ намеояд, хазинадор пул мегирад, камомад дар хазина, назорати хазинадор, "
      "cash control, till does not balance, cashier fraud, cash shortage, control cashiers, cash discrepancy",
      ("Kassa nazorati", "Контроль кассы", "Назорати хазина", "Cash control"),
      "<b>Kassa nazorati</b>\n✅ BITO'da: kassa smenalari (ochish/yopish), to'lov turlari bo'yicha kirim, qaytarishlar nazorati va kassir reytingi; smena oxirida kutilgan va haqiqiy pul solishtiriladi. "
      "Kassirlar faqat ruxsat etilgan amallarni bajaradi (rollar).\n📌 Modullar: Kassa (POS) + Xodimlar.",
      "<b>Контроль кассы</b>\n✅ В BITO: кассовые смены (открытие/закрытие), поступления по видам оплаты, контроль возвратов и рейтинг кассиров; в конце смены сверяются ожидаемые и фактические деньги. "
      "Кассиры выполняют только разрешённые действия (роли).\n📌 Модули: Касса (POS) + Сотрудники.",
      "<b>Назорати хазина</b>\n✅ Дар BITO: мубодилаҳои хазина (кушодан/бастан), воридот аз рӯи намуди пардохт, назорати баргардонӣ ва рейтинги хазинадор; дар охири мубодила пули интизорӣ ва воқеӣ муқоиса мешавад. "
      "Хазинадорон танҳо амалҳои иҷозатдодашударо иҷро мекунанд (нақшҳо).\n📌 Модулҳо: Хазина (POS) + Кормандон.",
      "<b>Cash control</b>\n✅ In BITO: cash shifts (open/close), takings by payment type, refund control and cashier rating; expected and actual cash are compared at shift end. "
      "Cashiers can only do what their role allows.\n📌 Modules: POS + Staff.",
      more=("m_pos", "p_theft", "h_returns")),

    E("p_debts", "problem",
      "qarzdorlarga eslatma, qarz eslatmasi, qarzni eslatish, mijoz qarzi, mijoz balansi va qarzi, напоминание должникам, напоминания должникам, "
      "напоминание о долге, долг клиента, баланс и долг клиента, ёдраскунӣ ба қарздорон, "
      "nasiya qaytmayapti, qarzdorlar, qarzdorlarim, qarzdorlar ko'paydi, mijozlar qarzi, qarz qaytarmayapti, nasiyani nazorat, nasiya daftarda, qarzni eslatish, qarz hisobi, debitor qarz, "
      "долги клиентов, должники, не возвращают долг, дебиторка, контроль долгов, напомнить о долге, не платят рассрочку, "
      "қарздорон, қарзи муштариён, қарзро барнамегардонанд, назорати қарз, ёдрасонии қарз, қарзи дебитор, "
      "debtors, customers don't pay, receivables, unpaid debts, debt reminder, overdue payments",
      ("Mijozlar qarzi (nasiya)", "Долги клиентов", "Қарзи муштариён", "Customer debts"),
      "<b>Mijozlar nasiyani qaytarmayapti</b>\n✅ BITO'da: har bir mijozning qarzi hujjatlarda; debitor qarz hisoboti kim qancha va qachondan beri qarzdorligini ko'rsatadi; bo'lib to'lash rejalari va muddati o'tganlar kuzatiladi; SMS eslatma shablonlari.\n"
      "📌 Modullar: Moliya + Kassa (nasiya) + Marketing (SMS).",
      "<b>Клиенты не возвращают долги</b>\n✅ В BITO: долг каждого клиента — в документах; отчёт по дебиторке показывает, кто, сколько и с какого времени должен; отслеживаются планы рассрочки и просрочки; SMS-шаблоны напоминаний.\n"
      "📌 Модули: Финансы + Касса (рассрочка) + Маркетинг (SMS).",
      "<b>Муштариён қарзро барнамегардонанд</b>\n✅ Дар BITO: қарзи ҳар муштарӣ дар ҳуҷҷатҳо; ҳисоботи қарзи дебитор нишон медиҳад, ки кӣ, чӣ қадар ва аз кай қарздор аст; нақшаҳои насия ва мӯҳлатгузаштаҳо пайгирӣ мешаванд; шаблонҳои SMS-и ёдраскунӣ.\n"
      "📌 Модулҳо: Молия + Хазина (насия) + Маркетинг (SMS).",
      "<b>Customers don't pay their debts</b>\n✅ In BITO: each customer's debt is on record; the receivables report shows who owes how much and since when; instalment plans and overdue payments are tracked; SMS reminder templates.\n"
      "📌 Modules: Finance + POS (instalments) + Marketing (SMS).",
      more=("installments", "m_finance", "m_marketing")),

    E("p_profit", "problem",
      "foydani bilmayman, foyda qancha, real foyda, qancha ishlayapman, zarar qilyapmanmi, foyda hisobi, sof foyda, daromad qancha, "
      "не знаю прибыль, сколько зарабатываю, реальная прибыль, в убытке ли, учёт прибыли, чистая прибыль, "
      "фоидаро намедонам, фоида чанд, фоидаи воқеӣ, чӣ қадар ба даст меорам, зиён мекунам, фоидаи соф, "
      "i don't know my profit, real profit, how much do i earn, am i losing money, net profit",
      ("Foydani bilmayman", "Не знаю прибыль", "Фоидаро намедонам", "Don't know my profit"),
      "<b>Real foydani bilmayman</b>\n✅ BITO'da: Foyda-zarar (P&amp;L), pul oqimi (Cash-flow) va balans hisobotlari; tannarx xarid narxi va qo'shimcha xarajatlardan hisoblanadi; ABC tahlil qaysi tovar foyda keltirayotganini ko'rsatadi.\n"
      "📌 Modullar: Moliya + Tahlil.\n💡 Mini-audit sizning raqamlaringiz bilan yo'qotishni hisoblab beradi (/start).",
      "<b>Не знаю реальную прибыль</b>\n✅ В BITO: отчёты о прибылях и убытках (P&amp;L), денежном потоке (Cash-flow) и баланс; себестоимость считается из закупочной цены и дополнительных расходов; ABC-анализ показывает, какие товары приносят прибыль.\n"
      "📌 Модули: Финансы + Аналитика.\n💡 Мини-аудит посчитает потери по вашим цифрам (/start).",
      "<b>Фоидаи воқеиро намедонам</b>\n✅ Дар BITO: ҳисоботҳои фоида ва зиён (P&amp;L), ҷараёни пул (Cash-flow) ва баланс; арзиши аслӣ аз нархи харид ва хароҷоти иловагӣ ҳисоб мешавад; таҳлили ABC нишон медиҳад, ки кадом мол фоида меорад.\n"
      "📌 Модулҳо: Молия + Таҳлил.\n💡 Аудити хурд талафотро аз рӯи рақамҳои шумо ҳисоб мекунад (/start).",
      "<b>I don't know my real profit</b>\n✅ In BITO: profit and loss (P&amp;L), cash-flow and balance reports; cost price is built from purchase price plus extra costs; ABC analysis shows which products make money.\n"
      "📌 Modules: Finance + Analytics.\n💡 The mini-audit calculates your losses from your own numbers (/start).",
      more=("m_finance", "m_analytics", "p_cashflow")),

    E("p_staff", "problem",
      "xodimlarni nazorat qilish, xodimlar ishlamayapti, kim nima qilganini bilmayman, sotuvchilar nazorati, xodim samaradorligi, xodimlarni baholash, "
      "контроль сотрудников, сотрудники не работают, не знаю кто что делает, контроль продавцов, эффективность сотрудников, оценка персонала, "
      "назорати кормандон, кормандон кор намекунанд, намедонам кӣ чӣ мекунад, назорати фурӯшандагон, самаранокии корманд, "
      "staff control, employee performance, who did what, control sellers, evaluate staff",
      ("Xodimlar nazorati", "Контроль сотрудников", "Назорати кормандон", "Staff control"),
      "<b>Xodimlar nazorati</b>\n✅ BITO'da: rollar va huquqlar (kim nimani ko'radi va qiladi), xodim bo'yicha savdo hisoboti, KPI sozlamalari, CRM'da sotuvchilar reytingi; rasmiy sayt xodimlar samaradorligini o'lchash va baholashni ham ko'rsatadi.\n"
      "📌 Modullar: Xodimlar + Distribyutsiya (+ CRM).",
      "<b>Контроль сотрудников</b>\n✅ В BITO: роли и права (кто что видит и делает), отчёт продаж по сотрудникам, настройки KPI, рейтинг продавцов в CRM; официальный сайт также называет измерение и оценку эффективности персонала.\n"
      "📌 Модули: Сотрудники + Дистрибуция (+ CRM).",
      "<b>Назорати кормандон</b>\n✅ Дар BITO: нақшҳо ва ҳуқуқҳо (кӣ чиро мебинад ва мекунад), ҳисоботи фурӯш аз рӯи корманд, танзимоти KPI, рейтинги фурӯшандагон дар CRM; сайти расмӣ андозагирӣ ва баҳодиҳии самаранокии кормандонро низ нишон медиҳад.\n"
      "📌 Модулҳо: Кормандон + Дистрибутсия (+ CRM).",
      "<b>Staff control</b>\n✅ In BITO: roles and permissions (who sees and does what), sales by employee, KPI settings, seller rating in CRM; the official site also lists measuring and appraising staff performance.\n"
      "📌 Modules: Staff + Distribution (+ CRM).",
      more=("m_staff", "h_kpi", "p_theft"), src="site"),

    E("p_raw", "problem",
      "xomashyo sarfi, tannarx noma'lum, tannarxni bilmayman, nechta xomashyo ketdi, ishlab chiqarish tannarxi, xomashyo yo'qoladi, mahsulot tannarxi, "
      "расход сырья, себестоимость неизвестна, не знаю себестоимость, сколько сырья ушло, себестоимость продукции, сырьё пропадает, "
      "масрафи ашёи хом, арзиши аслӣ номаълум, арзиши аслиро намедонам, чӣ қадар ашё рафт, ашё гум мешавад, "
      "raw material usage, unknown cost price, production cost, material consumption, materials go missing",
      ("Xomashyo va tannarx", "Сырьё и себестоимость", "Ашё ва арзиши аслӣ", "Materials and cost"),
      "<b>Xomashyo sarfi va tannarx noma'lum</b>\n✅ BITO'da: texkarta (retsept) — mahsulotga qancha xomashyo ketishi normasi; ishlab chiqarishda sarf yoziladi va norma bilan solishtiriladi; tannarx shundan hisoblanadi; xomashyo sarfi tavsiyasi rejalashtirishga yordam beradi.\n"
      "📌 Modullar: Ishlab chiqarish + Ombor + Moliya.",
      "<b>Расход сырья и себестоимость неизвестны</b>\n✅ В BITO: техкарта (рецептура) — норма расхода сырья на продукт; в производстве фиксируется расход и сверяется с нормой; из этого считается себестоимость; рекомендация по расходу сырья помогает планировать.\n"
      "📌 Модули: Производство + Склад + Финансы.",
      "<b>Масрафи ашёи хом ва арзиши аслӣ номаълум</b>\n✅ Дар BITO: харитаи техникӣ (рецепт) — меъёри масрафи ашё барои маҳсулот; дар истеҳсолот масраф сабт ва бо меъёр муқоиса мешавад; арзиши аслӣ аз ин ҳисоб мешавад; тавсияи масрафи ашё дар банақшагирӣ кумак мекунад.\n"
      "📌 Модулҳо: Истеҳсолот + Анбор + Молия.",
      "<b>Raw-material usage and cost price unknown</b>\n✅ In BITO: a tech map (recipe) sets the material norm per product; actual usage is recorded in production and compared with the norm; cost price is calculated from it; a usage recommendation helps planning.\n"
      "📌 Modules: Production + Warehouse + Finance.",
      more=("m_production", "h_techmap")),

    E("p_branches", "problem",
      "filiallar nazorati, filiallarni boshqarish, ko'p filial, bir nechta do'kon, filiallar o'rtasida tovar, filial hisobi, yangi filial, "
      "контроль филиалов, несколько филиалов, управление филиалами, несколько магазинов, товар между филиалами, новый филиал, "
      "назорати филиалҳо, якчанд филиал, идораи филиалҳо, якчанд мағоза, филиали нав, "
      "branch control, multiple branches, multi location, several shops, goods between branches, new branch",
      ("Filiallar nazorati", "Контроль филиалов", "Назорати филиалҳо", "Branch control"),
      "<b>Filiallar nazorati</b>\n✅ BITO'da: ko'p ombor va filiallar bitta tizimda; omborlararo (va tashkilotlararo) ko'chirish hujjatlari; yagona dashboard'da hamma filial ko'rsatkichlari. Filiallar soni paketga bog'liq.\n"
      "📌 Modullar: Ombor + Tahlil.",
      "<b>Контроль филиалов</b>\n✅ В BITO: несколько складов и филиалов в одной системе; документы перемещения между складами (и организациями); показатели всех филиалов на едином дашборде. Число филиалов зависит от пакета.\n"
      "📌 Модули: Склад + Аналитика.",
      "<b>Назорати филиалҳо</b>\n✅ Дар BITO: якчанд анбор ва филиал дар як система; ҳуҷҷатҳои интиқол байни анборҳо (ва ташкилотҳо); нишондиҳандаҳои ҳамаи филиалҳо дар дашборди ягона. Шумораи филиалҳо аз пакет вобаста аст.\n"
      "📌 Модулҳо: Анбор + Таҳлил.",
      "<b>Branch control</b>\n✅ In BITO: several warehouses and branches in one system; transfer documents between warehouses (and organizations); all branch metrics on one dashboard. The number of branches depends on the package.\n"
      "📌 Modules: Warehouse + Analytics.",
      more=("h_transfer", "m_analytics", "price")),

    E("p_prices", "problem",
      "kassir narxni o'zgartirsa, narxni o'zgartirib sotsa, narxni o'zgartirib sotdi, sotuvchi narxni o'zgartiradi, narx og'ishi, minimal narxdan past, "
      "кассир изменил цену, изменит цену, продают дешевле, отклонение цены, ниже минимальной цены, "
      "sotuvchi narxni o'zgartiradi, narx o'zboshimcha, chegirmalarni nazorat, narxlar chalkash, har xil narx, narx og'ishi, chegirma nazorati, "
      "продавец меняет цену, самовольные скидки, контроль скидок, разные цены, отклонение цены, путаница с ценами, "
      "фурӯшанда нархро иваз мекунад, тахфифи худсарона, назорати тахфиф, нархҳои гуногун, фарқи нарх, "
      "seller changes price, discount control, price deviation, price manipulation, uncontrolled discounts, different prices",
      ("Narx va chegirma nazorati", "Контроль цен и скидок", "Назорати нарх", "Price control"),
      "<b>Narx va chegirma nazorati</b>\n✅ BITO'da: ko'p narx turi (chakana, ulgurji...), chegirma va keshbek qoidalari markazdan sozlanadi; «narx og'ishi» hisoboti belgilangan narxdan chetga chiqqan savdolarni ko'rsatadi.\n"
      "📌 Modullar: Narx va chegirma + Xodimlar (huquqlar).",
      "<b>Контроль цен и скидок</b>\n✅ В BITO: несколько видов цен (розница, опт...), правила скидок и кешбэка настраиваются централизованно; отчёт «отклонение цены» показывает продажи не по установленной цене.\n"
      "📌 Модули: Цены и скидки + Сотрудники (права).",
      "<b>Назорати нарх ва тахфиф</b>\n✅ Дар BITO: якчанд намуди нарх (чакана, яклухт...), қоидаҳои тахфиф ва кешбэк марказонида танзим мешаванд; ҳисоботи «фарқи нарх» фурӯшҳои аз нархи муқарраршуда дигарро нишон медиҳад.\n"
      "📌 Модулҳо: Нарх ва тахфиф + Кормандон (ҳуқуқҳо).",
      "<b>Price and discount control</b>\n✅ In BITO: multiple price types (retail, wholesale...), discount and cashback rules set centrally; the “price deviation” report shows sales made off the set price.\n"
      "📌 Modules: Pricing and discounts + Staff (permissions).",
      more=("m_pricing", "h_discount")),

    E("p_loyalty", "problem",
      "mijoz qaytmayapti, mijozlar qaytmaydi, qaytib kelmayapti, qaytib kelmaydi, qayta kelmaydi, takroriy savdo, doimiy mijoz, sodiqlik, mijozni qaytarish, mijozlar yo'qolyapti, sms yuborish, "
      "клиенты не возвращаются, повторные продажи, постоянные клиенты, лояльность, вернуть клиента, смс рассылка, уходят клиенты, "
      "муштариён барнамегарданд, фурӯши такрорӣ, муштариёни доимӣ, садоқат, баргардонидани муштарӣ, "
      "customers don't come back, repeat sales, loyal customers, loyalty, win back customers, customer churn",
      ("Mijozlar qaytmayapti", "Клиенты не возвращаются", "Муштариён барнамегарданд", "Customers don't return"),
      "<b>Mijozlar qaytmayapti</b>\n✅ BITO'da: bosqichli keshbek, chegirmalar, SMS shablonlar va eslatmalar; mijoz «sog'lik balli» (xarid chastotasi, oxirgi xarid vaqti, summa) qaysi mijoz «sovib ketayotgani»ni ko'rsatadi.\n"
      "📌 Modullar: Marketing + CRM + Tahlil.",
      "<b>Клиенты не возвращаются</b>\n✅ В BITO: многоуровневый кешбэк, скидки, SMS-шаблоны и напоминания; «здоровье» клиента (частота, давность и сумма покупок) показывает, кто из клиентов «остывает».\n"
      "📌 Модули: Маркетинг + CRM + Аналитика.",
      "<b>Муштариён барнамегарданд</b>\n✅ Дар BITO: кешбэки зинавӣ, тахфифҳо, шаблонҳои SMS ва ёдраскуниҳо; «саломатии» муштарӣ (басомад, вақти охирин ва маблағи харид) нишон медиҳад, ки кадом муштарӣ «хунук мешавад».\n"
      "📌 Модулҳо: Маркетинг + CRM + Таҳлил.",
      "<b>Customers don't come back</b>\n✅ In BITO: tiered cashback, discounts, SMS templates and reminders; the customer “health score” (purchase frequency, recency and value) shows who is drifting away.\n"
      "📌 Modules: Marketing + CRM + Analytics.",
      more=("h_cashback", "m_marketing", "m_analytics")),

    E("p_suppliers", "problem",
      "yetkazib beruvchi qarzi, yetkazib beruvchi bilan hisob, kreditor qarz, xarid hisobi, tannarxga xarajat, yetkazib beruvchiga qarz, "
      "долг поставщику, расчёты с поставщиками, кредиторка, учёт закупок, расходы в себестоимость, "
      "қарз ба таъминкунанда, ҳисоб бо таъминкунанда, қарзи кредитор, ҳисоби харид, "
      "supplier debt, supplier settlements, payables, purchase accounting, landed cost",
      ("Yetkazib beruvchilar bilan hisob", "Расчёты с поставщиками", "Ҳисоб бо таъминкунандагон", "Supplier settlements"),
      "<b>Yetkazib beruvchilar bilan hisob-kitob</b>\n✅ BITO'da: xarid buyurtmalari va xaridlar, qaytarish; yetkazib beruvchi bo'yicha qarz va solishtirma akt (akt-sverka); qo'shimcha xarajatlar tannarxga qo'shiladi.\n"
      "📌 Modullar: Xarid + Moliya.",
      "<b>Расчёты с поставщиками</b>\n✅ В BITO: заказы и закупки, возвраты; долг по каждому поставщику и акт сверки; дополнительные расходы включаются в себестоимость.\n"
      "📌 Модули: Закупки + Финансы.",
      "<b>Ҳисоббаробаркунӣ бо таъминкунандагон</b>\n✅ Дар BITO: фармоишҳо ва харидҳо, баргардонӣ; қарз аз рӯи ҳар таъминкунанда ва акти муқоиса; хароҷоти иловагӣ ба арзиши аслӣ илова мешавад.\n"
      "📌 Модулҳо: Харид + Молия.",
      "<b>Supplier settlements</b>\n✅ In BITO: purchase orders and purchases, returns; debt per supplier and a reconciliation act; extra costs are added to the cost price.\n"
      "📌 Modules: Purchasing + Finance.",
      more=("h_reconciliation", "m_purchasing")),

    E("p_expiry", "problem",
      "yaroqlilik muddati, muddati o'tgan tovar, brak, nuqsonli tovar, srok, buzilgan tovar, "
      "просроченный товар, срок годности, просрочка, брак, бракованный товар, списание просрочки, "
      "мӯҳлати истифода, моли мӯҳлаташ гузашта, мол нуқсондор, брак, "
      "expiry date, expired goods, defective goods, shelf life, write off expired, damaged goods",
      ("Muddati o'tgan / brak", "Просрочка и брак", "Мӯҳлатгузашта ва брак", "Expired and defective"),
      "<b>Muddati o'tgan va nuqsonli tovar</b>\n✅ BITO'da: hujjatlarda partiya va yaroqlilik muddati ko'rsatiladi; nuqsonli tovarni brak omboriga ko'chirish yoki yo'q qilish — ikkalasi ham sabab bilan hisobdan chiqarish orqali rasmiylashadi; markirovka kodlari bilan kuzatish mumkin.\n"
      "📌 Modul: Ombor (+ markirovka). 🏪 Oziq-ovqat savdosi uchun muhim.",
      "<b>Просроченный и бракованный товар</b>\n✅ В BITO: в документах указываются партия и срок годности; брак можно переместить на склад брака или утилизировать — оба варианта оформляются списанием с причиной; возможен учёт по кодам маркировки.\n"
      "📌 Модуль: Склад (+ маркировка). 🏪 Важно для продуктовой торговли.",
      "<b>Моли мӯҳлатгузашта ва нуқсондор</b>\n✅ Дар BITO: дар ҳуҷҷатҳо партия ва мӯҳлати истифода нишон дода мешавад; моли нуқсондорро ба анбори брак интиқол додан ё нобуд кардан мумкин аст — ҳарду бо хориҷ аз ҳисоб бо сабаб расмӣ мешаванд; пайгирӣ бо рамзҳои маркировка имконпазир аст.\n"
      "📌 Модул: Анбор (+ маркировка). 🏪 Барои савдои хӯрокворӣ муҳим аст.",
      "<b>Expired and defective goods</b>\n✅ In BITO: documents carry the batch and expiry date; defective goods can be moved to a defect warehouse or disposed of — both are recorded as write-offs with a reason; tracking by marking codes is possible.\n"
      "📌 Module: Warehouse (+ marking). 🏪 Important for food retail.",
      more=("h_writeoff", "m_marking", "sector_grocery")),

    E("p_manual", "problem",
      "qo'lda kiritish, hisobotlar kechikadi, excelda xato, hisobot tayyorlash ko'p vaqt oladi, hamma narsani qo'lda, avtomatlashtirish, hisob qo'lda, "
      "вручную, ошибки в excel, отчёты опаздывают, много времени на отчёты, автоматизация, ручной учёт, всё вручную, "
      "дастӣ, хатоҳо дар excel, ҳисоботҳо дер мешаванд, вақти зиёд барои ҳисобот, автоматикунонӣ, ҳисоби дастӣ, "
      "manual entry, errors in excel, reports are late, reports take too long, automation, manual accounting",
      ("Qo'lda hisob", "Ручной учёт", "Ҳисоби дастӣ", "Manual accounting"),
      "<b>Hamma narsa qo'lda, hisobotlar kechikadi</b>\n✅ BITO'da: kirim-chiqim hujjatlar bilan avtomatik yoziladi, hisobotlar (kunlik, haftalik, oylik, yillik) bir bosishda tayyor; kerak bo'lsa Excel'ga eksport.\n"
      "📌 Modullar: Savdo + Ombor + Moliya + Tahlil.",
      "<b>Всё вручную, отчёты опаздывают</b>\n✅ В BITO: приход и расход автоматически фиксируются документами, отчёты (день, неделя, месяц, год) готовы в один клик; при необходимости — экспорт в Excel.\n"
      "📌 Модули: Продажи + Склад + Финансы + Аналитика.",
      "<b>Ҳама чиз дастӣ, ҳисоботҳо дер мешаванд</b>\n✅ Дар BITO: воридот ва содирот бо ҳуҷҷат худкор сабт мешавад, ҳисоботҳо (рӯз, ҳафта, моҳ, сол) бо як пахш тайёранд; дар ҳолати зарурӣ — экспорт ба Excel.\n"
      "📌 Модулҳо: Фурӯш + Анбор + Молия + Таҳлил.",
      "<b>Everything is manual, reports are late</b>\n✅ In BITO: receipts and issues are recorded automatically by documents, reports (day, week, month, year) are ready in one click; export to Excel when needed.\n"
      "📌 Modules: Sales + Warehouse + Finance + Analytics.",
      more=("excel_switch", "reports", "migration")),

    E("p_remote", "problem",
      "biznesni telefondan nazorat, uzoqdan nazorat, boshqa shaharda, safardaman, bu yerda emasman, joyida bo'lmasam, telefondan ko'rish, "
      "контроль с телефона, удалённо, управлять бизнесом удалённо, в командировке, меня нет на месте, смотреть с телефона, "
      "назорат аз телефон, аз дур назорат, масофавӣ, дар сафар, ман дар ҷои кор нестам, "
      "control from phone, remote control, manage remotely, away from business, from my phone",
      ("Telefondan nazorat", "Контроль с телефона", "Назорат аз телефон", "Control from phone"),
      "<b>Biznesni masofadan nazorat qilish</b>\n✅ BITO telefon, kompyuter yoki planshetdan ishlaydi: savdo, qoldiq, kassa va moliya ko'rsatkichlarini istalgan joydan ko'rasiz, dashboard real vaqtda yangilanadi.\n"
      "📌 Modullar: Tahlil (dashboard) + Moliya.",
      "<b>Контроль бизнеса удалённо</b>\n✅ BITO работает с телефона, компьютера или планшета: продажи, остатки, касса и финансы видны откуда угодно, дашборд обновляется в реальном времени.\n"
      "📌 Модули: Аналитика (дашборд) + Финансы.",
      "<b>Назорати тиҷорат аз дур</b>\n✅ BITO аз телефон, компютер ё планшет кор мекунад: фурӯш, бақия, хазина ва молияро аз ҳар ҷо мебинед, дашборд дар вақти воқеӣ нав мешавад.\n"
      "📌 Модулҳо: Таҳлил (дашборд) + Молия.",
      "<b>Controlling the business remotely</b>\n✅ BITO runs on a phone, computer or tablet: sales, stock, cash and finance are visible from anywhere and the dashboard updates in real time.\n"
      "📌 Modules: Analytics (dashboard) + Finance.",
      more=("platforms", "m_analytics")),

    E("p_leads", "problem",
      "mijoz bazasi yo'q, mijozlar yo'qolyapti, so'rovlar yo'qoladi, lidlar yo'qoladi, sotuv voronkasi, menejerlar nazorati, mijoz bilan ishlash, arizalar, "
      "нет базы клиентов, теряем клиентов, заявки теряются, лиды теряются, воронка продаж, контроль менеджеров, работа с клиентами, "
      "пойгоҳи муштариён нест, муштариён гум мешаванд, дархостҳо гум мешаванд, воронкаи фурӯш, назорати менеҷерон, "
      "no customer database, losing leads, leads get lost, sales funnel, sales pipeline, control managers",
      ("Lidlar yo'qolmasin", "Не терять заявки", "Дархостҳо гум нашаванд", "Don't lose leads"),
      "<b>Mijozlar va arizalar yo'qolmasin</b>\n✅ BITO CRM'da: mijozlar bazasi va kategoriyalar, savdo buyurtmalari holat-voronkada, vazifalar va eslatmalar, manba va teglar; ochiq lid-formalar; voronka bosqichlariga avtomatik qoidalar (hodisa yoki jadval bo'yicha).\n"
      "📌 Modul: Savdo va CRM.",
      "<b>Чтобы клиенты и заявки не терялись</b>\n✅ В CRM BITO: база клиентов и категории, заказы в воронке статусов, задачи и напоминания, источники и теги; публичные лид-формы; автоматические правила на этапах воронки (по событию или расписанию).\n"
      "📌 Модуль: Продажи и CRM.",
      "<b>То муштариён ва дархостҳо гум нашаванд</b>\n✅ Дар CRM-и BITO: пойгоҳи муштариён ва категорияҳо, фармоишҳо дар воронкаи ҳолатҳо, вазифаҳо ва ёдраскуниҳо, манбаъ ва тегҳо; шаклҳои кушодаи лид; қоидаҳои худкор дар марҳилаҳои воронка (аз рӯи ҳодиса ё ҷадвал).\n"
      "📌 Модул: Фурӯш ва CRM.",
      "<b>So customers and leads don't get lost</b>\n✅ In BITO CRM: customer base and categories, orders in a status funnel, tasks and reminders, sources and tags; public lead forms; automatic rules on funnel stages (by event or on schedule).\n"
      "📌 Module: Sales and CRM.",
      more=("m_crm", "h_leadform")),

    E("p_cashflow", "problem",
      "pul qayerga ketyapti, xarajatlar, xarajatlar ko'paydi, xarajatlar nazorati, chiqim nazorati, kirim chiqim, pul oqimi, xarajat ko'p, pul yetmayapti, "
      "куда уходят деньги, контроль расходов, приход расход, денежный поток, много расходов, не хватает денег, "
      "пул ба куҷо меравад, назорати хароҷот, воридот ва содирот, ҷараёни пул, хароҷот зиёд, пул намерасад, "
      "where does the money go, expense control, income and expenses, cash flow problems, not enough cash",
      ("Pul qayerga ketyapti?", "Куда уходят деньги?", "Пул ба куҷо меравад?", "Where does money go?"),
      "<b>Pul qayerga ketyapti?</b>\n✅ BITO'da: kirim va chiqim kassalar va hisoblar kesimida; pul oqimi (Cash-flow) hisoboti; xarajat va daromad statistikasi; debitor va kreditor qarzlar.\n📌 Modul: Moliya.",
      "<b>Куда уходят деньги?</b>\n✅ В BITO: приход и расход в разрезе касс и счетов; отчёт о денежном потоке (Cash-flow); статистика расходов и доходов; дебиторская и кредиторская задолженность.\n📌 Модуль: Финансы.",
      "<b>Пул ба куҷо меравад?</b>\n✅ Дар BITO: воридот ва содирот аз рӯи хазинаҳо ва ҳисобҳо; ҳисоботи ҷараёни пул (Cash-flow); омори хароҷот ва даромад; қарзи дебитор ва кредитор.\n📌 Модул: Молия.",
      "<b>Where does the money go?</b>\n✅ In BITO: income and expenses by cash desk and account; the cash-flow report; expense and income statistics; receivables and payables.\n📌 Module: Finance.",
      more=("m_finance", "p_profit")),

    E("p_agents", "problem",
      "agentlar nazorati, savdo agentlari nazorati, agent ishini o'lchash, agentlar qancha sotdi, agent kpi, tarqatuvchilar, "
      "контроль агентов, торговые агенты, измерить работу агента, сколько продал агент, kpi агентов, "
      "назорати агентҳо, агентҳои фурӯш, андозаи кори агент, агент чӣ қадар фурӯхт, "
      "sales agents control, agent performance, how much did agents sell, agent kpi, field sales",
      ("Agentlar nazorati", "Контроль агентов", "Назорати агентҳо", "Agent control"),
      "<b>Savdo agentlari nazorati</b>\n✅ BITO'da: agentlar bo'yicha savdo, kategoriya kesimida hisobotlar, KPI sozlamalari; vositachi kanallari bo'yicha tushum va prognoz.\n📌 Modullar: Distribyutsiya + Xodimlar.",
      "<b>Контроль торговых агентов</b>\n✅ В BITO: продажи по агентам, отчёты по категориям, настройки KPI; выручка и прогноз по каналам посредников.\n📌 Модули: Дистрибуция + Сотрудники.",
      "<b>Назорати агентҳои фурӯш</b>\n✅ Дар BITO: фурӯш аз рӯи агентҳо, ҳисоботҳо аз рӯи категория, танзимоти KPI; даромад ва пешгӯӣ аз рӯи роҳҳои миёнравон.\n📌 Модулҳо: Дистрибутсия + Кормандон.",
      "<b>Sales-agent control</b>\n✅ In BITO: sales by agent, reports by category, KPI settings; revenue and forecast by mediator channels.\n📌 Modules: Distribution + Staff.",
      more=("m_distribution", "h_kpi")),

    E("p_planning", "problem",
      "ishlab chiqarish rejasi, ishlab chiqarish tartibsiz, buyurtma bo'yicha ishlab chiqarish, rejalashtirish, sexda tartib yo'q, "
      "план производства, планирование производства, производственные заказы, хаос в производстве, порядок в цехе, "
      "нақшаи истеҳсолот, банақшагирӣ, фармоишҳои истеҳсолӣ, бетартибӣ дар истеҳсолот, "
      "production planning, production schedule, production orders, production chaos, organise production",
      ("Ishlab chiqarishni rejalash", "Планирование производства", "Банақшагирии истеҳсолот", "Production planning"),
      "<b>Ishlab chiqarishni tartibga solish</b>\n✅ BITO'da: ishlab chiqarish buyurtmalari, yillik reja va vazifalar; texkarta va marshrut varaqasi (bosqichlar zanjiri); xomashyo sarfi tavsiyasi. Rasmiy tariflarda Basic va Pro ishlab chiqarish darajalari bor.\n📌 Modul: Ishlab chiqarish.",
      "<b>Порядок в производстве</b>\n✅ В BITO: производственные заказы, годовой план и задачи; техкарта и маршрутная карта (цепочка этапов); рекомендация по расходу сырья. В тарифах официального сайта есть уровни производства Basic и Pro.\n📌 Модуль: Производство.",
      "<b>Ба низом овардани истеҳсолот</b>\n✅ Дар BITO: фармоишҳои истеҳсолӣ, нақшаи солона ва вазифаҳо; харитаи техникӣ ва варақаи масир (занҷири марҳилаҳо); тавсияи масрафи ашёи хом. Дар тарифҳои сайти расмӣ сатҳҳои Basic ва Pro ҳаст.\n📌 Модул: Истеҳсолот.",
      "<b>Organising production</b>\n✅ In BITO: production orders, an annual plan and tasks; tech maps and route sheets (a chain of steps); a raw-material usage recommendation. The official site's plans have Basic and Pro production levels.\n📌 Module: Production.",
      more=("m_production", "h_techmap"), src="site"),

    # ------------------------------------------------------------------------------------------- qanday qilinadi
    E("h_revision", "howto",
      "reviziya qanday o'tkaziladi, reviziya, revizya, inventarizatsiya qilish, inventarizatsiya, qoldiqni sanash, tovar sanash, ombor inventarizatsiyasi, "
      "как провести ревизию, ревизия, инвентаризация, пересчёт товара, подсчёт остатков, "
      "чӣ тавр баррасӣ мекунанд, баррасии бақия, ревизия, инвентаризатсия, шумориши мол, "
      "how to do a stock count, stocktake, inventory count, stock count, count stock",
      ("Reviziya qanday?", "Как провести ревизию?", "Ревизия чӣ тавр?", "How to do a stock count"),
      "<b>Reviziya (inventarizatsiya)</b>\nYangi reviziya yaratiladi: ombor, mas'ul xodim va sanalar tanlanadi; kerak bo'lsa faqat ma'lum kategoriya yoki yetkazib beruvchi tovarlari kiritiladi, ayrim tovarlar qo'shiladi yoki chiqariladi; fayl biriktirish mumkin. "
      "Sanalgan miqdor tizimdagi qoldiq bilan solishtiriladi.\n" + _UI_NOTE["uz"],
      "<b>Ревизия (инвентаризация)</b>\nСоздаётся новая ревизия: выбираются склад, ответственный и даты; при необходимости — только товары определённых категорий или поставщиков, отдельные товары можно добавить или исключить; можно прикрепить файлы. "
      "Посчитанное количество сверяется с остатком в системе.\n" + _UI_NOTE["ru"],
      "<b>Баррасии бақия (ревизия)</b>\nРевизияи нав сохта мешавад: анбор, шахси масъул ва санаҳо интихоб мешаванд; дар ҳолати зарурӣ танҳо моли категория ё таъминкунандаи муайян, молҳои алоҳидаро илова ё хориҷ кардан мумкин аст; файл замима кардан мумкин аст. "
      "Миқдори шумурдашуда бо бақияи система муқоиса мешавад.\n" + _UI_NOTE["tj"],
      "<b>Stock count (revision)</b>\nYou create a new revision: pick the warehouse, the responsible person and the dates; optionally only products of certain categories or suppliers, add or exclude single items, attach files. "
      "Counted quantities are compared with the system stock.\n" + _UI_NOTE["en"],
      more=("h_writeoff", "p_stock")),

    E("h_writeoff", "howto",
      "hisobdan chiqarish, spisaniye, tovarni hisobdan chiqarish, yo'qotish hujjati, brak chiqarish, qanday hisobdan chiqaraman, "
      "списание, списать товар, акт списания, списать брак, как списать, "
      "хориҷ аз ҳисоб, хориҷ кардани мол, санади хориҷкунӣ, чӣ тавр хориҷ мекунанд, "
      "write off, write-off, how to write off, scrap goods, dispose goods",
      ("Hisobdan chiqarish", "Списание", "Хориҷ аз ҳисоб", "Write-off"),
      "<b>Hisobdan chiqarish</b>\nHujjatda sana, mas'ul xodim, <b>sabab</b> va tovarlar (miqdor; kerak bo'lsa yaroqlilik muddati va markirovka kodlari) ko'rsatiladi. Ikki tur: <b>yo'q qilish</b> yoki <b>brak omboriga ko'chirish</b>. "
      "Hujjat saqlanishi bilan qoldiq kamayadi va moliyaviy yozuv yaratiladi.\n" + _UI_NOTE["uz"],
      "<b>Списание</b>\nВ документе указываются дата, ответственный, <b>причина</b> и товары (количество; при необходимости срок годности и коды маркировки). Два вида: <b>утилизация</b> или <b>перемещение на склад брака</b>. "
      "При сохранении документа остаток уменьшается и создаётся финансовая запись.\n" + _UI_NOTE["ru"],
      "<b>Хориҷ аз ҳисоб</b>\nДар ҳуҷҷат сана, шахси масъул, <b>сабаб</b> ва мол (миқдор; дар ҳолати зарурӣ мӯҳлати истифода ва рамзҳои маркировка) нишон дода мешаванд. Ду намуд: <b>нобуд кардан</b> ё <b>интиқол ба анбори брак</b>. "
      "Ҳангоми нигоҳ доштани ҳуҷҷат бақия кам мешавад ва сабти молиявӣ сохта мешавад.\n" + _UI_NOTE["tj"],
      "<b>Write-off</b>\nThe document states the date, the responsible person, the <b>reason</b> and the products (quantity; expiry date and marking codes if needed). Two kinds: <b>disposal</b> or <b>move to a defect warehouse</b>. "
      "When the document is saved, stock goes down and a financial record is created.\n" + _UI_NOTE["en"],
      more=("p_expiry", "h_revision")),

    E("h_transfer", "howto",
      "ko'chirish, omborlararo ko'chirish, omborga ko'chirish, filialga tovar jo'natish, tashkilotlararo ko'chirish, tovarni boshqa omborga, "
      "перемещение, перемещение между складами, передать товар на другой склад, отправить товар в филиал, между организациями, "
      "интиқол, интиқоли мол байни анборҳо, фиристодани мол ба филиал, байни ташкилотҳо, "
      "transfer stock, move goods between warehouses, transfer between branches, organization transfer, send goods to branch",
      ("Omborlararo ko'chirish", "Перемещение товара", "Интиқоли мол", "Stock transfer"),
      "<b>Ko'chirish</b>\nOmbordan omborga va alohida tashkilotlar (filial yoki yuridik shaxs) o'rtasida ko'chirish hujjatlari bor. Tashkilotlararo ko'chirishda jo'natuvchi ombor, xodim, sabab va jo'natish sanasi ko'rsatiladi; "
      "qabul qiluvchi tomon tovarni qabul qilganda omborini tanlaydi. Narxli yoki narxsiz ko'chirish mumkin.\n" + _UI_NOTE["uz"],
      "<b>Перемещение</b>\nЕсть документы перемещения со склада на склад и между отдельными организациями (филиал или юрлицо). При перемещении между организациями указываются склад-отправитель, сотрудник, причина и дата отгрузки; "
      "получатель выбирает склад при приёмке. Перемещать можно с ценами или без.\n" + _UI_NOTE["ru"],
      "<b>Интиқол</b>\nҲуҷҷатҳои интиқол аз анбор ба анбор ва байни ташкилотҳои алоҳида (филиал ё шахси ҳуқуқӣ) ҳаст. Ҳангоми интиқол байни ташкилотҳо анбори фиристанда, корманд, сабаб ва санаи боркашонӣ нишон дода мешавад; "
      "қабулкунанда ҳангоми қабул анборашро интихоб мекунад. Интиқол бо нарх ё бе нарх мумкин аст.\n" + _UI_NOTE["tj"],
      "<b>Transfers</b>\nThere are transfer documents from warehouse to warehouse and between separate organizations (branch or legal entity). For an inter-organization transfer you state the sending warehouse, employee, reason and shipping date; "
      "the receiver picks its warehouse on receipt. Transfers can be with or without prices.\n" + _UI_NOTE["en"],
      more=("p_branches", "m_warehouse")),

    E("h_techmap", "howto",
      "marshrut varaqasi, marshrut varaqasi bormi, marshrut varaqasi nima, маршрутный лист, маршрутная карта, маршрутный лист в производстве, варақаи масир, "
      "texkarta qanday yaratiladi, texkarta, texnologik xarita, retsept yaratish, marshrut varaqasi, ishlab chiqarish bosqichlari, "
      "как создать техкарту, техкарта, технологическая карта, маршрутная карта, этапы производства, создать рецептуру, "
      "чӣ тавр харитаи техникӣ месозанд, харитаи техникӣ, варақаи масир, марҳилаҳои истеҳсолот, "
      "how to create a tech map, tech map, route sheet, production steps, create recipe, bill of materials",
      ("Texkarta qanday?", "Как создать техкарту?", "Харитаи техникӣ чӣ тавр?", "How to build a tech map"),
      "<b>Texkarta (texnologik xarita)</b>\nTexkarta — ishlab chiqarish <b>bosqichlari</b> zanjiri: har bosqich o'z <b>marshrut varaqasi</b> (retsept: xomashyo va sarf) bilan bog'lanadi. Keyingi bosqichlar ketma-ket yoki parallel bo'lishi mumkin. "
      "Texkartalar guruhlanadi, kod va izoh beriladi.\n" + _UI_NOTE["uz"],
      "<b>Техкарта (технологическая карта)</b>\nТехкарта — цепочка <b>этапов</b> производства: каждый этап связан со своей <b>маршрутной картой</b> (рецептура: сырьё и расход). Следующие этапы могут идти последовательно или параллельно. "
      "Техкарты группируются, им задаются код и примечание.\n" + _UI_NOTE["ru"],
      "<b>Харитаи техникӣ</b>\nХаритаи техникӣ — занҷири <b>марҳилаҳои</b> истеҳсолот: ҳар марҳила бо <b>варақаи масири</b> худ (рецепт: ашё ва масраф) пайваст аст. Марҳилаҳои минбаъда метавонанд пай дар пай ё мувозӣ бошанд. "
      "Харитаҳо гурӯҳбандӣ мешаванд, рамз ва эзоҳ дода мешавад.\n" + _UI_NOTE["tj"],
      "<b>Tech map</b>\nA tech map is a chain of production <b>steps</b>: each step is linked to its <b>route sheet</b> (recipe: materials and usage). Next steps can run in sequence or in parallel. "
      "Tech maps are grouped and get a code and a note.\n" + _UI_NOTE["en"],
      more=("m_production", "p_raw")),

    E("h_cashback", "howto",
      "keshbek tizimi, keshbek bormi, кэшбэк, кэшбэк для клиентов, кешбэк для клиентов, система кэшбэка, "
      "keshbek qanday sozlanadi, keshbek, bonus tizimi, sodiqlik dasturi, bonus ball, "
      "как настроить кешбэк, кешбэк, бонусная система, программа лояльности, бонусные баллы, "
      "кешбэк чӣ тавр, кешбэк, системаи бонус, барномаи садоқат, "
      "cashback setup, cashback, loyalty program, bonus system, bonus points",
      ("Keshbek", "Кешбэк", "Кешбэк", "Cashback"),
      "<b>Keshbek</b>\nKeshbek sozlamasi tashkilot bo'yicha yoqiladi yoki o'chiriladi va bosqichli qoidalar bilan beriladi; mijozning keshbek balansi ko'rinadi. Aniq qoidalarni (foiz, bosqich) joriy etishda biznesingizga moslab sozlaymiz.\n" + _UI_NOTE["uz"],
      "<b>Кешбэк</b>\nНастройка кешбэка включается или выключается по организации и задаётся ступенчатыми правилами; виден кешбэк-баланс клиента. Конкретные правила (процент, ступени) настраиваем под ваш бизнес при внедрении.\n" + _UI_NOTE["ru"],
      "<b>Кешбэк</b>\nТанзими кешбэк барои ташкилот фаъол ё ғайрифаъол мешавад ва бо қоидаҳои зинавӣ дода мешавад; тавозуни кешбэки муштарӣ намоён аст. Қоидаҳои мушаххасро (фоиз, зина) ҳангоми ҷорӣ намудан мувофиқи тиҷорати шумо танзим мекунем.\n" + _UI_NOTE["tj"],
      "<b>Cashback</b>\nCashback is switched on or off per organization and defined by tiered rules; the customer's cashback balance is visible. We set the exact rules (percent, tiers) for your business during implementation.\n" + _UI_NOTE["en"],
      more=("p_loyalty", "h_discount")),

    E("h_discount", "howto",
      "chegirma qanday qo'yiladi, chegirma sozlash, chegirma qo'yish, mijozga chegirma, tovarga chegirma, "
      "как настроить скидку, скидка, скидки клиентам, скидка на товар, создать скидку, "
      "тахфиф чӣ тавр, гузоштани тахфиф, тахфиф ба муштарӣ, тахфиф ба мол, "
      "how to set a discount, set up discount, customer discount, product discount, create discount",
      ("Chegirma sozlash", "Настройка скидок", "Танзими тахфиф", "Discount setup"),
      "<b>Chegirmalar</b>\nChegirmalar alohida bo'limda yaratiladi va tahrirlanadi. Ko'p narx turi bilan birga chakana va ulgurji narxlarni boshqarasiz; «narx og'ishi» hisoboti chegirma va narx qanday qo'llanganini ko'rsatadi.\n" + _UI_NOTE["uz"],
      "<b>Скидки</b>\nСкидки создаются и редактируются в отдельном разделе. Вместе с несколькими видами цен вы управляете розничными и оптовыми ценами; отчёт «отклонение цены» показывает, как применялись скидки и цены.\n" + _UI_NOTE["ru"],
      "<b>Тахфифҳо</b>\nТахфифҳо дар бахши алоҳида сохта ва таҳрир мешаванд. Якҷоя бо якчанд намуди нарх нархҳои чакана ва яклухтро идора мекунед; ҳисоботи «фарқи нарх» нишон медиҳад, ки тахфиф ва нарх чӣ тавр истифода шудаанд.\n" + _UI_NOTE["tj"],
      "<b>Discounts</b>\nDiscounts are created and edited in a separate section. With multiple price types you manage retail and wholesale prices; the “price deviation” report shows how discounts and prices were applied.\n" + _UI_NOTE["en"],
      more=("p_prices", "h_cashback")),

    E("h_kpi", "howto",
      "kpi qanday sozlanadi, kpi, xodim kpi, motivatsiya, xodimlarga bonus, samaradorlik ko'rsatkichi, "
      "как настроить kpi, kpi, мотивация сотрудников, kpi продавцов, бонус сотрудникам, показатели эффективности, "
      "kpi чӣ тавр, ангезиши кормандон, бонус ба кормандон, нишондиҳандаи самаранокӣ, "
      "how to set up kpi, kpi, employee kpi, sales kpi, staff motivation, performance indicators",
      ("KPI sozlash", "Настройка KPI", "Танзими KPI", "KPI setup"),
      "<b>KPI</b>\nKPI sozlamalari alohida bo'limda yuritiladi; xodim bo'yicha savdo hisobotlari (kim qancha sotdi) va distribyutsiyadagi agent ko'rsatkichlari baholash uchun asos bo'ladi. KPI qoidalarini (ko'rsatkich, maqsad, mukofot) jarayoningizga moslab joriy etishda sozlaymiz.\n" + _UI_NOTE["uz"],
      "<b>KPI</b>\nНастройки KPI ведутся в отдельном разделе; отчёты продаж по сотрудникам (кто сколько продал) и показатели агентов в дистрибуции служат основой для оценки. Правила KPI (показатель, цель, вознаграждение) настраиваем под ваш процесс при внедрении.\n" + _UI_NOTE["ru"],
      "<b>KPI</b>\nТанзимоти KPI дар бахши алоҳида нигоҳ дошта мешавад; ҳисоботи фурӯш аз рӯи корманд (кӣ чӣ қадар фурӯхт) ва нишондиҳандаҳои агентҳо дар дистрибутсия асоси баҳодиҳӣ мебошанд. Қоидаҳои KPI (нишондиҳанда, ҳадаф, мукофот)-ро ҳангоми ҷорӣ намудан мувофиқи раванди шумо танзим мекунем.\n" + _UI_NOTE["tj"],
      "<b>KPI</b>\nKPI settings live in a separate section; sales-by-employee reports (who sold how much) and agent metrics in distribution are the basis for evaluation. We configure KPI rules (metric, target, reward) for your process during implementation.\n" + _UI_NOTE["en"],
      more=("p_staff", "m_staff", "p_agents")),

    E("h_leadform", "howto",
      "lid forma, lid formasi, saytga forma, ochiq forma, ariza formasi, forma orqali ariza, "
      "лид форма, лид-форма, форма заявки, форма на сайте, публичная форма, заявки с сайта, "
      "шакли лид, шакли ариза, шакл барои сайт, дархост аз сайт, "
      "lead form, website form, public form, capture leads, web form",
      ("Lid-formalar", "Лид-формы", "Шаклҳои лид", "Lead forms"),
      "<b>Lid-formalar</b>\nCRM'da ochiq (public) lid-formalar yaratiladi: mijoz formani to'ldiradi — ariza CRM'ga tushadi va voronkada ishlanadi; manba va teglar bilan belgilanadi.\n" + _UI_NOTE["uz"],
      "<b>Лид-формы</b>\nВ CRM создаются публичные лид-формы: клиент заполняет форму — заявка попадает в CRM и обрабатывается в воронке; помечается источником и тегами.\n" + _UI_NOTE["ru"],
      "<b>Шаклҳои лид</b>\nДар CRM шаклҳои кушодаи лид сохта мешаванд: муштарӣ шаклро пур мекунад — дархост ба CRM меояд ва дар воронка коркард мешавад; бо манбаъ ва тегҳо қайд мешавад.\n" + _UI_NOTE["tj"],
      "<b>Lead forms</b>\nPublic lead forms are created in CRM: a customer fills the form, the request lands in CRM and is worked in the funnel, tagged with its source.\n" + _UI_NOTE["en"],
      more=("m_crm", "p_leads")),

    E("h_returns", "howto",
      "mijozdan tovar qaytarib olish, mijozdan qaytarish, mijoz qaytardi, возврат от покупателя, возврат от клиента, покупатель вернул, "
      "qaytarish, tovar qaytarish, mijoz tovarni qaytardi, yetkazib beruvchiga qaytarish, qaytarishni qanday qilaman, "
      "возврат товара, возврат, клиент вернул товар, возврат поставщику, как оформить возврат, "
      "баргардонидани мол, баргардонӣ, муштарӣ молро баргардонд, баргардонӣ ба таъминкунанда, "
      "refund, return goods, customer return, return to supplier, how to process a return",
      ("Qaytarish", "Возвраты", "Баргардонӣ", "Returns"),
      "<b>Qaytarish</b>\nQaytarishlar hujjat bilan yuritiladi: savdoda — mijoz qaytarishi (kassada), xaridda — yetkazib beruvchiga qaytarish. Kassadagi qaytarishlar nazorat va kassir hisobotlarida ko'rinadi.\n" + _UI_NOTE["uz"],
      "<b>Возвраты</b>\nВозвраты оформляются документами: в продажах — возврат от клиента (на кассе), в закупках — возврат поставщику. Кассовые возвраты видны в контрольных отчётах и отчётах по кассирам.\n" + _UI_NOTE["ru"],
      "<b>Баргардонӣ</b>\nБаргардониҳо бо ҳуҷҷат сабт мешаванд: дар фурӯш — баргардонӣ аз муштарӣ (дар хазина), дар харид — баргардонӣ ба таъминкунанда. Баргардониҳои хазина дар ҳисоботҳои назоратӣ ва хазинадорон намоёнанд.\n" + _UI_NOTE["tj"],
      "<b>Returns</b>\nReturns are documents: in sales a customer return (at the POS), in purchasing a return to the supplier. POS returns show up in control and cashier reports.\n" + _UI_NOTE["en"],
      more=("p_cashier", "m_purchasing")),

    E("h_reconciliation", "howto",
      "akt sverka, akt-sverka, solishtirma akt, hisob-kitobni solishtirish, kontragent bilan solishtirish, "
      "акт сверки, сверка, сверка взаиморасчётов, акт сверки с контрагентом, "
      "акти муқоиса, муқоисаи ҳисоббаробаркунӣ, "
      "reconciliation act, statement of account, reconcile balances",
      ("Akt-sverka", "Акт сверки", "Акти муқоиса", "Reconciliation act"),
      "<b>Solishtirma akt (akt-sverka)</b>\nBITO'da kontragent (mijoz yoki yetkazib beruvchi) bilan o'zaro hisob-kitob bo'yicha solishtirma akt shakllanadi — kim kimga qancha qarzdorligi hujjatlar asosida ko'rinadi.\n" + _UI_NOTE["uz"],
      "<b>Акт сверки</b>\nВ BITO формируется акт сверки взаиморасчётов с контрагентом (клиентом или поставщиком) — кто кому сколько должен, видно по документам.\n" + _UI_NOTE["ru"],
      "<b>Акти муқоиса</b>\nДар BITO акти муқоисаи ҳисоббаробаркунӣ бо контрагент (муштарӣ ё таъминкунанда) сохта мешавад — кӣ ба кӣ чӣ қадар қарздор аст, аз рӯи ҳуҷҷатҳо намоён аст.\n" + _UI_NOTE["tj"],
      "<b>Reconciliation act</b>\nBITO builds a reconciliation act with a counterparty (customer or supplier) — who owes whom how much, based on the documents.\n" + _UI_NOTE["en"],
      more=("p_suppliers", "m_finance")),
]
