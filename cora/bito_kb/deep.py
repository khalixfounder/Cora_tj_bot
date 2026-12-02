"""BITO «ichidan»: pul harakatlari, fayl biriktirish, sozlamalar, bildirishnomalar.

Manba: BITO API'ning o'z tavsiflari (moliya amallari — xarajat/kirim/o'tkazma/valyuta ayirboshlash; fayl biriktirish;
savdo, ombor, moliya, eslatma va xabar sozlamalari; marketing sozlamalari — kutilgan tovar xabari). Faqat API'da bor narsa yoziladi;
tarif va Tojikistondagi ulanishlar (SMS provayder) — mutaxassis aniqlaydi. Narx aytilmaydi.
"""
from __future__ import annotations

from .core import E
from .problems import _UI_NOTE

ENTRIES = [
    E("h_expense", "howto",
      "xarajat kiritish, xarajatlarni qanday kiritaman, xarajat qanday kiritiladi, xarajat yozish, xarajatni yozish, chiqim kiritish, pul kirimi, "
      "pul o'tkazish, kassadan kassaga, kassadan kassaga o'tkazish, ijara xarajati, kommunal xarajat, katta xarajatni tasdiqlash, "
      "как внести расходы, как внести расход, внести расход, учёт расходов, записать расход, перевод между кассами, перевод денег между кассами, "
      "хароҷот ворид кардан, хароҷотро чӣ тавр ворид кунам, интиқоли пул байни хазинаҳо, "
      "how to record expenses, record an expense, add expense, transfer between cash desks",
      ("Xarajat va pul harakati", "Расходы и движение денег", "Хароҷот ва гардиши пул", "Expenses and money moves"),
      "<b>Xarajat, kirim va pul o'tkazmalari</b>\nHar bir pul harakati Moliya bo'limida hujjat bilan yoziladi:\n"
      "• <b>Xarajat</b> — summa, valyuta, qaysi kassa yoki hisobdan, to'lov turi va kimga (yetkazib beruvchi, mijoz, xodim yoki boshqa shaxs). "
      "Chek yoki shartnoma rasmini biriktirasiz, kerak bo'lsa hisob-fakturaga bog'laysiz.\n"
      "• <b>Pul kirimi</b> — xuddi shunday: kimdan va qaysi kassaga.\n"
      "• <b>O'tkazma</b> — kassadan kassaga, masalan do'kon kassasidan bank hisobiga.\n"
      "• <b>Valyuta ayirboshlash</b> — bir kassadagi dollar boshqa kassaga somoniga almashtiriladi, ikkala summa ham yoziladi.\n"
      "🔒 Moliya sozlamalarida tasdiqlash chegarasi bor: undan katta xarajat tasdiqlashni talab qiladi.\n"
      "📊 Hammasi Foyda-zarar, Cash-flow va kassalar bo'yicha kirim-chiqim hisobotlariga o'zi tushadi.\n" + _UI_NOTE["uz"],
      "<b>Расходы, приходы и переводы денег</b>\nКаждое движение денег записывается документом в разделе «Финансы»:\n"
      "• <b>Расход</b> — сумма, валюта, из какой кассы или счёта, тип платежа и кому (поставщику, клиенту, сотруднику или другому лицу). "
      "Прикрепляете фото чека или договора, при необходимости привязываете к счёту-фактуре.\n"
      "• <b>Приход денег</b> — так же: от кого и в какую кассу.\n"
      "• <b>Перевод</b> — из кассы в кассу, например из кассы магазина на банковский счёт.\n"
      "• <b>Обмен валюты</b> — доллары из одной кассы меняются на сомони в другой, записываются обе суммы.\n"
      "🔒 В финансовых настройках есть порог согласования: расход выше него требует подтверждения.\n"
      "📊 Всё само попадает в отчёты «Прибыли и убытки», Cash-flow и приход-расход по кассам.\n" + _UI_NOTE["ru"],
      "<b>Хароҷот, даромад ва интиқоли пул</b>\nҲар як гардиши пул дар бахши «Молия» бо ҳуҷҷат сабт мешавад:\n"
      "• <b>Хароҷот</b> — маблағ, асъор, аз кадом хазина ё ҳисоб, навъи пардохт ва ба кӣ (таъминкунанда, муштарӣ, корманд ё шахси дигар). "
      "Акси чек ё шартномаро замима мекунед, дар ҳолати зарурӣ ба ҳисобнома-фактура мепайвандед.\n"
      "• <b>Даромади пул</b> — ҳамин тавр: аз кӣ ва ба кадом хазина.\n"
      "• <b>Интиқол</b> — аз хазина ба хазина, масалан аз хазинаи мағоза ба ҳисоби бонкӣ.\n"
      "• <b>Мубодилаи асъор</b> — доллар аз як хазина ба сомонӣ дар хазинаи дигар иваз мешавад, ҳарду маблағ сабт мегардад.\n"
      "🔒 Дар танзимоти молия ҳадди тасдиқ ҳаст: хароҷоти аз он калонтар тасдиқро талаб мекунад.\n"
      "📊 Ҳама худ ба ҳисоботҳои «Фоида ва зарар», Cash-flow ва даромаду хароҷот аз рӯи хазинаҳо медарояд.\n" + _UI_NOTE["tj"],
      "<b>Expenses, income and money transfers</b>\nEvery money movement is recorded as a document in Finance:\n"
      "• <b>Expense</b> — amount, currency, which cash desk or account it comes from, payment type and to whom (supplier, customer, employee "
      "or another person). Attach a photo of the receipt or contract and, if needed, link it to an invoice.\n"
      "• <b>Money in</b> — the same: from whom and into which cash desk.\n"
      "• <b>Transfer</b> — from one cash desk to another, e.g. from the shop till to the bank account.\n"
      "• <b>Currency exchange</b> — dollars from one cash desk are exchanged into somoni in another; both amounts are recorded.\n"
      "🔒 Finance settings have an approval threshold: an expense above it needs approval.\n"
      "📊 Everything flows into the P&amp;L, Cash-flow and income/expense-by-cash-desk reports automatically.\n" + _UI_NOTE["en"],
      more=("m_finance", "multi_currency", "files")),

    E("files", "module",
      "fayl biriktirish, rasm biriktirish, hujjatga fayl, hujjatga rasm, chek rasmini biriktirish, shartnomani biriktirish, fayl yuklash, "
      "прикрепить файл, прикрепить фото, вложения, вложение к документу, прикрепить договор, загрузить файл, "
      "замимаи файл, замима кардани акс, "
      "attach file, attach photo, attachments, upload document",
      ("Fayl biriktirish", "Вложения и файлы", "Замимаи файлҳо", "File attachments"),
      "<b>Fayl va rasm biriktirish</b>\nBITO'da hujjatga rasm, video, audio yoki istalgan fayl biriktiriladi:\n"
      "• pul harakati — xarajat cheki, to'lov kvitansiyasi;\n• hisob-faktura va xarid — yetkazib beruvchi nakladnoyi;\n"
      "• yetkazib beruvchi — shartnoma, sertifikatlar;\n• vazifa — topshiriq bo'yicha rasm yoki hujjat;\n• tovar kategoriyasi.\n"
      "Qog'oz chek va shartnomalar yo'qolmaydi — kerakli hujjat ichida turadi. Tovar kartasiga rasm qo'yiladi.\n"
      "💬 «Bu xarajatni kim qildi va cheki qani?» degan savol yo'qoladi.",
      "<b>Вложения: файлы и фото</b>\nВ BITO к документу прикрепляются фото, видео, аудио или любой файл:\n"
      "• движение денег — чек расхода, квитанция об оплате;\n• счёт-фактура и закупка — накладная поставщика;\n"
      "• поставщик — договор, сертификаты;\n• задача — фото или документ по поручению;\n• категория товаров.\n"
      "Бумажные чеки и договоры не теряются — они лежат внутри нужного документа. В карточку товара добавляется фото.\n"
      "💬 Вопрос «кто сделал этот расход и где чек?» больше не возникает.",
      "<b>Замимаи файл ва акс</b>\nДар BITO ба ҳуҷҷат акс, видео, аудио ё ҳар гуна файл замима мешавад:\n"
      "• гардиши пул — чеки хароҷот, квитансияи пардохт;\n• ҳисобнома-фактура ва харид — борхати таъминкунанда;\n"
      "• таъминкунанда — шартнома, сертификатҳо;\n• вазифа — акс ё ҳуҷҷат оид ба супориш;\n• категорияи мол.\n"
      "Чек ва шартномаҳои коғазӣ гум намешаванд — дар дохили ҳуҷҷати лозимӣ меистанд. Ба корти мол акс гузошта мешавад.\n"
      "💬 Саволи «ин хароҷотро кӣ кард ва чекаш куҷост?» дигар пайдо намешавад.",
      "<b>File and photo attachments</b>\nIn BITO you attach photos, video, audio or any file to a document:\n"
      "• money movements — expense receipt, payment slip;\n• invoices and purchases — the supplier's waybill;\n"
      "• suppliers — contract, certificates;\n• tasks — a photo or document for the assignment;\n• product categories.\n"
      "Paper receipts and contracts are no longer lost — they sit inside the right document. Product cards hold a photo.\n"
      "💬 The question “who made this expense and where is the receipt?” disappears.",
      more=("h_expense", "tasks", "m_purchasing")),

    E("settings", "module",
      "sozlamalar, bito sozlamalari, savdo sozlamalari, ombor sozlamalari, moliya sozlamalari, yaxlitlash, narxni yaxlitlash, standart ombor, "
      "настройки, настройки продаж, настройки склада, настройки финансов, округление, округление цены, склад по умолчанию, "
      "танзимот, танзимоти фурӯш, танзимоти анбор, танзимоти молия, "
      "settings, sale settings, warehouse settings, finance settings, rounding",
      ("Sozlamalar", "Настройки", "Танзимот", "Settings"),
      "<b>Sozlamalar: tizim biznesingizga moslashadi</b>\n"
      "• <b>Savdo:</b> narxni yaxlitlash, soliq qanday hisoblanishi, standart ombor va boshqalar — har bir firma uchun alohida.\n"
      "• <b>Moliya:</b> ko'p valyuta; katta xarajat uchun tasdiqlash chegarasi; minimal narxdan past chegirmaga ruxsat berasizmi yoki yo'qmi.\n"
      "• <b>Ombor:</b> ko'chirishni alohida qabulsiz to'g'ridan-to'g'ri o'tkazish, yangi tovarni qoldig'i bilan yaratish, "
      "ombor hujjatlarida sotuv narxini ko'rsatish.\n"
      "• <b>Eslatmalar:</b> vazifa haqida necha daqiqa oldin eslatilishi.\n"
      "• <b>Bildirishnomalar:</b> hisobot boti, mijoz boti va SMS'da qaysi ma'lumot ko'rinishi.\n"
      "• <b>Huquqlar:</b> har bir rol nimani ko'radi va nima qila oladi.\n"
      "Bularni joriy etishda biznesingizga moslab birga sozlaymiz.\n" + _UI_NOTE["uz"],
      "<b>Настройки: система подстраивается под ваш бизнес</b>\n"
      "• <b>Продажи:</b> округление цены, порядок расчёта налога, склад по умолчанию и др. — отдельно для каждой фирмы.\n"
      "• <b>Финансы:</b> мультивалютность; порог согласования крупных расходов; разрешать ли скидку ниже минимальной цены.\n"
      "• <b>Склад:</b> перемещение сразу, без отдельной приёмки; создание нового товара сразу с остатком; показ цены продажи в складских документах.\n"
      "• <b>Напоминания:</b> за сколько минут напоминать о задаче.\n"
      "• <b>Уведомления:</b> какие данные видны в боте отчётов, боте клиента и SMS.\n"
      "• <b>Права:</b> что видит и что может делать каждая роль.\n"
      "Всё это настраиваем вместе под ваш бизнес при внедрении.\n" + _UI_NOTE["ru"],
      "<b>Танзимот: система ба тиҷорати шумо мутобиқ мешавад</b>\n"
      "• <b>Фурӯш:</b> мудавваркунии нарх, тартиби ҳисоби андоз, анбори пешфарз ва ғайра — барои ҳар як ширкат алоҳида.\n"
      "• <b>Молия:</b> якчанд асъор; ҳадди тасдиқи хароҷоти калон; иҷозат додан ё надодани тахфиф аз нархи ҳадди ақал пасттар.\n"
      "• <b>Анбор:</b> интиқол бе қабули алоҳида, сохтани моли нав бо бақия, нишон додани нархи фурӯш дар ҳуҷҷатҳои анбор.\n"
      "• <b>Ёдраскуниҳо:</b> чанд дақиқа пеш дар бораи вазифа хабар додан.\n"
      "• <b>Огоҳиномаҳо:</b> дар боти ҳисобот, боти муштарӣ ва SMS кадом маълумот намоён аст.\n"
      "• <b>Ҳуқуқҳо:</b> ҳар нақш чиро мебинад ва чӣ кор карда метавонад.\n"
      "Инҳоро ҳангоми ҷорӣ намудан якҷоя мувофиқи тиҷорати шумо танзим мекунем.\n" + _UI_NOTE["tj"],
      "<b>Settings: the system adapts to your business</b>\n"
      "• <b>Sales:</b> price rounding, how tax is calculated, default warehouse and more — separately for each company.\n"
      "• <b>Finance:</b> multi-currency; an approval threshold for large expenses; whether discounts below the minimum price are allowed.\n"
      "• <b>Warehouse:</b> transfers straight away without a separate acceptance step; creating a new product with opening stock; "
      "showing the sale price in warehouse documents.\n"
      "• <b>Reminders:</b> how many minutes before a task you get a reminder.\n"
      "• <b>Notifications:</b> which data is shown in the report bot, the customer bot and SMS.\n"
      "• <b>Permissions:</b> what each role can see and do.\n"
      "We configure all of this together for your business during implementation.\n" + _UI_NOTE["en"],
      more=("notify", "p_prices", "m_staff")),

    E("notify", "module",
      "bildirishnoma, bildirishnomalar, xabarnoma, hisobot boti, savdo haqida xabar, har bir savdo haqida xabar, telefonga xabar keladimi, "
      "egasiga xabar, kutilgan tovar, kutilayotgan tovar, tovar kelganda xabar, mijoz kutayotgan tovar, kutayotgan tovar kelsa, "
      "уведомления, уведомление о продаже, уведомления о продажах, бот отчётов, сообщение о каждой продаже, уведомление владельцу, ожидаемый товар, "
      "сообщить когда товар придёт, огоҳинома, огоҳиномаҳо, боти ҳисобот, хабар дар бораи фурӯш, "
      "notifications, sales notifications, report bot, expected product",
      ("Bildirishnomalar va botlar", "Уведомления и боты", "Огоҳиномаҳо ва ботҳо", "Notifications and bots"),
      "<b>Bildirishnomalar: hisobot boti, mijoz boti, SMS</b>\n"
      "• <b>Hisobot boti</b> (egasi va rahbarlar uchun Telegram): savdo, xarid, pul harakati, ko'chirish, ishlab chiqarish va vazifalar bo'yicha "
      "xabar keladi — do'konda bo'lmasangiz ham hammasi telefoningizda.\n"
      "• <b>Mijoz boti:</b> mijozga xaridi haqida xabar boradi, u o'z buyurtmalari va balansini ko'radi.\n"
      "• <b>SMS:</b> shablonlar orqali xabar va eslatmalar (masalan, qarz haqida).\n"
      "• <b>Kutilgan tovar:</b> mijoz kutayotgan tovar kelganda unga SMS yoki bot orqali xabar boradi.\n"
      "Har bir xabarda qaysi ma'lumot ko'rinishini o'zingiz sozlaysiz. Tojikistondagi tarifingizda qaysilari borligini va SMS qaysi provayder "
      "orqali ketishini mutaxassis aniqlaydi.",
      "<b>Уведомления: бот отчётов, бот клиента, SMS</b>\n"
      "• <b>Бот отчётов</b> (Telegram для владельца и руководителей): сообщения о продажах, закупках, движении денег, перемещениях, производстве "
      "и задачах — всё в телефоне, даже когда вас нет в магазине.\n"
      "• <b>Бот клиента:</b> клиенту приходит сообщение о покупке, он видит свои заказы и баланс.\n"
      "• <b>SMS:</b> сообщения и напоминания по шаблонам (например, о долге).\n"
      "• <b>Ожидаемый товар:</b> когда приходит товар, который ждёт клиент, ему уходит SMS или сообщение в боте.\n"
      "Какие данные видны в каждом сообщении — настраиваете сами. Что входит в ваш тариф в Таджикистане и через какого провайдера идут SMS, "
      "уточнит специалист.",
      "<b>Огоҳиномаҳо: боти ҳисобот, боти муштарӣ, SMS</b>\n"
      "• <b>Боти ҳисобот</b> (Telegram барои соҳиб ва роҳбарон): хабар дар бораи фурӯш, харид, гардиши пул, интиқол, истеҳсолот ва вазифаҳо — "
      "ҳатто вақте ки дар мағоза нестед, ҳама дар телефони шумост.\n"
      "• <b>Боти муштарӣ:</b> ба муштарӣ дар бораи хариди ӯ хабар меояд, ӯ фармоишҳо ва тавозуни худро мебинад.\n"
      "• <b>SMS:</b> хабарҳо ва ёдраскуниҳо тавассути қолибҳо (масалан, дар бораи қарз).\n"
      "• <b>Моли интизорӣ:</b> вақте моле, ки муштарӣ интизор аст, мерасад, ба ӯ SMS ё хабар дар бот меравад.\n"
      "Дар ҳар хабар кадом маълумот намоён аст — худатон танзим мекунед. Дар тарифи шумо дар Тоҷикистон чӣ дохил аст ва SMS тавассути "
      "кадом провайдер меравад, мутахассис муайян мекунад.",
      "<b>Notifications: report bot, customer bot, SMS</b>\n"
      "• <b>Report bot</b> (Telegram for the owner and managers): messages about sales, purchases, money movements, transfers, production "
      "and tasks — everything is on your phone even when you are away from the shop.\n"
      "• <b>Customer bot:</b> the customer gets a message about their purchase and sees their orders and balance.\n"
      "• <b>SMS:</b> messages and reminders from templates (e.g. about a debt).\n"
      "• <b>Expected product:</b> when a product a customer is waiting for arrives, they get an SMS or a bot message.\n"
      "You choose which data each message shows. A specialist will confirm what your plan in Tajikistan includes and which SMS provider is used.",
      more=("tg_bots", "p_debts", "settings")),
]
