"""Funksiyalar tafsiloti, qo'shimcha muammolar, e'tirozlar va lug'at («Bito analizi» hujjati, 4–16, 18, 20, 23-bo'limlar).

NARX YO'Q (auditdan keyin mutaxassis aytadi). Pul misollari summasiz, foizda. [TEKSHIRING] joylari — «mutaxassis aniqlaydi».
"""
from __future__ import annotations

from .core import E

ENTRIES = [
    # ------------------------------------------------------------------ katalog va ombor
    E("catalog", "module",
      "katalog, tovar katalogi, tovar kartasi, tovar qo'shish, tovar kiritish, kategoriyalar, kategoriya, o'lchov birligi, o'lchov birliklari, kilolab sotish, metrlab sotish, qadoq, qadoq turi, "
      "quti, blok, sku, artikul, teg, teglar, tovar rasmi, "
      "каталог, карточка товара, добавить товар, категории, единицы измерения, продажа на вес, упаковка, коробка, артикул, теги, фото товара, "
      "каталоги мол, корти мол, илова кардани мол, категорияҳо, воҳиди ченак, бастабандӣ, қуттӣ, "
      "catalogue, catalog, product card, add products, categories, units of measure, sell by weight, packaging, sku, tags, product photos",
      ("Tovar katalogi", "Каталог товаров", "Каталоги мол", "Product catalogue"),
      "<b>Tovar katalogi</b>\nKatalog — butun tizim poydevori: tovar bir marta to'g'ri kiritilsa, kassa, ombor, xarid, ishlab chiqarish va hisobotlar shu ma'lumotdan ishlaydi. "
      "Oddiy do'kondan 20 000+ pozitsiyali ulgurji bazagacha mos.\n"
      "• <b>Tovar kartasi:</b> nomi, kategoriya, bir nechta shtrix-kod, SKU (artikul), o'lchov birligi, bir nechta narx turi, tannarx, rasm, soliq, minimal qoldiq, maxsus maydonlar. Dublikat bo'lmaydi — qoldiq doim to'g'ri.\n"
      "• <b>Kategoriyalar</b> daraxt ko'rinishida — qaysi bo'lim foyda keltirayotgani hisobotda.\n"
      "• <b>O'lchov birliklari:</b> dona, kg, litr, metr, m² va o'zingiznikilar; kasr miqdorda sotish (0,75 kg).\n"
      "• <b>Qadoq:</b> 1 quti = 24 dona — kirim qutida, sotuv donada, tizim o'zi hisoblaydi.\n"
      "• <b>Teglar va ommaviy amallar</b> (Excel import/eksport, holatni o'zgartirish); o'chirilganlar arxivdan tiklanadi.\n👉 Hozirgi Excel ro'yxatingizni tizimga yuklab beramiz.",
      "<b>Каталог товаров</b>\nКаталог — фундамент всей системы: товар, правильно введённый один раз, используется в кассе, складе, закупках, производстве и отчётах. "
      "Подходит от небольшого магазина до оптовой базы на 20 000+ позиций.\n"
      "• <b>Карточка товара:</b> название, категория, несколько штрихкодов, SKU (артикул), единица измерения, несколько видов цен, себестоимость, фото, налог, минимальный остаток, свои поля. Дублей нет — остатки всегда верны.\n"
      "• <b>Категории</b> деревом — в отчёте видно, какой отдел приносит прибыль.\n"
      "• <b>Единицы:</b> штука, кг, литр, метр, м² и свои; продажа дробного количества (0,75 кг).\n"
      "• <b>Упаковка:</b> 1 коробка = 24 шт. — приход в коробках, продажа поштучно, система считает сама.\n"
      "• <b>Теги и массовые действия</b> (импорт/экспорт Excel, смена статуса); удалённое восстанавливается из архива.\n👉 Ваш текущий список из Excel загрузим в систему.",
      "<b>Каталоги мол</b>\nКаталог — асоси тамоми система: моле, ки як бор дуруст ворид шуд, дар хазина, анбор, харид, истеҳсолот ва ҳисоботҳо истифода мешавад. "
      "Аз мағозаи хурд то пойгоҳи яклухт бо 20 000+ мавқеъ мувофиқ аст.\n"
      "• <b>Корти мол:</b> ном, категория, якчанд штрих-код, SKU (артикул), воҳиди ченак, якчанд намуди нарх, арзиши аслӣ, акс, андоз, бақияи ҳадди ақал, майдонҳои махсус. Такрор намешавад — бақия ҳамеша дуруст.\n"
      "• <b>Категорияҳо</b> ба шакли дарахт — дар ҳисобот маълум аст, ки кадом шӯъба фоида меорад.\n"
      "• <b>Воҳидҳо:</b> дона, кг, литр, метр, м² ва аз худатон; фурӯши миқдори касрӣ (0,75 кг).\n"
      "• <b>Бастабандӣ:</b> 1 қуттӣ = 24 дона — воридот бо қуттӣ, фурӯш бо дона, система худаш ҳисоб мекунад.\n"
      "• <b>Тегҳо ва амалҳои оммавӣ</b> (воридоту содироти Excel, тағйири ҳолат); нестшудаҳо аз бойгонӣ барқарор мешаванд.\n👉 Рӯйхати ҳозираи Excel-и шуморо ба система бор мекунем.",
      "<b>Product catalogue</b>\nThe catalogue is the foundation: a product entered correctly once is used by the till, warehouse, purchasing, production and reports. "
      "It fits anything from a small shop to a wholesale base with 20 000+ items.\n"
      "• <b>Product card:</b> name, category, several barcodes, SKU, unit, several price types, cost, photo, tax, minimum stock, custom fields. No duplicates — stock is always right.\n"
      "• <b>Categories</b> as a tree — reports show which department makes money.\n"
      "• <b>Units:</b> piece, kg, litre, metre, m² and your own; fractional sales (0.75 kg).\n"
      "• <b>Packaging:</b> 1 box = 24 pcs — receive in boxes, sell by the piece, the system converts.\n"
      "• <b>Tags and bulk actions</b> (Excel import/export, status changes); deleted items can be restored from the archive.\n👉 We load your current Excel list into the system.",
      more=("variants", "custom_fields", "migration")),

    E("variants", "module",
      "o'lcham, o'lchamlar, rang, ranglar, razmer, variant, variantlar, atribut, atributlar, o'lcham va rang, krossovka o'lchami, "
      "размер, размеры, цвет, варианты товара, атрибуты, размерная сетка, "
      "андоза, ранг, вариантҳо, атрибутҳо, "
      "size, sizes, colour, color, variants, attributes",
      ("O'lcham, rang, variantlar", "Размеры, цвета, варианты", "Андоза, ранг, вариант", "Sizes, colours, variants"),
      "<b>O'lcham, rang va boshqa variantlar</b>\nTovarga atributlar qo'shiladi: o'lcham (S, M, L, 42, 43), rang, material, xotira hajmi va hokazo. Har bir variantning o'z qoldig'i va shtrix-kodi bo'lishi mumkin.\n"
      "Muammo: «42-o'lcham qora krossovka qolganmi?» — sotuvchi omborga yuguradi.\n"
      "Bito'da har bir o'lcham va rang alohida hisoblanadi: qaysi o'lcham tez sotilib, qaysi biri qolib ketayotgani ko'rinadi — keyingi xaridni shunga qarab qilasiz. Kerak bo'lsa boshqa filialdan ko'chirasiz.",
      "<b>Размеры, цвета и другие варианты</b>\nК товару добавляются атрибуты: размер (S, M, L, 42, 43), цвет, материал, объём памяти и т. д. У каждого варианта может быть свой остаток и штрихкод.\n"
      "Проблема: «остались чёрные кроссовки 42-го размера?» — продавец бежит на склад.\n"
      "В Bito каждый размер и цвет учитывается отдельно: видно, какой размер уходит быстро, а какой залёживается, — следующую закупку делаете по цифрам. При необходимости переместите из другого филиала.",
      "<b>Андоза, ранг ва вариантҳои дигар</b>\nБа мол атрибутҳо илова мешаванд: андоза (S, M, L, 42, 43), ранг, мавод, ҳаҷми хотира ва ғайра. Ҳар вариант метавонад бақия ва штрих-коди худро дошта бошад.\n"
      "Мушкилот: «кроссовкаи сиёҳи андозаи 42 мондааст?» — фурӯшанда ба анбор медавад.\n"
      "Дар Bito ҳар андоза ва ранг алоҳида ҳисоб мешавад: маълум аст, ки кадом андоза зуд фурӯхта мешавад ва кадомаш мемонад — хариди навбатиро аз рӯи рақам мекунед. Лозим бошад, аз филиали дигар интиқол медиҳед.",
      "<b>Sizes, colours and other variants</b>\nProducts get attributes: size (S, M, L, 42, 43), colour, material, memory size and so on. Each variant can have its own stock and barcode.\n"
      "Problem: “Are black size-42 sneakers left?” — the seller runs to the stockroom.\n"
      "In Bito every size and colour is tracked separately: you see which sizes sell fast and which sit, and buy next time by the numbers. If needed, transfer from another branch.",
      more=("catalog", "sector_clothing", "h_transfer")),

    E("custom_fields", "module",
      "maxsus maydon, maxsus maydonlar, qo'shimcha maydon, o'z maydonim, imei kuzatuvi, kafolat, kafolat muddati, kafolat taloni, custom field, o'z shablonim, nakladnoy shabloni, "
      "свои поля, дополнительные поля, произвольные поля, гарантия, гарантийный талон, свой шаблон накладной, "
      "майдони махсус, майдони иловагӣ, кафолат, шаблони худ, "
      "custom fields, extra fields, imei tracking, warranty, own document template",
      ("Maxsus maydonlar va shablonlar", "Свои поля и шаблоны", "Майдонҳои махсус ва шаблон", "Custom fields and templates"),
      "<b>Maxsus maydonlar va o'z hujjat shabloningiz</b>\n• Tovar, mijoz yoki savdoga o'zingizga kerakli maydon qo'shasiz: IMEI, kafolat muddati, ishlab chiqaruvchi mamlakat, avtomobil modeli, shartnoma raqami va hokazo. "
      "Tayyor dasturlarda bunga joy bo'lmagani uchun odamlar yana Excel'ga qaytadi — Bito'da shart emas.\n"
      "• Savdo hujjatini o'z Excel shabloningizda chop etasiz: nakladnoy, shartnoma, kafolat taloni — logotip, rekvizitlar va ustunlar o'zingiz xohlagandek.\n"
      "• Ro'yxat va hisobotlar Excel'ga eksport qilinadi.",
      "<b>Свои поля и собственные шаблоны документов</b>\n• К товару, клиенту или продаже добавляете нужные поля: IMEI, срок гарантии, страна производства, модель авто, номер договора и т. д. "
      "В готовых программах для этого нет места, и люди возвращаются в Excel — в Bito это не нужно.\n"
      "• Документ продажи печатаете по своему Excel-шаблону: накладная, договор, гарантийный талон — логотип, реквизиты и колонки как вам нужно.\n"
      "• Списки и отчёты выгружаются в Excel.",
      "<b>Майдонҳои махсус ва шаблони ҳуҷҷати худ</b>\n• Ба мол, муштарӣ ё савдо майдони лозимиро илова мекунед: IMEI, мӯҳлати кафолат, кишвари истеҳсол, модели мошин, рақами шартнома ва ғайра. "
      "Дар барномаҳои тайёр барои ин ҷой нест ва одамон боз ба Excel бармегарданд — дар Bito лозим нест.\n"
      "• Ҳуҷҷати фурӯшро бо шаблони Excel-и худ чоп мекунед: борхат, шартнома, талони кафолат — логотип, реквизитҳо ва сутунҳо тавре ки мехоҳед.\n"
      "• Рӯйхатҳо ва ҳисоботҳо ба Excel содир мешаванд.",
      "<b>Custom fields and your own document templates</b>\n• Add the fields you need to products, customers or sales: IMEI, warranty period, country of origin, car model, contract number and so on. "
      "Ready-made programs have no room for this, so people go back to Excel — not needed in Bito.\n"
      "• Print sales documents with your own Excel template: waybill, contract, warranty card — logo, details and columns as you like.\n"
      "• Lists and reports export to Excel.",
      more=("catalog", "export", "sector_phones")),

    E("min_stock", "module",
      "minimal qoldiq, minimal qoldiq ogohlantirishi, уведомление о минимальном остатке, минимальный остаток, "
      "minimal qoldiq, eng yaxshi tovar tugab qoladi, tovar tugab qoladi, tovar tugab qolyapti, tugashidan oldin ogohlantirish, erta ogohlantirish, tovar tugasa xabar, qoldiq kamaysa xabar, "
      "nima olish kerak, qancha olish kerak, "
      "минимальный остаток, товар заканчивается, ходовой товар заканчивается, низкий остаток, что заказать, сколько закупать, "
      "бақияи ҳадди ақал, мол тамом мешавад, огоҳӣ пеш аз тамом шудан, чӣ харидан лозим, "
      "minimum stock, out of stock, low stock alert, running out of stock, what to reorder",
      ("Tovar tugab qolmasin", "Чтобы товар не кончался", "Мол тамом нашавад", "Low-stock alerts"),
      "<b>Eng yaxshi tovar tugab qolmasin</b>\nMuammo: eng ko'p sotiladigan tovar tugaydi va bir hafta yo'q turadi — mijoz raqobatchiga ketadi.\nBito'da:\n"
      "• Har bir tovar uchun minimal qoldiq belgilanadi; qoldiq tushganda tizim oldindan ogohlantiradi.\n"
      "• ABC tahlil qaysi tovarlar asosiy daromadni berishini ko'rsatadi — A tovarni hech qachon tugatmaysiz.\n"
      "• Sotilmagan tovarlar hisoboti va ishlab chiqarish uchun «ishlatish tavsiya etiladigan» materiallar bilan birga xaridni ko'r-ko'rona emas, raqam bilan qilasiz: tez sotiladiganini ko'proq, turib qoladiganini kamroq.",
      "<b>Чтобы ходовой товар не заканчивался</b>\nПроблема: самый продаваемый товар заканчивается и неделю отсутствует — клиент уходит к конкуренту.\nВ Bito:\n"
      "• Для каждого товара задаётся минимальный остаток; когда остаток падает, система заранее предупреждает.\n"
      "• ABC-анализ показывает, какие товары дают основной доход, — товар группы A никогда не закончится.\n"
      "• Вместе с отчётом о непроданных товарах и «рекомендуемыми к использованию» материалами для производства закупаете не вслепую, а по цифрам: ходовое больше, залежавшееся меньше.",
      "<b>Моли беҳтарин тамом нашавад</b>\nМушкилот: моли аз ҳама бештар фурӯхташаванда тамом мешавад ва як ҳафта нест — муштарӣ ба рақиб меравад.\nДар Bito:\n"
      "• Барои ҳар мол бақияи ҳадди ақал муайян мешавад; вақте бақия кам шавад, система пешакӣ огоҳ мекунад.\n"
      "• Таҳлили ABC нишон медиҳад, ки кадом молҳо даромади асосиро медиҳанд — моли A ҳеҷ гоҳ тамом намешавад.\n"
      "• Ҳамроҳи ҳисоботи молҳои нофурӯхта ва маводи «барои истифода тавсияшаванда» барои истеҳсолот харидро на кӯр-кӯрона, балки бо рақам мекунед: зудфурӯшро бештар, мондагиро камтар.",
      "<b>Never run out of best-sellers</b>\nProblem: the best-selling item runs out and is missing for a week — customers go to a competitor.\nIn Bito:\n"
      "• Set a minimum stock for each product; when stock drops, the system warns you in advance.\n"
      "• ABC analysis shows which products bring the main income — you never run out of A items.\n"
      "• Together with the unsold-goods report and “recommended to use” materials for production, you buy by the numbers, not blindly: more of what sells fast, less of what sits.",
      more=("unsold", "m_analytics", "m_warehouse")),

    E("unsold", "module",
      "sotilmagan tovarlar hisoboti, sotilmagan tovarlar, sotilmayotgan tovarlar, отчёт непроданных товаров, непроданные товары, "
      "sotilmagan tovarlar, sotilmayotgan tovar, turib qolgan tovar, omborda turib qolgan tovar, pul qotib qolgan, qotib qolgan pul, sotilmaydigan tovar, "
      "непроданные товары, залежавшийся товар, неликвид, деньги заморожены в товаре, товар лежит на складе, "
      "молҳои нофурӯхта, моли мондагӣ, пул дар мол қатъ шудааст, "
      "unsold goods, dead stock, slow-moving stock, money stuck in stock",
      ("Turib qolgan tovar", "Залежавшийся товар", "Моли мондагӣ", "Dead stock"),
      "<b>Omborda turib qolgan tovar</b>\nMuammo: yillab turgan tovarga muomaladagi pul qotib qolgan, oy oxirida esa kassada pul yo'q.\nBito'da:\n"
      "• «Sotilmagan tovarlar» hisoboti — belgilangan davrda bir marta ham sotilmagan pozitsiyalar.\n"
      "• «Narx bo'yicha qoldiq» — omborda hozir qancha pul turibdi (tannarxda va sotuv narxida).\n• ABC tahlil — C guruhidagi tovarlarga pul qotirmaysiz.\n"
      "💬 «Uch oydan beri sotilmayotgan tovarlaringizni ko'rasiz — aksiya qilib pulga aylantirasiz.»",
      "<b>Залежавшийся товар на складе</b>\nПроблема: в товаре, который лежит годами, заморожены оборотные деньги, а в конце месяца в кассе пусто.\nВ Bito:\n"
      "• Отчёт «Непроданные товары» — позиции, которые за период не продались ни разу.\n"
      "• «Остатки по цене» — сколько денег сейчас лежит на складе (по себестоимости и по цене продажи).\n• ABC-анализ — не замораживаете деньги в товарах группы C.\n"
      "💬 «Увидите товары, которые не продаются три месяца, — сделаете акцию и превратите их в деньги.»",
      "<b>Моли дар анбор мондагӣ</b>\nМушкилот: дар моле, ки солҳо меистад, пули гардон қатъ шудааст, дар охири моҳ бошад дар хазина пул нест.\nДар Bito:\n"
      "• Ҳисоботи «Молҳои нофурӯхта» — мавқеъҳое, ки дар давраи муайян як бор ҳам фурӯхта нашудаанд.\n"
      "• «Бақия аз рӯи нарх» — ҳоло дар анбор чӣ қадар пул ҳаст (бо арзиши аслӣ ва нархи фурӯш).\n• Таҳлили ABC — пулро дар молҳои гурӯҳи C қатъ намекунед.\n"
      "💬 «Молҳоеро, ки се моҳ фурӯхта намешаванд, мебинед — аксия карда, ба пул табдил медиҳед.»",
      "<b>Dead stock in the warehouse</b>\nProblem: working capital is frozen in goods that sit for years, and at month-end the till is empty.\nIn Bito:\n"
      "• The “Unsold goods” report — items that did not sell once in a period.\n"
      "• “Stock by price” — how much money sits in the warehouse now (at cost and at selling price).\n• ABC analysis — you stop freezing money in C items.\n"
      "💬 “You'll see what hasn't sold for three months — run a promotion and turn it into cash.”",
      more=("min_stock", "p_cashflow", "m_analytics")),

    E("landed_cost", "module",
      "qo'shimcha xarajatni tannarxga, xarajatni tannarxga qo'shish, доп расходы в себестоимость, дополнительные расходы в себестоимость, "
      "haqiqiy tannarx, tannarxga qo'shish, qo'shimcha xarajatlar, yo'l haqi, transport xarajati, bojxona, bojxona xarajati, yuk tushirish, partiya tannarxi, "
      "реальная себестоимость, доставка в себестоимость, таможня, транспортные расходы, накладные расходы на закупку, "
      "арзиши аслии воқеӣ, хароҷоти иловагӣ, гумрук, хароҷоти нақлиёт, "
      "landed cost, real cost price, extra costs, customs, freight cost",
      ("Haqiqiy tannarx", "Реальная себестоимость", "Арзиши аслии воқеӣ", "Real (landed) cost"),
      "<b>Haqiqiy tannarx: yo'l haqi va bojxona bilan</b>\nMuammo: tovar 20% ustama bilan sotiladi va «20% foyda» deb o'ylanadi. Yo'l haqi va bojxona qo'shilgach haqiqiy foyda atigi 4% bo'lib chiqishi mumkin.\n"
      "Bito'da transport, bojxona, yuk tushirish, sertifikatlash kabi xarajatlar kirimga biriktiriladi va tovarlar tannarxiga taqsimlanadi. "
      "Har bir kirim o'z tannarxi bilan keladi — har bir sotuvning haqiqiy foydasi hisoblanadi.\n💬 «Qaysi tovar sizni aslida zararga sotayotganini birinchi marta ko'rasiz.»",
      "<b>Реальная себестоимость: с доставкой и таможней</b>\nПроблема: товар продают с наценкой 20% и думают, что прибыль 20%. С доставкой и таможней реальная прибыль может оказаться всего 4%.\n"
      "В Bito транспорт, таможня, разгрузка, сертификация привязываются к приходу и распределяются на себестоимость товаров. "
      "Каждый приход идёт со своей себестоимостью — считается реальная прибыль каждой продажи.\n💬 «Впервые увидите, какой товар вы на самом деле продаёте в убыток.»",
      "<b>Арзиши аслии воқеӣ: бо роҳкиро ва гумрук</b>\nМушкилот: мол бо иловапулии 20% фурӯхта мешавад ва гумон мекунанд, ки фоида 20% аст. Бо роҳкиро ва гумрук фоидаи воқеӣ метавонад ҳамагӣ 4% бошад.\n"
      "Дар Bito хароҷоти нақлиёт, гумрук, борфарорӣ, сертификатсия ба воридот замима ва ба арзиши аслии молҳо тақсим мешаванд. "
      "Ҳар воридот бо арзиши аслии худ меояд — фоидаи воқеии ҳар фурӯш ҳисоб мешавад.\n💬 «Бори аввал мебинед, ки кадом молро дар асл бо зиён мефурӯшед.»",
      "<b>Real cost: with freight and customs</b>\nProblem: goods are sold with a 20% markup and the owner thinks profit is 20%. With freight and customs the real profit can be just 4%.\n"
      "In Bito freight, customs, unloading and certification costs are attached to the receipt and spread over product costs. "
      "Each receipt carries its own cost, so the real profit of every sale is calculated.\n💬 “For the first time you'll see which products you actually sell at a loss.”",
      more=("p_profit", "m_purchasing", "p_suppliers")),

    # ------------------------------------------------------------------ sotuv, to'lov, kassa
    E("sales_orders", "module",
      "sotuv buyurtmasi, buyurtma holatlari, buyurtmalar yo'qoladi, buyurtma yo'qolyapti, telegramda buyurtma yo'qoladi, mijozlar telegramda yozadi, zakaz, zakazlar, hisob-faktura, invoys, "
      "ochiq murojaatlar, kafolat ta'miri, "
      "заказ на продажу, статусы заказов, заказы теряются, клиенты пишут в телеграм, счёт-фактура, инвойс, гарантийный ремонт, обращения клиентов, "
      "фармоиши фурӯш, ҳолати фармоиш, фармоишҳо гум мешаванд, суратҳисоб, "
      "sales order, order statuses, orders get lost, customers order in telegram, invoice, warranty repair",
      ("Buyurtmalar va hujjatlar", "Заказы и документы", "Фармоишҳо ва ҳуҷҷатҳо", "Orders and documents"),
      "<b>Buyurtmalar bitta zanjirda</b>\nKassadan tashqari barcha sotuvlar — ulgurji, buyurtma asosida, onlayn, Telegram orqali — bitta zanjirda: buyurtma → tasdiq → yig'ish → jo'natish → to'lov.\n"
      "• Sotuv buyurtmasi: tovarlar, narx turi, chegirma, yetkazish sanasi, mas'ul xodim; holatlarni o'zingiz sozlaysiz, bir nechtasini birdan o'zgartirasiz. Qabul qilinganda savdoga aylanadi va ombordan tovar chiqadi.\n"
      "• Hisob-faktura (invoys) holati kuzatiladi; nasiyadagi boshlang'ich to'lov savdoga bog'lanadi.\n"
      "• Mijozlar Telegram-bot orqali o'zi buyurtma beradi va balansini ko'radi — buyurtma to'g'ri Bito'ga tushadi.\n"
      "• Ochiq murojaatlar: shikoyat, kafolat ta'miri yoki savol yopilguncha kuzatiladi.\n"
      "💬 «Menejer kasal bo'lsa ham, uning buyurtmalari ro'yxatda — qaysi biri kechikkani va kim javobgarligi darhol ko'rinadi.»",
      "<b>Заказы в одной цепочке</b>\nВсе продажи помимо кассы — опт, под заказ, онлайн, через Telegram — идут одной цепочкой: заказ → подтверждение → сборка → отгрузка → оплата.\n"
      "• Заказ на продажу: товары, тип цены, скидка, дата доставки, ответственный; статусы настраиваете сами и меняете сразу у нескольких. После принятия заказ становится продажей, товар уходит со склада.\n"
      "• Счёт-фактура (инвойс) отслеживается по статусу; первый взнос по рассрочке привязывается к продаже.\n"
      "• Клиенты сами заказывают через Telegram-бот и видят свой баланс — заказ сразу попадает в Bito.\n"
      "• Обращения: жалоба, гарантийный ремонт или вопрос отслеживаются до закрытия.\n"
      "💬 «Даже если менеджер заболел, его заказы в списке — сразу видно, какой опаздывает и кто отвечает.»",
      "<b>Фармоишҳо дар як занҷир</b>\nҲамаи фурӯшҳо ғайр аз хазина — яклухт, бо фармоиш, онлайн, тавассути Telegram — дар як занҷир: фармоиш → тасдиқ → ҷамъоварӣ → ирсол → пардохт.\n"
      "• Фармоиши фурӯш: молҳо, намуди нарх, тахфиф, санаи расонидан, корманди масъул; ҳолатҳоро худатон танзим мекунед ва якбора барои якчандто иваз мекунед. Баъди қабул ба савдо табдил меёбад ва мол аз анбор мебарояд.\n"
      "• Ҳолати суратҳисоб (инвойс) пайгирӣ мешавад; пардохти аввали насия ба савдо пайваст мешавад.\n"
      "• Муштариён тавассути боти Telegram худашон фармоиш медиҳанд ва тавозуни худро мебинанд — фармоиш рост ба Bito меояд.\n"
      "• Муроҷиатҳо: шикоят, таъмири кафолатӣ ё савол то пӯшида шудан пайгирӣ мешавад.\n"
      "💬 «Ҳатто агар менеҷер бемор шавад, фармоишҳояш дар рӯйхат ҳастанд — дарҳол маълум аст, ки кадомаш дер мемонад ва кӣ ҷавобгар аст.»",
      "<b>Orders in one chain</b>\nAll sales beyond the till — wholesale, made-to-order, online, via Telegram — follow one chain: order → confirmation → picking → shipping → payment.\n"
      "• Sales order: products, price type, discount, delivery date, responsible person; you define the statuses and change several at once. Once accepted it becomes a sale and stock leaves the warehouse.\n"
      "• Invoices are tracked by status; an instalment down payment is linked to the sale.\n"
      "• Customers order through a Telegram bot themselves and see their balance — orders land straight in Bito.\n"
      "• Tickets: complaints, warranty repairs or questions are tracked until closed.\n"
      "💬 “Even if a manager is off sick, their orders are in the list — you instantly see which one is late and who is responsible.”",
      more=("tg_bots", "m_crm", "sector_online")),

    E("mediator", "module",
      "vositachi, vositachilar, usta ulushi, ustalar ulushi, ustaga foiz, usta olib kelgan mijoz, dizayner ulushi, agent ulushi, ustalar bilan tortishuv, "
      "посредник, посредники, процент мастеру, мастер привёл клиента, доля дизайнера, агентское вознаграждение, "
      "миёнарав, ҳиссаи усто, фоиз ба усто, "
      "intermediary, referral partner, craftsman commission, designer commission, agent commission",
      ("Usta va vositachilar ulushi", "Доля мастеров и посредников", "Ҳиссаи устоҳо ва миёнаравҳо", "Intermediary commissions"),
      "<b>Usta, dizayner va agentlar ulushi</b>\nMuammo: qaysi usta qancha mijoz olib kelgani noaniq — ulush bo'yicha tortishuv va ishonchsizlik.\n"
      "Bito'da savdoga vositachi biriktiriladi (mijozni olib kelgan usta, dizayner yoki agent). «Vositachilar bo'yicha sotuvlar» hisoboti ularga to'lanadigan ulushni aniq hisoblashga asos bo'ladi; agentlar uchun alohida hisobotlar ham bor.\n"
      "💬 «Qurilish mollari yoki mebel sotasizmi? Qaysi usta sizga qancha mijoz olib kelganini bilasiz va ulushini tortishuvsiz to'laysiz.»",
      "<b>Доля мастеров, дизайнеров и агентов</b>\nПроблема: непонятно, какой мастер сколько клиентов привёл, — споры о доле и недоверие.\n"
      "В Bito к продаже привязывается посредник (мастер, дизайнер или агент, который привёл клиента). Отчёт «Продажи по посредникам» — основа для точного расчёта их доли; для агентов есть отдельные отчёты.\n"
      "💬 «Продаёте стройматериалы или мебель? Будете знать, сколько клиентов привёл каждый мастер, и платить долю без споров.»",
      "<b>Ҳиссаи устоҳо, дизайнерҳо ва агентҳо</b>\nМушкилот: маълум нест, ки кадом усто чанд муштарӣ овардааст — баҳс дар бораи ҳисса ва нобоварӣ.\n"
      "Дар Bito ба савдо миёнарав замима мешавад (усто, дизайнер ё агенте, ки муштариро овард). Ҳисоботи «Фурӯш аз рӯи миёнаравҳо» асоси ҳисоби дақиқи ҳиссаи онҳост; барои агентҳо ҳисоботҳои алоҳида ҳам ҳаст.\n"
      "💬 «Масолеҳи сохтмонӣ ё мебел мефурӯшед? Медонед, ки ҳар усто чанд муштарӣ овард ва ҳиссаашро бе баҳс медиҳед.»",
      "<b>Commissions for craftsmen, designers and agents</b>\nProblem: nobody knows which craftsman brought how many customers — disputes over commissions and mistrust.\n"
      "In Bito an intermediary is attached to the sale (the craftsman, designer or agent who brought the customer). The “Sales by intermediary” report is the basis for paying their share precisely; agents have their own reports too.\n"
      "💬 “Selling building materials or furniture? You'll know how many customers each craftsman brought and pay their share without disputes.”",
      more=("sector_construction", "p_agents", "reports")),

    E("payments", "module",
      "to'lov turlari, to'lov usullari, karta bilan to'lov, naqd va karta, aralash to'lov, bir chekda ikki to'lov, bank o'tkazmasi, terminal, qancha naqd qancha karta, "
      "виды оплаты, способы оплаты, оплата картой, наличные и карта, смешанная оплата, банковский перевод, терминал, "
      "намудҳои пардохт, пардохт бо корт, нақд ва корт, "
      "payment types, payment methods, card payment, cash and card, split payment, bank transfer",
      ("To'lov turlari", "Виды оплаты", "Намудҳои пардохт", "Payment methods"),
      "<b>To'lov turlari va usullari</b>\nNaqd, bank kartasi, mobil to'lov, bank o'tkazmasi, qarzga (nasiya), keshbek bilan to'lov va boshqalar alohida to'lov usuli sifatida sozlanadi. "
      "Har bir usul o'z pul hisobiga (kassa, karta, bank) tushadi; bitta chekni bir nechta usul bilan yopish mumkin (naqd + karta + qarz); keraksiz usul o'chirib qo'yiladi.\n"
      "Muammo: kun oxirida «qancha naqd, qancha kartaga tushdi?» degan savolga javob yo'q, terminal hisoboti daftar bilan mos kelmaydi.\n"
      "💬 «Har kuni naqd va har bir to'lov usuli alohida ko'rinadi — bankka tushgan summa bilan solishtirish bir necha daqiqa.»\n"
      "Tojikistondagi to'lov tizimlari bilan ulanishni mutaxassis tasdiqlaydi.",
      "<b>Виды и способы оплаты</b>\nНаличные, банковская карта, мобильная оплата, банковский перевод, в долг (рассрочка), оплата кешбэком и другие настраиваются как отдельные способы. "
      "Каждый способ попадает на свой денежный счёт (касса, карта, банк); один чек можно закрыть несколькими способами (наличные + карта + долг); ненужные отключаются.\n"
      "Проблема: в конце дня нет ответа «сколько наличными, сколько на карту?», отчёт терминала не сходится с тетрадью.\n"
      "💬 «Каждый день наличные и каждый способ оплаты видны отдельно — сверка с поступлением в банк за несколько минут.»\n"
      "Подключение платёжных систем Таджикистана подтвердит специалист.",
      "<b>Намудҳо ва усулҳои пардохт</b>\nНақд, корти бонкӣ, пардохти мобилӣ, интиқоли бонкӣ, ба қарз (насия), пардохт бо кешбэк ва ғайра ҳамчун усулҳои алоҳида танзим мешаванд. "
      "Ҳар усул ба ҳисоби пулии худ (хазина, корт, бонк) меояд; як чекро бо якчанд усул пӯшидан мумкин аст (нақд + корт + қарз); усули нолозим хомӯш карда мешавад.\n"
      "Мушкилот: дар охири рӯз ба саволи «чӣ қадар нақд, чӣ қадар ба корт омад?» ҷавоб нест, ҳисоботи терминал бо дафтар мувофиқ намеояд.\n"
      "💬 «Ҳар рӯз нақд ва ҳар усули пардохт алоҳида намоён аст — муқоиса бо маблағи ба бонк омада чанд дақиқа.»\n"
      "Пайвастшавӣ бо низомҳои пардохти Тоҷикистонро мутахассис тасдиқ мекунад.",
      "<b>Payment types and methods</b>\nCash, bank card, mobile payment, bank transfer, on credit (instalments), cashback and others are set up as separate methods. "
      "Each method goes to its own money account (till, card, bank); one receipt can be closed with several methods (cash + card + debt); unused methods are switched off.\n"
      "Problem: at day's end nobody can say “how much cash, how much by card?”, and the terminal report doesn't match the notebook.\n"
      "💬 “Every day cash and each payment method are shown separately — reconciling with the bank takes minutes.”\n"
      "A specialist will confirm connections to payment systems in Tajikistan.",
      more=("m_pos", "m_finance", "p_cashier")),

    E("cashdesks", "module",
      "smena, smena ochish, smena yopish, smenani yopish, smena ochish va yopish, kassa smenasi, smena hisoboti, do'konda bo'limlar, seksiya, seksiyalar, "
      "смена, открытие смены, закрытие смены, открытие и закрытие смены, кассовая смена, секции, отделы в магазине, кушодани смена, пӯшидани смена, "
      "nechta kassa, kassalar soni, kassa soni cheklanganmi, qo'shimcha kassa, ikkinchi kassa, bir nechta kassa, savdo zali, seksiya, seksiyalar, "
      "сколько касс, количество касс, ограничение касс, дополнительная касса, несколько касс, секции, торговые залы, "
      "чанд хазина, шумораи хазинаҳо, хазинаи иловагӣ, якчанд хазина, "
      "how many cash desks, number of tills, extra till, multiple cash registers, sections",
      ("Nechta kassa bo'ladi?", "Сколько может быть касс?", "Чанд хазина мумкин?", "How many tills?"),
      "<b>Kassalar va savdo zallari</b>\nBito'da kassalar soni cheklanmagan. Har bir kassa o'z filialiga va omboriga bog'lanadi, katta do'konda seksiyalar (bo'limlar) ajratiladi. "
      "Har bir kassada smena ochiladi: kim ochdi, qachon, boshlang'ich qoldiq; yopilganda kutilgan summa to'lov turlari bo'yicha ko'rsatiladi va farq qayd etiladi.\n"
      "Narx tuzilmasini bepul auditdan keyin mutaxassis aytadi.",
      "<b>Кассы и торговые залы</b>\nВ Bito количество касс не ограничено. Каждая касса привязана к своему филиалу и складу, в большом магазине выделяются секции (отделы). "
      "На каждой кассе открывается смена: кто открыл, когда, начальный остаток; при закрытии показывается ожидаемая сумма по видам оплаты и фиксируется разница.\n"
      "Структуру цены специалист назовёт после бесплатного аудита.",
      "<b>Хазинаҳо ва толорҳои савдо</b>\nДар Bito шумораи хазинаҳо маҳдуд нест. Ҳар хазина ба филиал ва анбори худ пайваст аст, дар мағозаи калон қисматҳо (шӯъбаҳо) ҷудо карда мешаванд. "
      "Дар ҳар хазина смена кушода мешавад: кӣ кушод, кай, бақияи ибтидоӣ; ҳангоми пӯшидан маблағи интизоршаванда аз рӯи намудҳои пардохт нишон дода мешавад ва фарқ сабт мегардад.\n"
      "Сохтори нархро мутахассис баъди аудити ройгон мегӯяд.",
      "<b>Cash desks and sales floors</b>\nBito has no limit on the number of cash desks. Each desk is linked to its branch and warehouse, and large stores can be split into sections. "
      "Every desk opens a shift: who opened it, when, the opening float; at closing the expected amount is shown by payment type and any difference is recorded.\n"
      "A specialist will explain the pricing structure after the free audit.",
      more=("m_pos", "p_cashier", "payments")),

    # ------------------------------------------------------------------ mijozlar, CRM, xodimlar
    E("health_score", "module",
      "health score, mijoz sog'lig'i, kimga nasiya berish xavfsiz, ishonchli mijoz, ketayotgan mijoz, mijoz ketib qolyapti, qarz limiti, nasiya limiti, kim nasiya bera oladi, "
      "хелс скор, здоровье клиента, кому безопасно давать в долг, надёжный клиент, лимит долга, кто может давать в долг, "
      "саломатии муштарӣ, ба кӣ насия додан бехатар аст, ҳадди қарз, "
      "customer health score, who is safe to give credit, credit limit, churning customers",
      ("Mijoz «sog'lig'i» (health score)", "«Здоровье» клиента", "«Саломатии» муштарӣ", "Customer health score"),
      "<b>Mijoz «sog'lig'i» va nasiya xavfi</b>\nTizim mijozlarni xarid chastotasi, summasi va to'lov intizomi bo'yicha baholaydi: faol, susayyapti, ketish arafasida. "
      "Savdo bo'yicha ham health score ko'rinadi; ABC/XYZ tahlil eng qimmatli va muntazam mijozlarni ajratadi.\n"
      "• Kim nasiya bera olishi xodim huquqlari orqali cheklanadi, mijoz kategoriyasiga shartlar belgilanadi.\n• Mijozga qarz limiti qo'yish imkoniyatini mutaxassis aniqlaydi.\n"
      "💬 «Qaysi mijozga yana nasiya berish xavfsiz, qaysi biriga yo'q — taxmin emas, raqam aytadi. Ketayotgan mijozni oldindan ko'rib, ushlab qolasiz.»",
      "<b>«Здоровье» клиента и риск по долгам</b>\nСистема оценивает клиентов по частоте и сумме покупок и платёжной дисциплине: активный, слабеет, на грани ухода. "
      "Health score виден и по продажам; ABC/XYZ-анализ выделяет самых ценных и постоянных клиентов.\n"
      "• Кто может отпускать в долг — ограничивается правами сотрудника, для категории клиента задаются условия.\n• Возможность лимита долга для клиента уточнит специалист.\n"
      "💬 «Кому снова безопасно дать в долг, а кому нет — скажет не догадка, а цифра. Уходящего клиента увидите заранее и удержите.»",
      "<b>«Саломатии» муштарӣ ва хавфи насия</b>\nСистема муштариёнро аз рӯи басомад ва маблағи харид ва интизоми пардохт баҳо медиҳад: фаъол, суст шуда истодааст, дар арафаи рафтан. "
      "Health score аз рӯи савдо ҳам намоён аст; таҳлили ABC/XYZ муштариёни арзишманд ва доимиро ҷудо мекунад.\n"
      "• Кӣ насия дода метавонад — бо ҳуқуқҳои корманд маҳдуд мешавад, барои категорияи муштарӣ шартҳо муқаррар мешаванд.\n• Имконияти ҳадди қарз барои муштариро мутахассис аниқ мекунад.\n"
      "💬 «Ба кӣ боз насия додан бехатар аст ва ба кӣ не — на гумон, балки рақам мегӯяд. Муштарии рафтаниро пешакӣ дида, нигоҳ медоред.»",
      "<b>Customer health score and credit risk</b>\nThe system rates customers by purchase frequency, amount and payment discipline: active, cooling, about to leave. "
      "Health score is also shown per sale; ABC/XYZ analysis highlights your most valuable and regular customers.\n"
      "• Who may sell on credit is limited by staff permissions, and conditions are set per customer category.\n• A specialist will confirm per-customer credit limits.\n"
      "💬 “Who is safe to give credit again and who is not — a number tells you, not a guess. You spot leaving customers early and keep them.”",
      more=("p_debts", "installments", "m_analytics")),

    E("lead_sources", "module",
      "reklama ishlayaptimi, reklama samarasi, reklama natijasi, mijoz qayerdan keldi, lid manbalari, lid manbai, instagram reklama, reklamaga pul ketyapti, "
      "работает ли реклама, эффективность рекламы, откуда пришёл клиент, источники лидов, "
      "реклама кор мекунад, самараи реклама, муштарӣ аз куҷо омад, манбаъҳои лид, "
      "is advertising working, ad effectiveness, lead sources, where customers come from",
      ("Reklama ishlayaptimi?", "Работает ли реклама?", "Реклама кор мекунад?", "Is advertising working?"),
      "<b>Reklama ishlayaptimi?</b>\nMuammo: reklamaga pul ketadi, lekin qaysi kanal mijoz olib kelayotgani noma'lum.\n"
      "Bito'da har bir mijoz qayerdan kelgani yoziladi (Instagram, Telegram, tavsiya, ko'chadan, reklama) va sotuvlar manba bo'yicha tahlil qilinadi. "
      "Sayt va reklama uchun lid-formalar — ariza to'g'ri Bito'ga lid bo'lib tushadi va savdo voronkasida kuzatiladi.\n"
      "💬 «Instagram reklamasiga sarflaganingiz qancha mijoz va qancha savdo olib kelganini aniq ko'rasiz.»",
      "<b>Работает ли реклама?</b>\nПроблема: деньги на рекламу уходят, но неизвестно, какой канал приводит клиентов.\n"
      "В Bito у каждого клиента записан источник (Instagram, Telegram, рекомендация, с улицы, реклама), и продажи анализируются по источникам. "
      "Лид-формы для сайта и рекламы — заявка сразу попадает в Bito как лид и ведётся по воронке продаж.\n"
      "💬 «Точно увидите, сколько клиентов и продаж принесли деньги, вложенные в рекламу в Instagram.»",
      "<b>Реклама кор мекунад?</b>\nМушкилот: ба реклама пул меравад, вале маълум нест, ки кадом канал муштарӣ меорад.\n"
      "Дар Bito манбаи ҳар муштарӣ навишта мешавад (Instagram, Telegram, тавсия, аз кӯча, реклама) ва фурӯш аз рӯи манбаъ таҳлил мешавад. "
      "Лид-формаҳо барои сайт ва реклама — дархост рост ба Bito ҳамчун лид меояд ва дар воронкаи фурӯш пайгирӣ мешавад.\n"
      "💬 «Дақиқ мебинед, ки пули ба рекламаи Instagram сарфшуда чанд муштарӣ ва чӣ қадар фурӯш овард.»",
      "<b>Is advertising working?</b>\nProblem: money goes into ads, but nobody knows which channel brings customers.\n"
      "In Bito each customer's source is recorded (Instagram, Telegram, referral, walk-in, ads) and sales are analysed by source. "
      "Lead forms for your website and ads drop applications straight into Bito as leads, tracked through the sales pipeline.\n"
      "💬 “You'll see exactly how many customers and sales your Instagram ad spend brought.”",
      more=("h_leadform", "m_crm", "p_leads")),

    E("tasks", "module",
      "vazifalar, vazifa qo'yish, xodimga vazifa, topshiriq, topshiriqlar, kanban, eslatma qo'yish, qo'ng'iroq rejasi, "
      "задачи, поставить задачу, задача сотруднику, поручения, канбан, "
      "вазифаҳо, вазифа гузоштан, супориш, "
      "tasks, assign a task, kanban, to-do for staff",
      ("Vazifalar", "Задачи", "Вазифаҳо", "Tasks"),
      "<b>Xodimlarga vazifalar</b>\nXodimga vazifa qo'yiladi: qo'ng'iroq, uchrashuv, yetkazib berish, qarz undirish. Vazifa turi, muddati va mas'uli belgilanadi; "
      "kanban taxtada bosqichdan bosqichga suriladi, bajarilgani belgilanadi. To'lov muddati yaqinlashganda tizim ham xodimga vazifa qo'yadi.\n"
      "💬 «Kim nima qilishi kerakligi va qilmagani ko'rinadi — og'zaki topshiriqlar yo'qolmaydi.»",
      "<b>Задачи сотрудникам</b>\nСотруднику ставится задача: звонок, встреча, доставка, взыскание долга. Указываются тип, срок и ответственный; "
      "на канбан-доске задача двигается по этапам и отмечается выполненной. Когда подходит срок оплаты, система тоже ставит задачу сотруднику.\n"
      "💬 «Видно, кто что должен сделать и что не сделал, — устные поручения не теряются.»",
      "<b>Вазифаҳо ба кормандон</b>\nБа корманд вазифа гузошта мешавад: занг, вохӯрӣ, расонидан, ситонидани қарз. Намуд, мӯҳлат ва масъул муайян мешаванд; "
      "дар тахтаи канбан вазифа аз марҳила ба марҳила мегузарад ва иҷрошуда қайд мешавад. Вақте мӯҳлати пардохт наздик шавад, система ҳам ба корманд вазифа мегузорад.\n"
      "💬 «Маълум аст, ки кӣ чӣ бояд кунад ва чиро накард — супоришҳои шифоҳӣ гум намешаванд.»",
      "<b>Tasks for staff</b>\nAssign tasks to staff: calls, meetings, deliveries, debt collection. Set the type, deadline and owner; "
      "tasks move across a kanban board and are marked done. When a payment date approaches, the system also creates a task for the employee.\n"
      "💬 “You see who must do what and what wasn't done — verbal instructions don't get lost.”",
      more=("m_crm", "p_staff", "h_kpi")),

    E("multi_entity", "module",
      "boshqa firmaga tovar o'tkazish, firmalar orasida ko'chirish, firmalararo ko'chirish, tashkilotlararo ko'chirish, boshqa firmamizga, "
      "перемещение между юрлицами, перемещение между организациями, между нашими юрлицами, интиқол байни ширкатҳо, "
      "bir nechta firma, ikki firma, ikkita firma, bir nechta yuridik shaxs, ko'p yuridik shaxs, mchj va yatt, firmalar orasida, "
      "несколько юрлиц, две фирмы, несколько фирм, между юрлицами, ооо и ип, "
      "якчанд шахси ҳуқуқӣ, ду ширкат, якчанд ширкат, "
      "multiple legal entities, two companies, several companies, between legal entities",
      ("Bir nechta firma", "Несколько юрлиц", "Якчанд ширкат", "Several legal entities"),
      "<b>Bir nechta firma (yuridik shaxs)</b>\nBir egada bir nechta firma bo'lsa, har biri alohida hisobda yuritiladi, rahbar esa umumiy rasmni bitta joyda ko'radi. "
      "Firmalar orasida tovar ko'chirish alohida hujjat bilan — holatlari va qabul qilish tasdig'i bilan.\n"
      "💬 «Ikki firmangiz orasidagi tovar almashinuvi ham hujjatli — buxgalteriyada chalkashlik bo'lmaydi.»",
      "<b>Несколько фирм (юрлиц)</b>\nЕсли у владельца несколько фирм, каждая ведётся отдельным учётом, а руководитель видит общую картину в одном месте. "
      "Перемещение товара между фирмами — отдельным документом со статусами и подтверждением приёмки.\n"
      "💬 «Обмен товаром между вашими фирмами тоже документирован — путаницы в бухгалтерии не будет.»",
      "<b>Якчанд ширкат (шахси ҳуқуқӣ)</b>\nАгар соҳиб якчанд ширкат дошта бошад, ҳар кадом алоҳида ҳисоб мешавад, роҳбар бошад манзараи умумиро дар як ҷо мебинад. "
      "Интиқоли мол байни ширкатҳо бо ҳуҷҷати алоҳида — бо ҳолатҳо ва тасдиқи қабул.\n"
      "💬 «Мубодилаи мол байни ширкатҳои шумо ҳам ҳуҷҷатдор аст — дар баҳисобгирӣ печидагӣ намешавад.»",
      "<b>Several companies (legal entities)</b>\nIf one owner has several companies, each keeps separate books while the owner sees the overall picture in one place. "
      "Moving goods between companies uses a separate document with statuses and receipt confirmation.\n"
      "💬 “Goods exchanged between your companies are documented too — no confusion in the accounts.”",
      more=("m_finance", "h_transfer", "p_branches")),

    E("audit_log", "module",
      "kim nima o'zgartirdi, kim nima o'zgartirganini, кто что изменил, видно кто что изменил, кӣ чӣ тағйир дод, "
      "amallar tarixi, kim o'chirdi, chekni kim o'chirdi, chek o'chirildi, kassir chekni o'chira oladimi, kim o'zgartirdi, narxni kim o'zgartirdi, o'chirilgan yozuvlar, "
      "история действий, кто удалил чек, кассир может удалить чек, кто изменил цену, журнал действий, архив удалённых, "
      "таърихи амалҳо, чекро кӣ нест кард, кӣ тағйир дод, "
      "action history, audit log, who deleted the receipt, who changed the price",
      ("Amallar tarixi", "История действий", "Таърихи амалҳо", "Action history"),
      "<b>Amallar tarixi: kim, qachon, nima qildi</b>\nKim qaysi hujjatni yaratgani, o'zgartirgani yoki bekor qilgani saqlanadi; o'chirilgan tovar, mijoz yoki buyurtma arxivda ko'rinadi va tiklanadi.\n"
      "• Kassir chekni faqat siz ruxsat bersangiz o'chira oladi — rollar va huquqlar orqali.\n"
      "• Kassir tannarx va foydani ko'rmaydi; ombor mudiri kirim qiladi, lekin tannarxni ko'rmaydi; xodim faqat o'z filiali va omboriga cheklanadi.\n"
      "💬 «Chek o'chirildimi, narx o'zgardimi — kim qilgani yozilgan.»",
      "<b>История действий: кто, когда и что сделал</b>\nСохраняется, кто создал, изменил или отменил документ; удалённые товары, клиенты и заказы видны в архиве и восстанавливаются.\n"
      "• Кассир может удалить чек, только если вы разрешили, — через роли и права.\n"
      "• Кассир не видит себестоимость и прибыль; кладовщик делает приход, но не видит себестоимость; сотрудник ограничен своим филиалом и складом.\n"
      "💬 «Удалили чек или изменили цену — записано, кто это сделал.»",
      "<b>Таърихи амалҳо: кӣ, кай ва чӣ кард</b>\nНигоҳ дошта мешавад, ки кӣ ҳуҷҷатро сохт, тағйир дод ё бекор кард; мол, муштарӣ ё фармоиши нестшуда дар бойгонӣ намоён аст ва барқарор мешавад.\n"
      "• Хазинадор чекро танҳо бо иҷозати шумо нест карда метавонад — тавассути нақшҳо ва ҳуқуқҳо.\n"
      "• Хазинадор арзиши аслӣ ва фоидаро намебинад; анбордор воридот мекунад, вале арзиши аслиро намебинад; корманд бо филиал ва анбори худ маҳдуд аст.\n"
      "💬 «Чек нест шуд ё нарх тағйир ёфт — навишта шудааст, ки кӣ кард.»",
      "<b>Action history: who did what and when</b>\nBito records who created, changed or cancelled each document; deleted products, customers and orders stay in an archive and can be restored.\n"
      "• A cashier can delete a receipt only if you allow it — via roles and permissions.\n"
      "• Cashiers don't see cost or profit; the storekeeper receives goods without seeing cost; staff are limited to their own branch and warehouse.\n"
      "💬 “A receipt deleted or a price changed — it's recorded who did it.”",
      more=("m_staff", "p_theft", "security")),

    E("salary", "module",
      "oylik, oylik hisoblash, ish haqi, maosh, zarplata, ishbay haq, ishbay, sotuvdan foiz, xodimlar reytingi, "
      "зарплата, расчёт зарплаты, оклад, процент с продаж, сдельная оплата, рейтинг сотрудников, "
      "маош, ҳисоби маош, музди меҳнат, фоиз аз фурӯш, "
      "salary, payroll, wages, sales commission, piece rate, staff ranking",
      ("Oylik hisoblash", "Расчёт зарплаты", "Ҳисоби маош", "Payroll"),
      "<b>Oylik va xodimlar reytingi</b>\nOylik belgilangan oklad, sotuvdan foiz va KPI asosida hisoblanadi — tizimga kirmaydigan xodimlar (yuk tashuvchi, farrosh) uchun ham. "
      "Ishlab chiqarishda brigada qancha chiqargani ko'rinadi — ishbay haqni shu asosda hisoblaysiz. Hisobotlarda eng yaxshi sotuvchilar (TOP) va xodim bo'yicha sotuvlar.\n"
      "💬 «Sotuvchiga 'yaxshi ishla' demaysiz — aniq reja berasiz va bonusni raqam bilan to'laysiz.»",
      "<b>Зарплата и рейтинг сотрудников</b>\nЗарплата считается из оклада, процента с продаж и KPI — в том числе для сотрудников, которые не работают в системе (грузчик, уборщица). "
      "На производстве видно, сколько выпустила бригада, — сдельную оплату считаете по факту. В отчётах — лучшие продавцы (ТОП) и продажи по сотрудникам.\n"
      "💬 «Не говорите продавцу „работай лучше“ — дайте точный план и платите бонус по цифрам.»",
      "<b>Маош ва рейтинги кормандон</b>\nМаош аз маоши асосӣ, фоиз аз фурӯш ва KPI ҳисоб мешавад — ҳатто барои кормандоне, ки ба система ворид намешаванд (боркаш, фаррош). "
      "Дар истеҳсолот маълум аст, ки бригада чӣ қадар баровард — музди порчагиро аз рӯи он ҳисоб мекунед. Дар ҳисоботҳо беҳтарин фурӯшандагон (ТОП) ва фурӯш аз рӯи кормандон.\n"
      "💬 «Ба фурӯшанда „хуб кор кун“ нагӯед — нақшаи дақиқ диҳед ва бонусро бо рақам пардозед.»",
      "<b>Payroll and staff ranking</b>\nSalaries are calculated from base pay, sales commission and KPIs — including staff who don't use the system (loaders, cleaners). "
      "In production you see how much each team produced and pay piece rates on that basis. Reports show top sellers and sales per employee.\n"
      "💬 “Don't tell a seller ‘work harder’ — give a clear target and pay the bonus by the numbers.”",
      more=("h_kpi", "m_staff", "p_staff")),

    E("updates", "about",
      "yangilanish, yangilanishlar, yangilanishlar pullikmi, obnovleniye, server kerakmi, server sotib olish, dastur o'rnatish kerakmi, kompyuter buzilsa, kompyuter o'g'irlansa, "
      "ma'lumot yo'qolmaydimi, kompaniya yopilsa, "
      "обновления, обновления платные, нужен ли сервер, если компьютер сломается, данные не пропадут, если компания закроется, "
      "навсозӣ, навсозиҳо пулакӣ, сервер лозим аст, агар компютер вайрон шавад, "
      "updates, are updates paid, do i need a server, if my computer breaks, what if the company closes",
      ("Yangilanish va server", "Обновления и сервер", "Навсозӣ ва сервер", "Updates and servers"),
      "<b>Yangilanishlar, server va ma'lumot xavfsizligi</b>\n• Bito bulutda ishlaydi: server sotib olish va dastur o'rnatish shart emas, kompyuter buzilsa yoki o'g'irlansa ham baza joyida.\n"
      "• Yangilanishlar avtomatik va bepul — 1C'dagidek alohida «obnovleniye» pulini to'lamaysiz.\n"
      "• O'chirilgan yozuvlar arxivdan tiklanadi; ma'lumotlaringizni istalgan vaqtda Excel'ga eksport qilasiz.\n"
      "• Bito bir necha yildan beri ishlaydi, undan 2 000 dan ortiq kompaniya foydalanadi.\nZaxira nusxa va serverlar joylashuvi tafsilotini mutaxassis aytadi.",
      "<b>Обновления, сервер и сохранность данных</b>\n• Bito работает в облаке: не нужно покупать сервер и устанавливать программу, база цела, даже если компьютер сломался или его украли.\n"
      "• Обновления автоматические и бесплатные — не платите отдельно за «обновление», как в 1С.\n"
      "• Удалённые записи восстанавливаются из архива; данные можно в любой момент выгрузить в Excel.\n"
      "• Bito работает уже несколько лет, им пользуются более 2 000 компаний.\nДетали резервного копирования и размещения серверов сообщит специалист.",
      "<b>Навсозиҳо, сервер ва ҳифзи маълумот</b>\n• Bito дар абр кор мекунад: харидани сервер ва насби барнома лозим нест, ҳатто агар компютер вайрон ё дуздида шавад, пойгоҳ дар ҷояш аст.\n"
      "• Навсозиҳо худкор ва ройгонанд — мисли 1C барои «навсозӣ» алоҳида пул намедиҳед.\n"
      "• Сабтҳои нестшуда аз бойгонӣ барқарор мешаванд; маълумотро ҳар вақт ба Excel содир карда метавонед.\n"
      "• Bito чанд сол боз кор мекунад, зиёда аз 2 000 ширкат аз он истифода мебаранд.\nТафсилоти нусхаи эҳтиётӣ ва ҷойгиршавии серверҳоро мутахассис мегӯяд.",
      "<b>Updates, servers and data safety</b>\n• Bito runs in the cloud: no server to buy and nothing to install; the database is safe even if a computer breaks or is stolen.\n"
      "• Updates are automatic and free — no separate “update” fees as with 1C.\n"
      "• Deleted records can be restored from the archive; you can export your data to Excel at any time.\n"
      "• Bito has been running for several years and is used by more than 2 000 companies.\nA specialist will share details on backups and server locations.",
      more=("security", "export", "o_trust")),

    # ------------------------------------------------------------------ qo'shimcha muammolar (18-bo'lim)
    E("p_queue", "problem",
      "navbat, navbat to'planadi, kassada navbat, kassa sekin, kassir sekin ishlaydi, tez kassa, xaridorlar kutib qoladi, "
      "очередь, очередь на кассе, касса медленная, быстрая касса, покупатели ждут, "
      "навбат дар хазина, хазина суст, хазинаи зуд, "
      "queue, long queue at checkout, checkout queue, fast checkout",
      ("Navbat va sekin kassa", "Очереди и медленная касса", "Навбат ва хазинаи суст", "Queues and slow checkout"),
      "<b>Navbat to'planadi, kassa sekin</b>\nMuammo: daftarga yozish sekin, navbat to'planadi, kassir xato qiladi, kechqurun daftar va kassadagi pul to'g'ri kelmaydi.\nBito'da:\n"
      "• Tez kassa: tovar shtrix-kod skaneri, nomi/SKU bo'yicha qidiruv yoki kategoriya tugmalari bilan qo'shiladi, narxni dastur o'zi qo'yadi.\n"
      "• Bir chekda bir nechta to'lov turi (naqd + karta + qarz).\n• Kassalar soni cheklanmagan — tig'iz soatda yana kassa ochasiz; telefon ham kassa bo'ladi.\n"
      "• BiOne: xaridor buyurtmani oldindan beradi, sotuvchi yig'ib qo'yadi.\n"
      "💬 «Kassir skaner qiladi — dastur narxni o'zi qo'yadi. Kun oxirida kassadagi pul dasturdagi bilan bir xil bo'ladi.»",
      "<b>Очереди и медленная касса</b>\nПроблема: запись в тетрадь медленная, копится очередь, кассир ошибается, вечером тетрадь и деньги в кассе не сходятся.\nВ Bito:\n"
      "• Быстрая касса: товар добавляется сканером штрихкода, поиском по названию/SKU или кнопками категорий, цену ставит программа.\n"
      "• В одном чеке несколько видов оплаты (наличные + карта + долг).\n• Касс сколько угодно — в час пик открываете ещё одну; телефон тоже становится кассой.\n"
      "• BiOne: покупатель заказывает заранее, продавец собирает.\n"
      "💬 «Кассир сканирует — программа сама ставит цену. В конце дня деньги в кассе совпадают с программой.»",
      "<b>Навбат ҷамъ мешавад, хазина суст</b>\nМушкилот: навиштан дар дафтар суст аст, навбат ҷамъ мешавад, хазинадор хато мекунад, бегоҳ дафтар ва пули хазина мувофиқ намеояд.\nДар Bito:\n"
      "• Хазинаи зуд: мол бо сканери штрих-код, ҷустуҷӯ аз рӯи ном/SKU ё тугмаҳои категория илова мешавад, нархро барнома худаш мегузорад.\n"
      "• Дар як чек якчанд намуди пардохт (нақд + корт + қарз).\n• Шумораи хазинаҳо маҳдуд нест — дар соати серодам боз як хазина мекушоед; телефон ҳам хазина мешавад.\n"
      "• BiOne: харидор фармоишро пешакӣ медиҳад, фурӯшанда ҷамъ мекунад.\n"
      "💬 «Хазинадор скан мекунад — барнома нархро худаш мегузорад. Дар охири рӯз пули хазина бо барнома якхела мешавад.»",
      "<b>Queues and a slow checkout</b>\nProblem: writing in a notebook is slow, queues build up, cashiers make mistakes, and in the evening the notebook and the cash don't match.\nIn Bito:\n"
      "• Fast checkout: items are added by barcode scanner, name/SKU search or category buttons, and the program sets the price.\n"
      "• Several payment types on one receipt (cash + card + debt).\n• Unlimited cash desks — open another at rush hour; a phone can be a till too.\n"
      "• BiOne: shoppers order ahead and the seller picks the order.\n"
      "💬 “The cashier scans — the program sets the price. At day's end the cash matches the program.”",
      more=("m_pos", "cashdesks", "bione")),

    E("p_deadlines", "problem",
      "buyurtma muddati buziladi, buyurtmalar kechikadi, muddatlar buziladi, mijozga muddat ayta olmayman, buyurtma qachon tayyor bo'lishini bilmayman, "
      "срываются сроки заказов, заказы задерживаются, не могу назвать срок клиенту, "
      "мӯҳлати фармоиш вайрон мешавад, фармоишҳо дер мешаванд, "
      "order deadlines are missed, orders are late, can't tell the customer a due date",
      ("Buyurtma muddatlari buziladi", "Срываются сроки заказов", "Мӯҳлати фармоишҳо вайрон", "Missed order deadlines"),
      "<b>Buyurtma muddatlari buziladi</b>\nMuammo: mijozga aytilgan muddat o'tadi, norozilik, ba'zan avansni qaytarishga to'g'ri keladi.\n"
      "Bito ERP'da mijoz buyurtmasi asosida ishlab chiqarish buyurtmasi ochiladi va vazifalarga bo'linadi: kesish → yig'ish → qadoqlash kabi bosqichlar, "
      "har birining mas'ul guruhi va holati (yangi, jarayonda, tugadi). Sotuv buyurtmalari ham holat bilan kuzatiladi — qaysi biri kechikayotgani darhol ko'rinadi.\n"
      "💬 «Mijoz oshxona mebeli buyurtma qildi — buyurtma sexga tushadi, har bir bosqich qachon tugagani ko'rinadi, mijozga aniq muddat aytasiz.»",
      "<b>Срываются сроки заказов</b>\nПроблема: обещанный клиенту срок проходит, недовольство, иногда приходится возвращать аванс.\n"
      "В Bito ERP по заказу клиента открывается заказ на производство и делится на задачи: этапы вроде раскроя → сборки → упаковки, "
      "у каждого ответственная группа и статус (новый, в работе, готово). Заказы на продажу тоже отслеживаются по статусам — сразу видно, какой опаздывает.\n"
      "💬 «Клиент заказал кухонную мебель — заказ уходит в цех, видно, когда закончился каждый этап, и вы называете клиенту точный срок.»",
      "<b>Мӯҳлати фармоишҳо вайрон мешавад</b>\nМушкилот: мӯҳлате, ки ба муштарӣ гуфта шуд, мегузарад, норозигӣ, баъзан пешпардохтро баргардондан лозим меояд.\n"
      "Дар Bito ERP аз рӯи фармоиши муштарӣ фармоиши истеҳсолот кушода мешавад ва ба вазифаҳо тақсим мегардад: марҳилаҳо мисли буриш → ҷамъкунӣ → бастабандӣ, "
      "ҳар кадом гурӯҳи масъул ва ҳолат дорад (нав, дар раванд, тайёр). Фармоишҳои фурӯш ҳам бо ҳолат пайгирӣ мешаванд — дарҳол маълум аст, ки кадомаш дер мемонад.\n"
      "💬 «Муштарӣ мебели ошхона фармоиш дод — фармоиш ба сех меравад, маълум аст, ки ҳар марҳила кай тамом шуд ва ба муштарӣ мӯҳлати дақиқ мегӯед.»",
      "<b>Missed order deadlines</b>\nProblem: the date promised to the customer passes, they're unhappy, sometimes the deposit has to be returned.\n"
      "In Bito ERP a customer order opens a production order split into tasks: steps such as cutting → assembly → packing, "
      "each with a responsible team and a status (new, in progress, done). Sales orders are tracked by status too — you instantly see which one is late.\n"
      "💬 “A customer orders a kitchen set — the order goes to the workshop, you see when each step finishes and give the customer an exact date.”",
      more=("m_production", "p_planning", "sales_orders")),

    # ------------------------------------------------------------------ e'tirozlar (20-bo'lim; narxsiz)
    E("o_trust", "objection",
      "ma'lumotlarim boshqalarga ketmaydimi, soliqqa ko'rinadimi, ma'lumotim soliqqa ketadimi, ishonsa bo'ladimi, ishonchli kompaniyami, avval sinab ko'rganmiz ishlamadi, "
      "oldin boshqa dastur ishlamadi, ishlatayotganlarni ko'rmoqchiman, "
      "данные не уйдут другим, видно ли налоговой, можно ли доверять, уже пробовали не получилось, хочу увидеть ваших клиентов, "
      "маълумотам ба дигарон намеравад, ба андоз намоён мешавад, боварӣ кардан мумкин, пештар озмудем нашуд, "
      "is my data shared, will the tax office see, can i trust you, tried before and it failed, want to see your clients",
      ("Ishonch va xavf savollari", "Доверие и риски", "Эътимод ва хавф", "Trust and risk"),
      "<b>Ishonch va xavf bo'yicha savollar</b>\n• <b>Ma'lumotlarim boshqalarga ketmaydimi?</b> Ma'lumotlar faqat sizning akkauntingizda, faqat siz ruxsat bergan xodimlar ko'radi; "
      "har bir kirish va amal tarixda yoziladi. Rasmiy siyosat tafsilotini mutaxassis aytadi.\n"
      "• <b>Kompaniya yopilib qolsa-chi?</b> Ma'lumotlaringizni istalgan vaqtda Excel'ga eksport qilasiz. Bito'dan 2 000 dan ortiq kompaniya foydalanadi.\n"
      "• <b>Avval sinab ko'rganmiz, ishlamadi.</b> Ko'pincha muammo dasturda emas, joriy qilishda: tovarlar noto'g'ri kiritilgan, xodimlar o'rgatilmagan. "
      "Bito'da akkauntni mutaxassis biznesingizga moslab topshiradi va boshida yoningizda bo'ladi.\n"
      "• <b>Ishlatayotganlarni ko'rmoqchiman.</b> Sohangizdagi mijoz bilan tanishuvni (uning roziligi bilan) mutaxassis tashkil qilishi mumkin.",
      "<b>Вопросы доверия и рисков</b>\n• <b>Не уйдут ли мои данные другим?</b> Данные только в вашем аккаунте, их видят только сотрудники, которым вы разрешили; "
      "каждый вход и действие записываются в историю. Детали официальной политики сообщит специалист.\n"
      "• <b>А если компания закроется?</b> Данные можно в любой момент выгрузить в Excel. Bito пользуются более 2 000 компаний.\n"
      "• <b>Мы уже пробовали — не получилось.</b> Чаще проблема не в программе, а во внедрении: товары внесены неправильно, сотрудники не обучены. "
      "В Bito аккаунт настраивает специалист под ваш бизнес и сопровождает на старте.\n"
      "• <b>Хочу увидеть, кто уже пользуется.</b> Специалист может организовать знакомство с клиентом из вашей сферы (с его согласия).",
      "<b>Саволҳои эътимод ва хавф</b>\n• <b>Маълумотам ба дигарон намеравад?</b> Маълумот танҳо дар аккаунти шумост, онро танҳо кормандоне мебинанд, ки шумо иҷозат додаед; "
      "ҳар воридшавӣ ва амал дар таърих навишта мешавад. Тафсилоти сиёсати расмиро мутахассис мегӯяд.\n"
      "• <b>Агар ширкат баста шавад?</b> Маълумотро ҳар вақт ба Excel содир карда метавонед. Аз Bito зиёда аз 2 000 ширкат истифода мебаранд.\n"
      "• <b>Мо пештар озмудем — нашуд.</b> Аксаран мушкил на дар барнома, балки дар ҷорӣ намудан аст: молҳо нодуруст ворид шудаанд, кормандон омӯзонида нашудаанд. "
      "Дар Bito аккаунтро мутахассис ба тиҷорати шумо мутобиқ мекунад ва дар оғоз ҳамроҳӣ мекунад.\n"
      "• <b>Мехоҳам истифодабарандагонро бинам.</b> Мутахассис метавонад шиносоӣ бо муштарии соҳаи шуморо (бо розигии ӯ) ташкил кунад.",
      "<b>Trust and risk questions</b>\n• <b>Will my data go to others?</b> Data stays in your account and only staff you allow can see it; "
      "every login and action is logged. A specialist will share the official policy details.\n"
      "• <b>What if the company closes?</b> You can export your data to Excel at any time. More than 2 000 companies use Bito.\n"
      "• <b>We tried before and it failed.</b> Usually the problem isn't the program but the rollout: products entered wrongly, staff not trained. "
      "With Bito a specialist sets up the account for your business and supports you at the start.\n"
      "• <b>I want to see who already uses it.</b> A specialist can arrange a meeting with a client in your industry (with their consent).",
      more=("security", "cases", "updates")),

    E("o_staff", "objection",
      "xodimlarim o'rgana olmaydi, xodimlar o'rganolmaydi, xodimlarim tushunmaydi, xodimlar qarshilik qiladi, xodimlarim dasturni yoqtirmaydi, sotuvchilar ishlatolmaydi, qiyin dasturmi, "
      "сотрудники не освоят, сотрудники не разберутся, персонал против программы, сложная программа, "
      "кормандонам ёд гирифта наметавонанд, кормандон муқобилат мекунанд, барномаи душвор аст, "
      "my staff can't learn it, staff resist the software, is it hard to use",
      ("Xodimlar o'rgana olmaydimi?", "Сотрудники не освоят?", "Кормандон ёд мегиранд?", "Will staff cope?"),
      "<b>«Xodimlarim o'rgana olmaydi»</b>\nKassa oynasi telefon ilovasidek oddiy: skaner qiladi, to'lov turini tanlaydi — tamom. Odatda kassir bir kunda o'rganadi; "
      "akkauntni topshirishda xodimlaringizga ko'rsatib beramiz.\n"
      "<b>«Xodimlar qarshilik qiladi»</b> — ko'pincha dasturga qarshilik qiladigan xodim nazoratdan qo'rqadi. Halol ishlaydigan xodim uchun Bito ishni osonlashtiradi: "
      "qo'lda hisob-kitob, daftar va kechqurun soatlab sanash yo'q.",
      "<b>«Сотрудники не освоят»</b>\nОкно кассы простое, как приложение в телефоне: отсканировал, выбрал вид оплаты — готово. Обычно кассир осваивает за день; "
      "при передаче аккаунта мы покажем всё вашим сотрудникам.\n"
      "<b>«Сотрудники сопротивляются»</b> — чаще всего против программы тот, кто боится контроля. Честному сотруднику Bito упрощает работу: "
      "без ручных подсчётов, тетрадей и долгих пересчётов вечером.",
      "<b>«Кормандонам ёд гирифта наметавонанд»</b>\nРавзанаи хазина мисли барномаи телефон содда аст: скан кард, намуди пардохтро интихоб кард — тамом. Одатан хазинадор дар як рӯз меомӯзад; "
      "ҳангоми супурдани аккаунт ба кормандонатон нишон медиҳем.\n"
      "<b>«Кормандон муқобилат мекунанд»</b> — аксаран ба барнома касе муқобил аст, ки аз назорат метарсад. Барои корманди ҳалол Bito корро осон мекунад: "
      "ҳисоби дастӣ, дафтар ва шумориши дуру дарози бегоҳӣ нест.",
      "<b>“My staff won't manage”</b>\nThe till screen is as simple as a phone app: scan, choose the payment type — done. A cashier usually learns it in a day, "
      "and we show your staff everything when we hand over the account.\n"
      "<b>“Staff resist it”</b> — usually the person who resists is afraid of control. For honest staff Bito makes work easier: "
      "no manual counting, no notebooks, no long evening recounts.",
      more=("training", "m_staff", "p_staff")),

    E("o_own_soft", "objection",
      "o'z dasturimiz bor, dasturchi yozib bergan, dasturchimiz bor, o'zimizga dastur yozdirganmiz, boshqa dastur sotib olganman, pulim ketgan, boshqa dastur olganmiz, "
      "у нас своя программа, программист написал программу, уже купили другую программу, деньги потрачены, "
      "барномаи худамон дорем, барномасоз навиштааст, барномаи дигар харидаем, "
      "we have our own software, our programmer built it, already bought another program",
      ("O'z dasturimiz bor", "У нас своя программа", "Барномаи худамон ҳаст", "We have our own software"),
      "<b>«O'z dasturimiz bor» yoki «boshqa dastur olganmiz»</b>\n• O'z dasturingiz bo'lgani yaxshi. Lekin dasturchi ketsa yoki band bo'lsa nima bo'ladi? Har yangi funksiya qancha turadi? "
      "Bito'ni minglab biznes ishlatadi, uni doimiy jamoa yangilab boradi, yangilanishlar bepul. Kerak bo'lsa, o'z dasturingizni ochiq API orqali Bito bilan bog'laysiz.\n"
      "• Boshqa dasturga pul ketgan bo'lsa — tushunaman, bu yoqimsiz. O'sha dastur bugun foyda keltiryaptimi? Eski pul qaytmaydi, lekin har oy davom etayotgan yo'qotishni to'xtatish mumkin. "
      "Ma'lumotlaringizni eski dasturdan ko'chirib beramiz.",
      "<b>«У нас своя программа» или «уже купили другую»</b>\n• Хорошо, что есть своя программа. Но что будет, если программист уйдёт или будет занят? Сколько стоит каждая новая функция? "
      "Bito пользуются тысячи бизнесов, постоянная команда его развивает, обновления бесплатные. При необходимости свою программу можно связать с Bito через открытый API.\n"
      "• Если деньги на другую программу уже потрачены — понимаю, это неприятно. Приносит ли она пользу сегодня? Старые деньги не вернуть, но ежемесячные потери можно остановить. "
      "Данные из старой программы перенесём.",
      "<b>«Барномаи худамон ҳаст» ё «барномаи дигар харидаем»</b>\n• Хуб аст, ки барномаи худ доред. Вале агар барномасоз равад ё банд бошад, чӣ мешавад? Ҳар функсияи нав чанд меарзад? "
      "Аз Bito ҳазорҳо тиҷорат истифода мебаранд, онро дастаи доимӣ навсозӣ мекунад, навсозиҳо ройгонанд. Лозим бошад, барномаи худро тавассути API-и кушода бо Bito пайваст мекунед.\n"
      "• Агар ба барномаи дигар пул рафта бошад — мефаҳмам, ин ногувор аст. Он барнома имрӯз фоида меорад? Пули кӯҳна барнамегардад, вале зиёни ҳармоҳаро қатъ кардан мумкин аст. "
      "Маълумотро аз барномаи кӯҳна интиқол медиҳем.",
      "<b>“We have our own software” or “we already bought another”</b>\n• It's good to have your own program. But what if the programmer leaves or is busy? What does each new feature cost? "
      "Thousands of businesses use Bito, a permanent team keeps improving it, and updates are free. If needed, connect your own program to Bito through the open API.\n"
      "• If money already went on another program — I understand, that's unpleasant. Is it paying off today? The old money won't come back, but the monthly losses can be stopped. "
      "We'll migrate your data from the old program.",
      more=("integrations", "migration", "comp_overview")),

    E("o_partner", "objection",
      "sherigim bilan maslahatlashaman, sherigim bilan gaplashaman, akam bilan maslahatlashaman, rahbarim bilan gaplashaman, egasi bilan gaplashaman, "
      "посоветуюсь с партнёром, обсужу с партнёром, спрошу у брата, решает руководитель, "
      "бо шарикам маслиҳат мекунам, бо бародарам маслиҳат мекунам, "
      "i'll discuss with my partner, need to ask my partner, my boss decides",
      ("Sherigim bilan maslahatlashaman", "Посоветуюсь с партнёром", "Бо шарикам маслиҳат мекунам", "I'll ask my partner"),
      "<b>«Sherigim bilan maslahatlashaman»</b>\nTo'g'ri qilasiz — bu muhim qaror. Sherigingiz ham qatnashadigan qisqa namoyish o'tkazaylik: savollarini o'zi beradi, "
      "mutaxassis aynan sizning biznesingiz misolida ko'rsatadi.\n👉 Qaysi kun qulay? «operator» deb yozing yoki /start orqali so'rov qoldiring — mutaxassis vaqtni kelishadi.",
      "<b>«Посоветуюсь с партнёром»</b>\nПравильно — это важное решение. Давайте проведём короткую демонстрацию с участием партнёра: он сам задаст вопросы, "
      "а специалист покажет на примере именно вашего бизнеса.\n👉 Какой день удобен? Напишите «оператор» или оставьте заявку через /start — специалист согласует время.",
      "<b>«Бо шарикам маслиҳат мекунам»</b>\nДуруст мекунед — ин қарори муҳим аст. Биёед намоиши кӯтоҳ бо иштироки шарикатон гузаронем: ӯ худаш савол медиҳад, "
      "мутахассис дар мисоли маҳз тиҷорати шумо нишон медиҳад.\n👉 Кадом рӯз қулай аст? «оператор» нависед ё тавассути /start дархост гузоред — мутахассис вақтро мувофиқа мекунад.",
      "<b>“I'll discuss it with my partner”</b>\nRight — it's an important decision. Let's hold a short demo with your partner present: they ask their own questions "
      "and a specialist shows it on your actual business.\n👉 Which day suits you? Type “operator” or leave a request via /start — a specialist will agree on a time.",
      more=("o_think", "trial_demo", "contacts")),

    E("o_control", "objection",
      "hammasi nazoratimda, hammasini o'zim nazorat qilaman, dastursiz ham bo'ladi, bizga dastur kerak emas, menga dastur kerak emas, "
      "всё под контролем, и так всё контролирую, обходимся без программы, нам не нужна программа, "
      "ҳама дар назорати ман, бе барнома ҳам мешавад, ба мо барнома лозим нест, "
      "everything is under control, we manage without software, we don't need software",
      ("«Hammasi nazoratimda»", "«Всё под контролем»", "«Ҳама дар назорати ман»", "“All under control”"),
      "<b>«Kerak emas, hammasi nazoratimda»</b>\nZo'r! Bitta savol: hozir, shu daqiqada omboringizda qancha pulga tovar bor va bozorda qancha nasiyangiz yuribdi?\n"
      "Agar bu ikki raqamni darhol ayta olmasangiz — Bito aynan shularni har daqiqa telefoningizda ko'rsatadi: qoldiq, qarzlar, kassa va foyda.\n"
      "👉 Bepul mini-audit (/start) 3 daqiqada qayerda pul yo'qolishi mumkinligini ko'rsatadi.",
      "<b>«Не нужно, всё под контролем»</b>\nОтлично! Один вопрос: сколько денег прямо сейчас лежит у вас на складе в товаре и сколько долгов клиентов «гуляет» на рынке?\n"
      "Если эти две цифры не назвать сразу — Bito показывает их каждую минуту в вашем телефоне: остатки, долги, касса и прибыль.\n"
      "👉 Бесплатный мини-аудит (/start) за 3 минуты покажет, где могут теряться деньги.",
      "<b>«Лозим нест, ҳама дар назорати ман»</b>\nОфарин! Як савол: ҳозир, ҳамин дақиқа дар анбори шумо ба чанд пул мол ҳаст ва дар бозор чӣ қадар насияи шумо гашта истодааст?\n"
      "Агар ин ду рақамро дарҳол гуфта натавонед — Bito маҳз онҳоро ҳар дақиқа дар телефонатон нишон медиҳад: бақия, қарзҳо, хазина ва фоида.\n"
      "👉 Аудити хурди ройгон (/start) дар 3 дақиқа нишон медиҳад, ки пул дар куҷо гум шуда метавонад.",
      "<b>“Don't need it, everything is under control”</b>\nGreat! One question: how much money sits in your warehouse in goods right now, and how much customer debt is out there?\n"
      "If you can't name those two numbers at once — Bito shows exactly them every minute on your phone: stock, debts, cash and profit.\n"
      "👉 The free mini-audit (/start) shows in 3 minutes where money may be leaking.",
      more=("p_remote", "p_profit", "trial_demo")),

    # ------------------------------------------------------------------ lug'at (23-bo'lim)
    E("glossary", "about",
      "atamalar, lug'at, atamalar lug'ati, sku nima, cashflow nima, abc tahlil nima, health score nima, akt sverka nima, reviziya nima, texkarta nima, lid nima, voronka nima, kpi nima, "
      "глоссарий, словарь терминов, что такое sku, что такое cashflow, что такое техкарта, что такое лид, "
      "луғат, истилоҳот, sku чист, cashflow чист, "
      "glossary, terms, what is sku, what is cash flow, what is a lead",
      ("Atamalar lug'ati", "Словарь терминов", "Луғати истилоҳот", "Glossary"),
      "<b>Atamalar lug'ati</b>\n• <b>POS</b> — kassa dasturi; <b>ERP</b> — butun kompaniyani boshqarish tizimi; <b>CRM</b> — mijozlar va sotuv boshqaruvi.\n"
      "• <b>SKU (artikul)</b> — tovarning ichki kodi.\n• <b>Nasiya</b> — qarzga sotuv; <b>bo'lib to'lash</b> — grafik bo'yicha to'lov.\n"
      "• <b>Reviziya (inventarizatsiya)</b> — haqiqiy qoldiqni sanab, tizim bilan solishtirish.\n• <b>Akt sverka</b> — kontragent bilan hisob-kitobni solishtirish dalolatnomasi.\n"
      "• <b>Texkarta (retsept, BOM)</b> — mahsulot uchun xomashyo me'yori.\n• <b>Cash-flow</b> — pul oqimi; <b>P&amp;L</b> — foyda va zarar; <b>balans</b> — aktivlar, majburiyatlar, kapital.\n"
      "• <b>ABC/XYZ</b> — daromad ulushi va muntazamlik bo'yicha guruhlash; <b>health score</b> — mijoz «sog'lig'i».\n"
      "• <b>Lid</b> — potensial mijoz; <b>voronka</b> — sotuv bosqichlari; <b>KPI</b> — samaradorlik ko'rsatkichi.",
      "<b>Словарь терминов</b>\n• <b>POS</b> — кассовая программа; <b>ERP</b> — система управления всей компанией; <b>CRM</b> — управление клиентами и продажами.\n"
      "• <b>SKU (артикул)</b> — внутренний код товара.\n• <b>Насия</b> — продажа в долг; <b>рассрочка</b> — оплата по графику.\n"
      "• <b>Ревизия (инвентаризация)</b> — пересчёт фактического остатка и сверка с системой.\n• <b>Акт сверки</b> — документ сверки расчётов с контрагентом.\n"
      "• <b>Техкарта (рецепт, BOM)</b> — норма сырья на продукт.\n• <b>Cash-flow</b> — движение денег; <b>P&amp;L</b> — прибыли и убытки; <b>баланс</b> — активы, обязательства, капитал.\n"
      "• <b>ABC/XYZ</b> — группировка по доле дохода и регулярности; <b>health score</b> — «здоровье» клиента.\n"
      "• <b>Лид</b> — потенциальный клиент; <b>воронка</b> — этапы продажи; <b>KPI</b> — показатель эффективности.",
      "<b>Луғати истилоҳот</b>\n• <b>POS</b> — барномаи хазина; <b>ERP</b> — системаи идораи тамоми ширкат; <b>CRM</b> — идораи муштариён ва фурӯш.\n"
      "• <b>SKU (артикул)</b> — рамзи дохилии мол.\n• <b>Насия</b> — фурӯш ба қарз; <b>пардохт бо ҷадвал</b> — пардохти қисм-қисм.\n"
      "• <b>Ревизия (инвентаризатсия)</b> — шумориши бақияи воқеӣ ва муқоиса бо система.\n• <b>Акт сверка</b> — санади муқоисаи ҳисоббаробаркунӣ бо контрагент.\n"
      "• <b>Харитаи техникӣ (дорухат, BOM)</b> — меъёри ашёи хом барои маҳсулот.\n• <b>Cash-flow</b> — гардиши пул; <b>P&amp;L</b> — фоида ва зиён; <b>баланс</b> — дороиҳо, ӯҳдадориҳо, сармоя.\n"
      "• <b>ABC/XYZ</b> — гурӯҳбандӣ аз рӯи ҳиссаи даромад ва мунтазамӣ; <b>health score</b> — «саломатии» муштарӣ.\n"
      "• <b>Лид</b> — муштарии эҳтимолӣ; <b>воронка</b> — марҳилаҳои фурӯш; <b>KPI</b> — нишондиҳандаи самаранокӣ.",
      "<b>Glossary</b>\n• <b>POS</b> — point-of-sale (till) software; <b>ERP</b> — whole-company management system; <b>CRM</b> — customer and sales management.\n"
      "• <b>SKU</b> — a product's internal code.\n• <b>Nasiya</b> — selling on credit; <b>instalments</b> — paying by schedule.\n"
      "• <b>Stocktake (revision)</b> — counting actual stock and reconciling with the system.\n• <b>Reconciliation act</b> — a statement matching balances with a counterparty.\n"
      "• <b>Tech map (recipe, BOM)</b> — raw-material norms for a product.\n• <b>Cash flow</b> — money movement; <b>P&amp;L</b> — profit and loss; <b>balance sheet</b> — assets, liabilities, equity.\n"
      "• <b>ABC/XYZ</b> — grouping by income share and regularity; <b>health score</b> — a customer's “health”.\n"
      "• <b>Lead</b> — a potential customer; <b>pipeline</b> — sales stages; <b>KPI</b> — performance indicator.",
      more=("erp_crm", "products", "modules")),
]
