"""Bito mahsulotlari: POS, ERP, BiOne, tanlash, ulanish, qo'shimcha sohalar («Bito analizi» hujjati, 1–3, 17-bo'limlar).

NARX YO'Q: narx auditdan keyin mutaxassis aytadi. Hujjatdagi [TEKSHIRING] joylari — «mutaxassis aniqlaydi/tasdiqlaydi».
Dorixona (17.6) ataylab kiritilmagan — BITO dorixonalar bilan ishlamaydi.
"""
from __future__ import annotations

from .core import E

ENTRIES = [
    E("products", "product",
      "pos va erp farqi, pos bilan erp farqi, pos yoki erp, posmi erpmi, bito pos va bito erp, bito pos bito erp farqi, uchta dastur, uchta mahsulot, bito mahsulotlari, bito dasturlari, qanday dasturlaringiz bor, "
      "разница pos и erp, pos или erp, чем pos отличается от erp, bito pos и bito erp, три продукта, продукты bito, какие программы есть, "
      "фарқи pos ва erp, pos ё erp, се маҳсулот, маҳсулоти bito, кадом барномаҳо доред, "
      "pos vs erp, difference between pos and erp, bito products, three products, which programs do you have",
      ("POS, ERP va BiOne farqi", "POS, ERP и BiOne", "POS, ERP ва BiOne", "POS, ERP and BiOne"),
      "<b>Bito'ning uchta mahsuloti</b>\n🧾 <b>Bito POS</b> — do'kon va savdo nuqtasi uchun: kassada tez sotish, qoldiq, nasiya, mijoz bazasi, keshbek, kassa va kunlik hisobot. "
      "Odatda 1–3 do'kon, kafe yoki xizmat nuqtasi, 1–10 xodim. Ishga tushirish — odatda 1–3 kun.\n"
      "🏢 <b>Bito ERP</b> — butun kompaniya uchun: filiallar tarmog'i, ombor, ta'minot, ishlab chiqarish, distribyutsiya va agentlar, to'liq moliya (cash-flow, foyda-zarar, balans), "
      "CRM (lid, voronka, vazifa, SMS). Joriy qilish — 1–4 hafta.\n"
      "📱 <b>BiOne</b> — xaridorlaringiz uchun tekin ilova: onlayn buyurtma, olib ketish, keshbek, sharhlar.\n"
      "Uchalasi bitta bazada: POS'dagi tovar, narx va qoldiq BiOne'da avtomatik ko'rinadi; biznes o'sganda POS'dan ERP'ga ma'lumot yo'qotmasdan o'tasiz. Hammasi Web, Android va iOS'da.",
      "<b>Три продукта Bito</b>\n🧾 <b>Bito POS</b> — для магазина и точки продаж: быстрая касса, остатки, рассрочка, база клиентов, кешбэк, кассовый и дневной отчёт. "
      "Обычно 1–3 магазина, кафе или точка услуг, 1–10 сотрудников. Запуск — обычно 1–3 дня.\n"
      "🏢 <b>Bito ERP</b> — для всей компании: сеть филиалов, склад, снабжение, производство, дистрибуция и агенты, полные финансы (cash-flow, прибыли и убытки, баланс), "
      "CRM (лиды, воронка, задачи, SMS). Внедрение — 1–4 недели.\n"
      "📱 <b>BiOne</b> — бесплатное приложение для ваших покупателей: онлайн-заказ, самовывоз, кешбэк, отзывы.\n"
      "Все три в одной базе: товары, цены и остатки из POS автоматически видны в BiOne; при росте бизнеса переходите с POS на ERP без потери данных. Всё работает в Web, Android и iOS.",
      "<b>Се маҳсулоти Bito</b>\n🧾 <b>Bito POS</b> — барои мағоза ва нуқтаи фурӯш: хазинаи зуд, бақия, насия, пойгоҳи муштариён, кешбэк, ҳисоботи хазина ва рӯзона. "
      "Одатан 1–3 мағоза, қаҳвахона ё нуқтаи хизматрасонӣ, 1–10 корманд. Оғоз — одатан 1–3 рӯз.\n"
      "🏢 <b>Bito ERP</b> — барои тамоми ширкат: шабакаи филиалҳо, анбор, таъминот, истеҳсолот, дистрибутсия ва агентҳо, молияи пурра (cash-flow, фоида ва зиён, баланс), "
      "CRM (лид, воронка, вазифа, SMS). Ҷорӣ намудан — 1–4 ҳафта.\n"
      "📱 <b>BiOne</b> — барномаи ройгон барои харидорони шумо: фармоиши онлайн, бурдан аз мағоза, кешбэк, шарҳҳо.\n"
      "Ҳар се дар як пойгоҳ: мол, нарх ва бақияи POS дар BiOne худкор намоён мешавад; ҳангоми рушди тиҷорат аз POS ба ERP бе гум кардани маълумот мегузаред. Ҳама дар Web, Android ва iOS кор мекунад.",
      "<b>Bito's three products</b>\n🧾 <b>Bito POS</b> — for a shop or point of sale: fast checkout, stock, instalments, customer base, cashback, cash and daily reports. "
      "Typically 1–3 shops, a cafe or a service point, 1–10 staff. Launch usually takes 1–3 days.\n"
      "🏢 <b>Bito ERP</b> — for the whole company: branch networks, warehouse, purchasing, production, distribution and agents, full finance (cash flow, P&amp;L, balance sheet), "
      "CRM (leads, pipeline, tasks, SMS). Implementation takes 1–4 weeks.\n"
      "📱 <b>BiOne</b> — a free app for your shoppers: online orders, pick-up, cashback, reviews.\n"
      "All three share one database: POS products, prices and stock appear in BiOne automatically, and as you grow you move from POS to ERP without losing data. Everything runs on Web, Android and iOS.",
      more=("fit_test", "bione", "growth")),

    E("fit_test", "product",
      "qaysi biri mos, menga qaysi biri mos, menga qaysi dastur mos, menga qaysi dastur kerak, menga pos kerakmi, menga erp kerakmi, qaysini tanlay, qaysi birini olay, posmi yoki erpmi kerak, "
      "что мне подходит, что мне выбрать, мне нужен pos или erp, какую программу выбрать, "
      "ба ман кадомаш мувофиқ, кадомашро интихоб кунам, ба ман pos лозим аст ё erp, "
      "which one suits me, which should i choose, do i need pos or erp, what fits my business",
      ("Qaysi biri mos: POS yoki ERP", "Что выбрать: POS или ERP", "Кадомаш мувофиқ: POS ё ERP", "Which fits: POS or ERP"),
      "<b>Sizga POS mosmi yoki ERP? — 6 savol</b>\n1. Nechta savdo nuqtangiz bor? 1–2 → POS; 3 va undan ko'p → ERP.\n2. O'zingiz ishlab chiqarasizmi (mebel, non, tikuv, qadoqlash)? Ha → ERP.\n"
      "3. Ulgurji yoki agentlar orqali sotasizmi? Ha → ERP.\n4. Dasturda nechta xodim ishlaydi? 3 gacha → POS; 5 va undan ko'p → ERP.\n"
      "5. Ta'minotchilar bilan qarz-hisob ko'pmi, valyutada ishlaysizmi? Ko'p bo'lsa → ERP.\n6. Xaridorlaringiz qaytib kelishi va onlayn buyurtma berishi kerakmi? Ha → POS yoki ERP bilan birga BiOne.\n"
      "✅ Ikki va undan ko'p javob ERP tomonda bo'lsa — ERP, aks holda POS.\n"
      "Misollar: mahalla do'koni yoki 1–2 ta kiyim do'koni — POS + BiOne; kafe — POS; kiyim tarmog'i (3+) — ERP + BiOne; mebel, non sexi, FMCG distribyutor, nasiya savdo — ERP.\n"
      "👉 Bepul mini-auditda (/start) aniq tavsiya beraman.",
      "<b>Вам подходит POS или ERP? — 6 вопросов</b>\n1. Сколько у вас точек продаж? 1–2 → POS; 3 и больше → ERP.\n2. Производите сами (мебель, хлеб, пошив, фасовка)? Да → ERP.\n"
      "3. Продаёте оптом или через агентов? Да → ERP.\n4. Сколько сотрудников работает в программе? До 3 → POS; 5 и больше → ERP.\n"
      "5. Много расчётов с поставщиками, работаете в валюте? Если много → ERP.\n6. Нужно, чтобы покупатели возвращались и заказывали онлайн? Да → BiOne вместе с POS или ERP.\n"
      "✅ Если два и больше ответа на стороне ERP — ERP, иначе POS.\n"
      "Примеры: магазин у дома или 1–2 магазина одежды — POS + BiOne; кафе — POS; сеть одежды (3+) — ERP + BiOne; мебельный или хлебный цех, FMCG-дистрибьютор, продажи в рассрочку — ERP.\n"
      "👉 На бесплатном мини-аудите (/start) дам точную рекомендацию.",
      "<b>Ба шумо POS мувофиқ аст ё ERP? — 6 савол</b>\n1. Чанд нуқтаи фурӯш доред? 1–2 → POS; 3 ва зиёда → ERP.\n2. Худатон истеҳсол мекунед (мебел, нон, дӯзандагӣ, бастабандӣ)? Ҳа → ERP.\n"
      "3. Яклухт ё тавассути агентҳо мефурӯшед? Ҳа → ERP.\n4. Дар барнома чанд корманд кор мекунад? То 3 → POS; 5 ва зиёда → ERP.\n"
      "5. Ҳисоб-китоб бо таъминкунандагон зиёд аст, бо асъор кор мекунед? Агар зиёд бошад → ERP.\n6. Лозим аст, ки харидорон баргарданд ва онлайн фармоиш диҳанд? Ҳа → BiOne ҳамроҳи POS ё ERP.\n"
      "✅ Агар ду ва зиёда ҷавоб тарафи ERP бошад — ERP, вагарна POS.\n"
      "Мисолҳо: мағозаи маҳалла ё 1–2 мағозаи либос — POS + BiOne; қаҳвахона — POS; шабакаи либос (3+) — ERP + BiOne; сехи мебел ё нон, дистрибутори FMCG, савдои насия — ERP.\n"
      "👉 Дар аудити хурди ройгон (/start) тавсияи дақиқ медиҳам.",
      "<b>POS or ERP? — 6 questions</b>\n1. How many points of sale? 1–2 → POS; 3 or more → ERP.\n2. Do you produce yourself (furniture, bread, sewing, packing)? Yes → ERP.\n"
      "3. Do you sell wholesale or through agents? Yes → ERP.\n4. How many staff use the program? Up to 3 → POS; 5 or more → ERP.\n"
      "5. Many supplier settlements, working in foreign currency? If many → ERP.\n6. Do you want shoppers to come back and order online? Yes → BiOne together with POS or ERP.\n"
      "✅ Two or more answers on the ERP side — ERP, otherwise POS.\n"
      "Examples: a neighbourhood shop or 1–2 clothing shops — POS + BiOne; a cafe — POS; a clothing chain (3+) — ERP + BiOne; a furniture or bakery workshop, an FMCG distributor, instalment sales — ERP.\n"
      "👉 In the free mini-audit (/start) I'll give an exact recommendation.",
      more=("products", "growth", "price")),

    E("growth", "product",
      "posdan erpga o'tish, erpga o'tsam, keyin erpga o'tsa bo'ladimi, biznes o'ssa, biznesim o'ssa, ikkinchi do'kon ochsam, kengaytirish, keyin kengaytirsa bo'ladimi, "
      "переход с pos на erp, если бизнес вырастет, откроем второй магазин, потом можно расширить, перейти на erp, "
      "гузариш аз pos ба erp, агар тиҷорат рушд кунад, мағозаи дуюм кушоям, баъдтар васеъ кардан, "
      "upgrade from pos to erp, if my business grows, open a second shop, can i upgrade later",
      ("POS'dan ERP'ga o'sish", "Рост с POS до ERP", "Аз POS ба ERP", "Growing from POS to ERP"),
      "<b>Biznes o'sganda — POS'dan ERP'ga</b>\nBugun sizga POS yetarli bo'lishi mumkin. Ertaga ikkinchi do'kon, ombor yoki ishlab chiqarish ochsangiz, hech narsani qaytadan kiritmaysiz: "
      "o'sha bazada ERP imkoniyatlari yoqiladi — tovarlar, mijozlar, qarzlar va tarix joyida qoladi.\n"
      "Boshqa ko'p dasturlarda o'sganda dasturni almashtirishga to'g'ri keladi — bu yana xarajat, vaqt va ma'lumot yo'qotish.\n"
      "👉 Rejalaringizni ayting — auditda qaysi bosqichda nima kerakligini ko'rsataman.",
      "<b>Бизнес растёт — с POS на ERP</b>\nСегодня вам может хватать POS. Откроете завтра второй магазин, склад или производство — ничего не вводите заново: "
      "в той же базе включаются возможности ERP, товары, клиенты, долги и история остаются на месте.\n"
      "Во многих других программах при росте приходится менять программу — это снова расходы, время и потеря данных.\n"
      "👉 Расскажите о планах — на аудите покажу, что понадобится на каждом этапе.",
      "<b>Тиҷорат рушд мекунад — аз POS ба ERP</b>\nИмрӯз шояд POS ба шумо кифоя бошад. Агар фардо мағозаи дуюм, анбор ё истеҳсолот кушоед, ҳеҷ чизро аз нав ворид намекунед: "
      "дар ҳамон пойгоҳ имкониятҳои ERP фаъол мешаванд — молҳо, муштариён, қарзҳо ва таърих дар ҷояшон мемонанд.\n"
      "Дар бисёр барномаҳои дигар ҳангоми рушд барномаро иваз кардан лозим мешавад — ин боз хароҷот, вақт ва гум шудани маълумот аст.\n"
      "👉 Дар бораи нақшаҳоятон гӯед — дар аудит нишон медиҳам, ки дар ҳар марҳила чӣ лозим аст.",
      "<b>As you grow — from POS to ERP</b>\nToday a POS may be enough. Tomorrow, when you open a second shop, a warehouse or production, you re-enter nothing: "
      "ERP features are switched on in the same database, and products, customers, debts and history stay in place.\n"
      "With many other programs growth means switching software — more cost, time and lost data.\n"
      "👉 Tell me your plans — in the audit I'll show what you need at each stage.",
      more=("products", "fit_test", "migration")),

    E("bione", "product",
      "bione, bi one, bione nima, bione ilovasi, xaridorlar ilovasi, xaridorlar uchun ilova, mijozlarim uchun ilova, mijozlar uchun ilova bormi, keshbek ilovasi, bione pos, "
      "бионе, би ван, приложение для покупателей, приложение для клиентов, есть приложение для моих клиентов, кешбэк приложение, "
      "барномаи харидорон, барнома барои муштариёни ман, "
      "shopper app, customer app, app for my customers, cashback app, loyalty app",
      ("BiOne — xaridorlar ilovasi", "BiOne — приложение покупателей", "BiOne — барномаи харидорон", "BiOne shopper app"),
      "<b>BiOne — xaridorlaringiz uchun ilova</b>\n«Bir ilova — yuzlab do'kon». Xaridor yaqin atrofdagi do'konlarni ko'radi, tovar tanlaydi, onlayn buyurtma berib, o'zi tanlagan filialdan olib ketadi "
      "va har xariddan keshbek yig'adi.\n• Katalog va qidiruv: narx va qoldiq do'konning Bito tizimidan real vaqtda.\n• Buyurtma holati va tarixi ilovada.\n"
      "• Keshbek onlayn buyurtmaga ham, do'kondagi xaridga ham yoziladi: kassada ilovadagi QR kod ko'rsatiladi. To'plangan keshbek keyingi xaridda ishlatiladi.\n"
      "• Sevimli do'konlar, xarid ro'yxati, sharh va baholar.\n"
      "🎁 BiOne butunlay <b>tekin</b> — do'kon ham, xaridor ham to'lamaydi. Google Play'da «Bione», App Store'da «Bione — Cashback &amp; Loyalty»; kassirlar uchun «Bione POS» ilovasi ham bor.\n"
      "BiOne Bito POS yoki Bito ERP bilan ishlaydi; Tojikistonda ulanishini mutaxassis tasdiqlaydi.",
      "<b>BiOne — приложение для ваших покупателей</b>\n«Одно приложение — сотни магазинов». Покупатель видит магазины рядом, выбирает товар, заказывает онлайн, забирает в выбранном филиале "
      "и копит кешбэк с каждой покупки.\n• Каталог и поиск: цены и остатки — из системы Bito магазина в реальном времени.\n• Статус и история заказов в приложении.\n"
      "• Кешбэк начисляется и за онлайн-заказ, и за покупку в магазине: на кассе показывают QR-код из приложения. Накопленный кешбэк тратится при следующей покупке.\n"
      "• Избранные магазины, список покупок, отзывы и оценки.\n"
      "🎁 BiOne полностью <b>бесплатный</b> — не платит ни магазин, ни покупатель. В Google Play «Bione», в App Store «Bione — Cashback &amp; Loyalty»; для кассиров есть приложение «Bione POS».\n"
      "BiOne работает вместе с Bito POS или Bito ERP; подключение в Таджикистане подтвердит специалист.",
      "<b>BiOne — барнома барои харидорони шумо</b>\n«Як барнома — садҳо мағоза». Харидор мағозаҳои наздикро мебинад, мол интихоб мекунад, онлайн фармоиш медиҳад, аз филиали интихобкардааш мебарад "
      "ва аз ҳар харид кешбэк ҷамъ мекунад.\n• Каталог ва ҷустуҷӯ: нарх ва бақия аз системаи Bito-и мағоза дар вақти воқеӣ.\n• Ҳолат ва таърихи фармоишҳо дар барнома.\n"
      "• Кешбэк ҳам барои фармоиши онлайн, ҳам барои хариди мағоза навишта мешавад: дар хазина QR-коди барнома нишон дода мешавад. Кешбэки ҷамъшуда дар хариди навбатӣ истифода мешавад.\n"
      "• Мағозаҳои дӯстдошта, рӯйхати харид, шарҳ ва баҳо.\n"
      "🎁 BiOne тамоман <b>ройгон</b> аст — на мағоза пардохт мекунад, на харидор. Дар Google Play «Bione», дар App Store «Bione — Cashback &amp; Loyalty»; барои хазинадорон барномаи «Bione POS» ҳам ҳаст.\n"
      "BiOne бо Bito POS ё Bito ERP кор мекунад; пайвастшавиро дар Тоҷикистон мутахассис тасдиқ мекунад.",
      "<b>BiOne — an app for your shoppers</b>\n“One app — hundreds of shops.” Shoppers see nearby shops, pick products, order online, collect at the branch they choose "
      "and earn cashback on every purchase.\n• Catalogue and search: prices and stock come from the shop's Bito system in real time.\n• Order status and history in the app.\n"
      "• Cashback is credited for online orders and in-store purchases: the shopper shows the app's QR code at the till. Saved cashback is spent on the next purchase.\n"
      "• Favourite shops, shopping lists, reviews and ratings.\n"
      "🎁 BiOne is completely <b>free</b> — neither the shop nor the shopper pays. “Bione” on Google Play, “Bione — Cashback &amp; Loyalty” on the App Store; cashiers have the “Bione POS” app.\n"
      "BiOne works together with Bito POS or Bito ERP; a specialist will confirm availability in Tajikistan.",
      more=("bione_owner", "bione_faq", "h_cashback")),

    E("bione_owner", "product",
      "bione foydasi, bione nima beradi, bione do'konga foydasi, bione menga nima beradi, bione qanday ishlaydi, bione ulash, bione qanday ulanadi, "
      "польза bione, что даёт bione, как работает bione, как подключить bione, "
      "фоидаи bione, bione чӣ медиҳад, bione чӣ тавр кор мекунад, "
      "bione benefits, how does bione work, connect bione",
      ("BiOne do'konga nima beradi", "Что BiOne даёт магазину", "BiOne ба мағоза чӣ медиҳад", "BiOne for shop owners"),
      "<b>BiOne do'koningizga nima beradi</b>\n1. Xaridor qaytib keladi: keshbek faqat sizning do'koningizda yig'iladi va ishlatiladi.\n"
      "2. O'z ilovangizni yozdirish shart emas — bu katta pul va oylab vaqt. BiOne'da do'koningiz tayyor ilovada, tovar va narxlari bilan.\n"
      "3. Yangi xaridorlar: ilovada yaqin do'konlar ro'yxati bor — sizni hali bilmaganlar ham ko'radi.\n"
      "4. Qo'lda ish yo'q: tovar, narx va qoldiq Bito'dan avtomatik; tovar tugasa ilovada ham «yo'q».\n"
      "5. Kassada navbat qisqaradi: buyurtma oldindan beriladi, sotuvchi yig'ib qo'yadi.\n6. Xaridor ma'lumoti sizning CRM'ingizda: keyin aksiya va SMS yuborasiz.\n"
      "7. Obro': sharh va baholar yangi xaridorga ishonch beradi.\n"
      "⚙️ Qanday ishlaydi: do'kon Bito'da ishlaydi → BiOne ulanadi → keshbek foizini o'zingiz belgilaysiz → ilovadagi buyurtma Bito'ga sotuv buyurtmasi bo'lib tushadi → yig'iladi → xaridor olib ketadi. "
      "Kassada QR skanerlanadi — keshbek xaridor balansiga yoziladi.",
      "<b>Что BiOne даёт вашему магазину</b>\n1. Покупатель возвращается: кешбэк копится и тратится только в вашем магазине.\n"
      "2. Не нужно заказывать своё приложение — это большие деньги и месяцы. В BiOne ваш магазин сразу в готовом приложении с товарами и ценами.\n"
      "3. Новые покупатели: в приложении есть список магазинов рядом — вас увидят и те, кто ещё не знает.\n"
      "4. Без ручной работы: товары, цены и остатки — из Bito автоматически; закончился товар — в приложении тоже «нет».\n"
      "5. Меньше очередей: заказ делают заранее, продавец собирает.\n6. Данные покупателей — в вашей CRM: потом отправляете акции и SMS.\n"
      "7. Репутация: отзывы и оценки дают доверие новым покупателям.\n"
      "⚙️ Как работает: магазин работает в Bito → подключается BiOne → процент кешбэка задаёте сами → заказ из приложения приходит в Bito как заказ на продажу → собирается → покупатель забирает. "
      "На кассе сканируют QR — кешбэк зачисляется покупателю.",
      "<b>BiOne ба мағозаи шумо чӣ медиҳад</b>\n1. Харидор бармегардад: кешбэк танҳо дар мағозаи шумо ҷамъ ва истифода мешавад.\n"
      "2. Сохтани барномаи худ лозим нест — ин пули калон ва моҳҳо вақт аст. Дар BiOne мағозаи шумо дар барномаи тайёр бо молҳо ва нархҳо.\n"
      "3. Харидорони нав: дар барнома рӯйхати мағозаҳои наздик ҳаст — шуморо онҳое ҳам мебинанд, ки ҳанӯз намешиносанд.\n"
      "4. Бе кори дастӣ: мол, нарх ва бақия аз Bito худкор; мол тамом шавад — дар барнома ҳам «нест».\n"
      "5. Навбат дар хазина кам мешавад: фармоиш пешакӣ дода мешавад, фурӯшанда ҷамъ мекунад.\n6. Маълумоти харидор дар CRM-и шумо: баъд аксия ва SMS мефиристед.\n"
      "7. Обрӯ: шарҳ ва баҳоҳо ба харидори нав эътимод медиҳанд.\n"
      "⚙️ Чӣ тавр кор мекунад: мағоза дар Bito кор мекунад → BiOne пайваст мешавад → фоизи кешбэкро худатон муайян мекунед → фармоиши барнома ба Bito ҳамчун фармоиши фурӯш меояд → ҷамъ карда мешавад → харидор мебарад. "
      "Дар хазина QR скан мешавад — кешбэк ба тавозуни харидор навишта мешавад.",
      "<b>What BiOne gives your shop</b>\n1. Shoppers come back: cashback is earned and spent only in your shop.\n"
      "2. No need to build your own app — that costs a lot and takes months. In BiOne your shop is in a ready app with its products and prices.\n"
      "3. New shoppers: the app lists nearby shops, so people who don't know you yet will see you.\n"
      "4. No manual work: products, prices and stock come from Bito automatically; sold out means “unavailable” in the app too.\n"
      "5. Shorter queues: orders are placed ahead and the seller picks them.\n6. Shopper data stays in your CRM for promotions and SMS.\n"
      "7. Reputation: reviews and ratings build trust with new shoppers.\n"
      "⚙️ How it works: the shop runs on Bito → BiOne is connected → you set the cashback rate → app orders arrive in Bito as sales orders → picked → collected. "
      "At the till the QR is scanned and cashback goes to the shopper's balance.",
      more=("bione", "bione_faq", "p_loyalty")),

    E("bione_faq", "product",
      "bione yetkazib berish, bioneda yetkazib berish bormi, bioneda to'lov, ilovada to'lash mumkinmi, xaridorlarim ilova o'rnatadimi, raqobatchi do'konlar bioneda, bitosiz bione, bione instagramdan nimasi yaxshi, "
      "доставка в bione, оплата в приложении bione, покупатели установят приложение, конкуренты в bione, bione без bito, чем bione лучше инстаграм, "
      "расонидан дар bione, пардохт дар bione, bione бе bito, "
      "bione delivery, pay in bione app, will my customers install, bione without bito, bione vs instagram",
      ("BiOne bo'yicha savollar", "Вопросы о BiOne", "Саволҳо дар бораи BiOne", "BiOne FAQ"),
      "<b>BiOne bo'yicha savollar</b>\n• <b>Xaridorlarim ilovani o'rnatadimi?</b> Keshbek beriladigan joyda o'rnatadi: kassada «QR ko'rsating, bonus oling» desangiz, doimiy xaridorlarning katta qismi tez o'rnatadi.\n"
      "• <b>Yetkazib berish bormi?</b> Hozir filialdan olib ketish bor; yetkazib berish rejasini mutaxassis aniqlaydi.\n• <b>Ilovada to'lash mumkinmi?</b> Buni mutaxassis aniqlaydi.\n"
      "• <b>Raqobatchi do'konlar ham ilovada bo'ladimi?</b> Ha, ilova ko'p do'konni jamlaydi, lekin keshbek har do'konda alohida — xaridor sizning bonusingizni faqat sizda ishlatadi.\n"
      "• <b>Bito'siz BiOne ishlaydimi?</b> Yo'q: narx va qoldiq Bito'dan olinadi. BiOne — Bito POS/ERP'ga qo'shimcha.\n"
      "• <b>Instagram do'kondan nimasi yaxshi?</b> Instagram'da qoldiq va narxni qo'lda yozasiz, buyurtma direct'da yo'qoladi. BiOne'da hammasi avtomatik, buyurtma to'g'ri tizimga tushadi.",
      "<b>Вопросы о BiOne</b>\n• <b>Установят ли покупатели приложение?</b> Там, где дают кешбэк, — да: скажите на кассе «покажите QR — получите бонус», и большая часть постоянных покупателей быстро установит.\n"
      "• <b>Есть доставка?</b> Сейчас есть самовывоз из филиала; планы по доставке уточнит специалист.\n• <b>Можно оплатить в приложении?</b> Это уточнит специалист.\n"
      "• <b>Конкуренты тоже будут в приложении?</b> Да, приложение объединяет много магазинов, но кешбэк в каждом отдельный — ваш бонус покупатель тратит только у вас.\n"
      "• <b>Работает ли BiOne без Bito?</b> Нет: цены и остатки берутся из Bito. BiOne — дополнение к Bito POS/ERP.\n"
      "• <b>Чем лучше магазина в Instagram?</b> В Instagram остатки и цены пишете вручную, заказы теряются в директе. В BiOne всё автоматически, заказ сразу попадает в систему.",
      "<b>Саволҳо дар бораи BiOne</b>\n• <b>Харидорони ман барномаро насб мекунанд?</b> Дар ҷое, ки кешбэк медиҳанд — ҳа: дар хазина гӯед «QR нишон диҳед, бонус гиред», қисми зиёди харидорони доимӣ зуд насб мекунанд.\n"
      "• <b>Расонидан ҳаст?</b> Ҳоло бурдан аз филиал ҳаст; нақшаи расониданро мутахассис аниқ мекунад.\n• <b>Дар барнома пардохт кардан мумкин аст?</b> Инро мутахассис аниқ мекунад.\n"
      "• <b>Мағозаҳои рақиб ҳам дар барнома мешаванд?</b> Ҳа, барнома бисёр мағозаҳоро ҷамъ мекунад, вале кешбэк дар ҳар мағоза алоҳида аст — харидор бонуси шуморо танҳо дар назди шумо истифода мебарад.\n"
      "• <b>BiOne бе Bito кор мекунад?</b> Не: нарх ва бақия аз Bito гирифта мешавад. BiOne — иловаи Bito POS/ERP.\n"
      "• <b>Аз мағозаи Instagram чӣ беҳтар аст?</b> Дар Instagram бақия ва нархро дастӣ менависед, фармоиш дар direct гум мешавад. Дар BiOne ҳама худкор, фармоиш рост ба система меояд.",
      "<b>BiOne questions</b>\n• <b>Will my shoppers install the app?</b> Where cashback is given — yes: say “show the QR, get a bonus” at the till and most regulars install it quickly.\n"
      "• <b>Is there delivery?</b> Branch pick-up is available now; a specialist will confirm delivery plans.\n• <b>Can shoppers pay in the app?</b> A specialist will confirm.\n"
      "• <b>Will competing shops be in the app too?</b> Yes, the app brings many shops together, but cashback is separate per shop — shoppers spend your bonus only with you.\n"
      "• <b>Does BiOne work without Bito?</b> No: prices and stock come from Bito. BiOne is an add-on to Bito POS/ERP.\n"
      "• <b>Why better than an Instagram shop?</b> On Instagram you type stock and prices by hand and orders get lost in DMs. In BiOne everything is automatic and orders go straight into the system.",
      more=("bione", "bione_owner")),

    E("connect", "product",
      "qanday ulanaman, qanday ulanish mumkin, ulanish tartibi, ulanish shartlari, qanday boshlayman, qanday boshlash kerak, akkaunt ochish, akkaunt qanday ochiladi, test akkaunt, demo akkaunt bering, "
      "o'zim sinab ko'raman, "
      "как подключиться, как подключить bito, условия подключения, с чего начать, как открыть аккаунт, тестовый аккаунт, дайте демо доступ, сам попробую, "
      "чӣ тавр пайваст шавам, шартҳои пайвастшавӣ, аз чӣ оғоз кунам, аккаунт кушодан, аккаунти тестӣ, "
      "how to get started, how to connect, sign up, open an account, test account, demo access",
      ("Qanday ulanaman?", "Как подключиться?", "Чӣ тавр пайваст шавам?", "How to get started"),
      "<b>Bito'ga qanday ulanasiz</b>\n1️⃣ <b>Namoyish</b> — mutaxassis dasturni onlayn yoki yuzma-yuz, aynan sizning biznesingiz misolida to'liq ko'rsatadi (30–40 daqiqa). "
      "Bo'sh test akkaunt berilmaydi: unda sizning tovaringiz va jarayoningiz bo'lmaydi.\n"
      "2️⃣ <b>Akkaunt</b> — mutaxassis ochadi va biznesingizga moslab topshiradi: tovarlar, filiallar, kassalar, xodimlar, to'lov turlari; xodimlaringizga ko'rsatib beradi.\n"
      "3️⃣ <b>Sinov</b> — real savdoda, o'z tovarlaringiz bilan ishlab ko'rasiz; sinov muddatini mutaxassis aytadi.\n"
      "4️⃣ <b>Obuna</b> — narx va to'lov shartlari bepul auditdan keyin, biznesingizga qarab aytiladi.\n👉 Boshlash uchun /start — 3 daqiqalik bepul mini-audit.",
      "<b>Как подключиться к Bito</b>\n1️⃣ <b>Демонстрация</b> — специалист полностью показывает программу онлайн или вживую, на примере именно вашего бизнеса (30–40 минут). "
      "Пустой тестовый аккаунт не выдаётся: в нём нет ваших товаров и процессов.\n"
      "2️⃣ <b>Аккаунт</b> — специалист открывает и настраивает под ваш бизнес: товары, филиалы, кассы, сотрудники, виды оплаты; показывает вашим сотрудникам.\n"
      "3️⃣ <b>Пробный период</b> — работаете в реальных продажах со своими товарами; срок назовёт специалист.\n"
      "4️⃣ <b>Подписка</b> — цена и условия оплаты озвучиваются после бесплатного аудита, под ваш бизнес.\n👉 Начать — /start, бесплатный мини-аудит на 3 минуты.",
      "<b>Чӣ тавр ба Bito пайваст мешавед</b>\n1️⃣ <b>Намоиш</b> — мутахассис барномаро онлайн ё рӯ ба рӯ, маҳз дар мисоли тиҷорати шумо пурра нишон медиҳад (30–40 дақиқа). "
      "Аккаунти холии тестӣ дода намешавад: дар он молу равандҳои шумо нестанд.\n"
      "2️⃣ <b>Аккаунт</b> — мутахассис мекушояд ва ба тиҷорати шумо мутобиқ карда месупорад: молҳо, филиалҳо, хазинаҳо, кормандон, намудҳои пардохт; ба кормандонатон нишон медиҳад.\n"
      "3️⃣ <b>Озмоиш</b> — дар савдои воқеӣ бо молҳои худ кор карда мебинед; мӯҳлатро мутахассис мегӯяд.\n"
      "4️⃣ <b>Обуна</b> — нарх ва шартҳои пардохт баъди аудити ройгон, вобаста ба тиҷорати шумо гуфта мешавад.\n👉 Барои оғоз /start — аудити хурди ройгон дар 3 дақиқа.",
      "<b>How to get started with Bito</b>\n1️⃣ <b>Demo</b> — a specialist shows the whole program online or in person, using your own business as the example (30–40 minutes). "
      "No empty test account is given: it would have none of your products or processes.\n"
      "2️⃣ <b>Account</b> — the specialist opens it and sets it up for your business: products, branches, cash desks, staff, payment types, and shows your staff how to use it.\n"
      "3️⃣ <b>Trial</b> — you work with real sales and your own products; the specialist tells you the trial length.\n"
      "4️⃣ <b>Subscription</b> — price and payment terms are given after the free audit, based on your business.\n👉 To start: /start — a free 3-minute mini-audit.",
      more=("trial_demo", "timeline", "price")),

    # ------------------------------------------------------------------ qo'shimcha sohalar (17-bo'lim; dorixona yo'q)
    E("sector_phones", "sector",
      "telefon do'koni, telefon sotaman, telefonlar do'koni, mobil telefonlar, texnika do'koni, maishiy texnika, elektronika, aksessuar, aksessuarlar, imei, "
      "магазин телефонов, продаю телефоны, бытовая техника, электроника, аксессуары, "
      "мағозаи телефон, телефон мефурӯшам, техникаи маишӣ, лавозимот, "
      "phone shop, mobile phone store, electronics store, home appliances, accessories",
      ("Telefon va texnika do'koni", "Телефоны и техника", "Телефон ва техника", "Phones and electronics"),
      "📱 <b>Telefon, texnika va aksessuar do'koni</b>\nOg'riqlar: IMEI kuzatuvi, dollar kursi, nasiya, kafolat.\n"
      "Bito: maxsus maydonlar (IMEI, kafolat muddati); ko'p valyuta — narx dollarda, sotuv mahalliy valyutada kunlik kursda; bo'lib to'lash grafigi va eslatmalar; kafolat ta'miri va shikoyatlar uchun murojaatlar.\n"
      "💬 «Har bir telefon IMEI bilan: kimga, qachon, qanchaga sotilgani. Dollar kursi o'zgarsa narx o'zi qayta hisoblanadi.»\nOdatda: 1–2 do'kon — POS; tarmoq bo'lsa — ERP.\n"
      "👉 Bepul mini-auditda (/start) aniq tavsiya beraman.",
      "📱 <b>Магазин телефонов, техники и аксессуаров</b>\nБоли: учёт IMEI, курс доллара, рассрочка, гарантия.\n"
      "Bito: свои поля (IMEI, срок гарантии); мультивалютность — цена в долларах, продажа в местной валюте по дневному курсу; график рассрочки и напоминания; обращения для гарантийного ремонта и жалоб.\n"
      "💬 «Каждый телефон с IMEI: кому, когда и за сколько продан. Изменился курс — цена пересчитывается сама.»\nОбычно: 1–2 магазина — POS; сеть — ERP.\n"
      "👉 На бесплатном мини-аудите (/start) дам точную рекомендацию.",
      "📱 <b>Мағозаи телефон, техника ва лавозимот</b>\nДардҳо: пайгирии IMEI, қурби доллар, насия, кафолат.\n"
      "Bito: майдонҳои махсус (IMEI, мӯҳлати кафолат); чандасъора — нарх бо доллар, фурӯш бо асъори маҳаллӣ аз рӯи қурби рӯз; ҷадвали насия ва ёдраскуниҳо; муроҷиатҳо барои таъмири кафолатӣ ва шикоятҳо.\n"
      "💬 «Ҳар телефон бо IMEI: ба кӣ, кай ва ба чанд фурӯхта шуд. Қурби доллар тағйир ёбад — нарх худаш аз нав ҳисоб мешавад.»\nОдатан: 1–2 мағоза — POS; шабака бошад — ERP.\n"
      "👉 Дар аудити хурди ройгон (/start) тавсияи дақиқ медиҳам.",
      "📱 <b>Phone, electronics and accessories shop</b>\nPains: IMEI tracking, the dollar rate, instalments, warranty.\n"
      "Bito: custom fields (IMEI, warranty period); multi-currency — prices in dollars, sales in local currency at the daily rate; instalment schedules and reminders; tickets for warranty repairs and complaints.\n"
      "💬 “Every phone with its IMEI: to whom, when and for how much it was sold. When the rate changes, prices are recalculated automatically.”\nUsually: 1–2 shops — POS; a chain — ERP.\n"
      "👉 In the free mini-audit (/start) I'll give an exact recommendation.",
      more=("custom_fields", "multi_currency", "installments")),

    E("sector_cosmetics", "sector",
      "kosmetika, kosmetika do'koni, parfyumeriya, atir, atirlar, "
      "косметика, магазин косметики, парфюмерия, духи, "
      "мағозаи косметика, атр, атриёт, "
      "cosmetics, cosmetics store, perfume, perfumery, beauty products",
      ("Kosmetika va parfyumeriya", "Косметика и парфюмерия", "Косметика ва атриёт", "Cosmetics and perfume"),
      "💄 <b>Kosmetika va parfyumeriya</b>\nBito: keshbek va xaridorlar ilovasi BiOne — doimiy xaridor bonus yig'adi va qaytib keladi; mijoz bazasi va SMS (tug'ilgan kun tabrigi, aksiyalar); "
      "atributlar (hajm, ton, rang); narx og'ishi nazorati — sotuvchi belgilangan narxdan farqli sotsa, ko'rasiz.\n"
      "💬 «Doimiy xaridorlaringiz bonus yig'adi va qaytib keladi; tug'ilgan kuniga avtomatik tabrik ketadi.»\n👉 Bepul mini-auditda (/start) aniq tavsiya beraman.",
      "💄 <b>Косметика и парфюмерия</b>\nBito: кешбэк и приложение для покупателей BiOne — постоянный клиент копит бонус и возвращается; база клиентов и SMS (поздравление с днём рождения, акции); "
      "атрибуты (объём, тон, цвет); контроль отклонения цены — видно, если продавец продал не по установленной цене.\n"
      "💬 «Постоянные покупатели копят бонусы и возвращаются; в день рождения уходит автоматическое поздравление.»\n👉 На бесплатном мини-аудите (/start) дам точную рекомендацию.",
      "💄 <b>Косметика ва атриёт</b>\nBito: кешбэк ва барномаи харидорон BiOne — харидори доимӣ бонус ҷамъ мекунад ва бармегардад; пойгоҳи муштариён ва SMS (табрики зодрӯз, аксияҳо); "
      "атрибутҳо (ҳаҷм, тон, ранг); назорати каҷравии нарх — агар фурӯшанда на бо нархи муқарраршуда фурӯшад, мебинед.\n"
      "💬 «Харидорони доимӣ бонус ҷамъ мекунанд ва бармегарданд; дар зодрӯзашон табрики худкор меравад.»\n👉 Дар аудити хурди ройгон (/start) тавсияи дақиқ медиҳам.",
      "💄 <b>Cosmetics and perfume</b>\nBito: cashback and the BiOne shopper app — regulars earn bonuses and come back; customer base and SMS (birthday greetings, promotions); "
      "attributes (volume, shade, colour); price-deviation control — you see when a seller sells off the set price.\n"
      "💬 “Your regulars collect bonuses and come back; birthday greetings go out automatically.”\n👉 In the free mini-audit (/start) I'll give an exact recommendation.",
      more=("bione", "h_cashback", "m_marketing")),

    E("sector_online", "sector",
      "onlayn do'kon, internet do'kon, internet magazin, marketpleys sotuvchisi, marketpleysda sotaman, onlayn savdo, instagramda sotaman, telegramda sotaman, "
      "интернет магазин, онлайн магазин, продаю на маркетплейсе, онлайн торговля, продаю в инстаграм, "
      "мағозаи онлайн, фурӯши онлайн, дар instagram мефурӯшам, "
      "online store, online shop, marketplace seller, sell on instagram, e-commerce",
      ("Onlayn do'kon / marketpleys", "Онлайн-магазин / маркетплейс", "Мағозаи онлайн", "Online store / marketplace"),
      "🛍 <b>Onlayn do'kon va marketpleys sotuvchisi</b>\nOg'riqlar: buyurtmalar Telegram, Instagram va daftarda tarqalib yo'qoladi, qoldiq noaniq — «bor» deb sotiladi, tovar esa yo'q.\n"
      "Bito: buyurtma holatlari (yangi → tasdiqlandi → yig'ilmoqda → yo'lda → yetkazildi), real vaqtdagi ombor qoldig'i, mijozlar uchun Telegram-bot (katalog, buyurtma, balans), "
      "xaridorlar ilovasi BiOne, ochiq API orqali sayt bilan ulanish.\nOdatda: ERP + BiOne.\n👉 Bepul mini-auditda (/start) aniq tavsiya beraman.",
      "🛍 <b>Онлайн-магазин и продавец на маркетплейсе</b>\nБоли: заказы разбросаны по Telegram, Instagram и тетради и теряются, остатки неточные — продают «в наличии», а товара нет.\n"
      "Bito: статусы заказов (новый → подтверждён → собирается → в пути → доставлен), остатки склада в реальном времени, Telegram-бот для клиентов (каталог, заказ, баланс), "
      "приложение для покупателей BiOne, связь с сайтом через открытый API.\nОбычно: ERP + BiOne.\n👉 На бесплатном мини-аудите (/start) дам точную рекомендацию.",
      "🛍 <b>Мағозаи онлайн ва фурӯшандаи маркетплейс</b>\nДардҳо: фармоишҳо дар Telegram, Instagram ва дафтар пароканда ва гум мешаванд, бақия нодуруст — «ҳаст» гуфта мефурӯшанд, вале мол нест.\n"
      "Bito: ҳолатҳои фармоиш (нав → тасдиқ → ҷамъоварӣ → дар роҳ → расонида шуд), бақияи анбор дар вақти воқеӣ, боти Telegram барои муштариён (каталог, фармоиш, тавозун), "
      "барномаи харидорон BiOne, пайваст бо сайт тавассути API-и кушода.\nОдатан: ERP + BiOne.\n👉 Дар аудити хурди ройгон (/start) тавсияи дақиқ медиҳам.",
      "🛍 <b>Online store and marketplace seller</b>\nPains: orders are scattered across Telegram, Instagram and notebooks and get lost; stock is inaccurate — items are sold as “in stock” when they aren't.\n"
      "Bito: order statuses (new → confirmed → picking → on the way → delivered), real-time warehouse stock, a Telegram bot for customers (catalogue, orders, balance), "
      "the BiOne shopper app, website connection through the open API.\nUsually: ERP + BiOne.\n👉 In the free mini-audit (/start) I'll give an exact recommendation.",
      more=("sales_orders", "tg_bots", "bione")),
]
