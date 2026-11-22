"""Shablonlar (tugma, xato, tizim xabarlari) 4 tilda + til/yozuv aniqlash.

Mashina tarjimasi taqiqlangan (TZ 3.1): har til alohida yozilgan. Tojik matnlarini ona tili
muharriri tasdiqlashi shart — quyidagi matnlar BOSHLANG'ICH versiya.
"""
from __future__ import annotations

import re
from typing import Dict, Optional, Tuple

LANGS = ("tj", "ru", "uz", "en")
LANG_BUTTONS = [("tj", "🇹🇯 Тоҷикӣ"), ("ru", "🇷🇺 Русский"), ("uz", "🇺🇿 O'zbekcha"), ("en", "🇬🇧 English")]

T: Dict[str, Dict[str, str]] = {
    "pick_lang": {
        "uz": "Tilni tanlang 👇", "ru": "Выберите язык 👇", "tj": "Забонро интихоб кунед 👇", "en": "Choose your language 👇",
    },
    "greet": {
        "tj": "Салом! 👋 Ман CORA — ёрдамчии рақамии BITO дар Тоҷикистон.\n⏱ Дар 3 дақиқа тиҷорати шуморо таҳлил мекунам ва мегӯям, ки дар куҷо пул гум мешавад 💸\nОё шурӯъ кунем? 🚀",
        "ru": "Привет! 👋 Я CORA — цифровой консультант BITO в Таджикистане.\n⏱ За 3 минуты проанализирую ваш бизнес и покажу, где вы теряете деньги 💸\nНачнём? 🚀",
        "uz": "Salom! 👋 Men CORA — BITO'ning Tojikistondagi raqamli maslahatchisiman.\n⏱ 3 daqiqada biznesingizni tahlil qilib, pulingiz qayerda yo'qolayotganini aytib beraman 💸\nBoshlaymizmi? 🚀",
        "en": "Hi! 👋 I'm CORA — BITO's digital consultant in Tajikistan.\n⏱ In 3 minutes I'll audit your business and show where money is leaking 💸\nShall we start? 🚀",
    },
    "btn_start": {"tj": "🚀 Шурӯъ", "ru": "🚀 Начнём", "uz": "🚀 Boshlaymiz", "en": "🚀 Let's start"},
    "btn_operator": {"tj": "🙋 Оператор", "ru": "🙋 Оператор", "uz": "🙋 Operator", "en": "🙋 Operator"},
    "btn_phone": {"tj": "📱 Рақамро фиристодан", "ru": "📱 Отправить номер", "uz": "📱 Raqamni yuborish", "en": "📱 Share my number"},
    "btn_done": {"tj": "✅ Тайёр", "ru": "✅ Готово", "uz": "✅ Tayyor", "en": "✅ Done"},
    "handoff": {
        "tj": "Фавран мутахассисамонро ҳамроҳ мекунам 🤝 Ӯ ба наздикӣ бо шумо тамос мегирад.",
        "ru": "Сразу подключаю специалиста 🤝 Он скоро свяжется с вами.",
        "uz": "Darhol mutaxassisimizni ulayman 🤝 U tez orada siz bilan bog'lanadi.",
        "en": "Connecting a specialist right away 🤝 They'll reach out shortly.",
    },
    "llm_down": {
        "tj": "Бубахшед, як лаҳза мушкилии техникӣ рӯй дод 🛠 Мутахассисамон ба зудӣ бо шумо тамос мегирад.",
        "ru": "Извините, небольшая техническая заминка 🛠 Наш специалист скоро свяжется с вами.",
        "uz": "Kechirasiz, texnik nosozlik yuz berdi 🛠 Mutaxassisimiz tez orada siz bilan bog'lanadi.",
        "en": "Sorry, a small technical hiccup 🛠 Our specialist will contact you shortly.",
    },
    "rate": {
        "tj": "Суҳбат барои шумо чӣ қадар муфид буд? Аз 1 то 5 баҳо диҳед ⭐",
        "ru": "Насколько полезным был разговор? Оцените от 1 до 5 ⭐",
        "uz": "Suhbat siz uchun qanchalik foydali bo'ldi? 1 dan 5 gacha baho bering ⭐",
        "en": "How useful was our chat? Rate it 1 to 5 ⭐",
    },
    "rate_thanks": {
        "tj": "Ташаккур! 🙏", "ru": "Спасибо! 🙏", "uz": "Rahmat! 🙏", "en": "Thank you! 🙏",
    },
    "deleted": {
        "tj": "Маълумоти шумо нест карда шуд ✅", "ru": "Ваши данные удалены ✅",
        "uz": "Ma'lumotlaringiz o'chirildi ✅", "en": "Your data has been deleted ✅",
    },
    "voice": {
        "tj": "Овозро ҳоло намефаҳмам 🎙 Лутфан, матнӣ нависед.",
        "ru": "Голосовые пока не распознаю 🎙 Напишите, пожалуйста, текстом.",
        "uz": "Ovozli xabarni hozircha tushunmayman 🎙 Iltimos, matn bilan yozing.",
        "en": "I can't process voice messages yet 🎙 Please type your message.",
    },
    "flood": {
        "tj": "Як лаҳза сабр кунед ⏳", "ru": "Секунду, не так быстро ⏳",
        "uz": "Biroz sekinroq ⏳", "en": "One moment, please ⏳",
    },
    "progress": {
        "tj": "📊 Аудит {pct}% тайёр", "ru": "📊 Аудит готов на {pct}%",
        "uz": "📊 Audit {pct}% tayyor", "en": "📊 Audit {pct}% complete",
    },
    "human_joined": {
        "tj": "👨‍💼 Мутахассис ба суҳбат пайваст шуд.", "ru": "👨‍💼 Специалист подключился к диалогу.",
        "uz": "👨‍💼 Mutaxassis suhbatga qo'shildi.", "en": "👨‍💼 A specialist has joined the chat.",
    },
    "pdf_caption": {
        "tj": "🎁 Аудити тиҷорати шумо (PDF)", "ru": "🎁 Аудит вашего бизнеса (PDF)",
        "uz": "🎁 Biznesingiz auditi (PDF)", "en": "🎁 Your business audit (PDF)",
    },
    "file_err": {
        "tj": "Файлро хонда натавонистам 😔 Формати Excel (.xlsx) ё CSV фиристед.",
        "ru": "Не удалось прочитать файл 😔 Пришлите Excel (.xlsx) или CSV.",
        "uz": "Faylni o'qiy olmadim 😔 Excel (.xlsx) yoki CSV yuboring.",
        "en": "I couldn't read that file 😔 Please send Excel (.xlsx) or CSV.",
    },
    "help": {
        "tj": "ℹ️ Фармонҳо: /tj /ru /uz /en — забон, /ask — савол дар бораи BITO, /muammo — мушкилот, /operator — оператор, /delete — нест кардани маълумот.\n❓ Саволро бевосита нависед ҳам мешавад: «нарх чанд аст?», «бе интернет кор мекунад?»",
        "ru": "ℹ️ Команды: /tj /ru /uz /en — язык, /ask — вопрос о BITO, /muammo — проблема, /operator — оператор, /delete — удалить данные.\n❓ Можно просто написать вопрос: «сколько стоит?», «работает без интернета?»",
        "uz": "ℹ️ Buyruqlar: /tj /ru /uz /en — til, /ask — BITO haqida savol, /muammo — muammo yuborish, /operator — operator, /delete — ma'lumotni o'chirish.\n❓ Savolni to'g'ridan-to'g'ri yozsangiz ham bo'ladi: «narxi qancha?», «oflayn ishlaydimi?»",
        "en": "ℹ️ Commands: /tj /ru /uz /en — language, /ask — question about BITO, /muammo — report a problem, /operator — human, /delete — erase my data.\n❓ You can also just type a question: “how much does it cost?”, “does it work offline?”",
    },
    "polite": {
        "tj": "Лутфан, бо эҳтиром муошират кунем 🙏", "ru": "Давайте общаться уважительно 🙏",
        "uz": "Keling, hurmat bilan muloqot qilaylik 🙏", "en": "Let's keep the conversation respectful 🙏",
    },
    "nudge1": {
        "tj": "👋 Аудитро давом диҳем? Танҳо чанд саволи кӯтоҳ монд — ва ман нишон медиҳам, ки пул дар куҷо гум мешавад 💸",
        "ru": "👋 Продолжим аудит? Осталось пара коротких вопросов — и я покажу, где утекают деньги 💸",
        "uz": "👋 Auditni davom ettiramizmi? Bir-ikki qisqa savol qoldi — va pul qayerda yo'qolayotganini ko'rsataman 💸",
        "en": "👋 Shall we continue the audit? Just a couple of short questions left — then I'll show where money is leaking 💸",
    },
    "nudge2": {
        "tj": "🙂 Ман инҷо ҳастам. Хоҳед — ҳар вақт давом медиҳем ё мутахассис бо шумо тамос мегирад.",
        "ru": "🙂 Я на связи. Когда удобно — продолжим, или с вами свяжется специалист.",
        "uz": "🙂 Men shu yerdaman. Qulay vaqtda davom ettiramiz yoki mutaxassis siz bilan bog'lanadi.",
        "en": "🙂 I'm here whenever you're ready — or a specialist can reach out to you.",
    },
    "comment_public": {
        "tj": "Ташаккур! 🙌 Тафсилотро дар Direct фиристодем 📩", "ru": "Спасибо! 🙌 Отправили подробности в Direct 📩",
        "uz": "Rahmat! 🙌 Tafsilotlarni Direct'ga yubordik 📩", "en": "Thanks! 🙌 We've sent the details to your Direct 📩",
    },
    "comment_dm": {
        "tj": "Салом! 👋 Ман CORA — ёрдамчии рақамии BITO. Дар 3 дақиқа тиҷорати шуморо таҳлил мекунам. Шурӯъ кунем? 🚀",
        "ru": "Здравствуйте! 👋 Я CORA — цифровой консультант BITO. За 3 минуты проанализирую ваш бизнес. Начнём? 🚀",
        "uz": "Salom! 👋 Men CORA — BITO raqamli maslahatchisi. 3 daqiqada biznesingizni tahlil qilaman. Boshlaymizmi? 🚀",
        "en": "Hi! 👋 I'm CORA, BITO's digital consultant. I'll audit your business in 3 minutes. Shall we start? 🚀",
    },
    "kp_caption": {
        "tj": "📄 Пешниҳоди тиҷоратии шахсӣ барои шумо", "ru": "📄 Ваше персональное коммерческое предложение",
        "uz": "📄 Siz uchun shaxsiy tijoriy taklif", "en": "📄 Your personal commercial proposal",
    },
    "daily_limit": {
        "tj": "Имрӯз шумо хеле зиёд паём фиристодед ⏳ Мутахассисамон бо шумо тамос мегирад ё фардо давом диҳем.",
        "ru": "Сегодня вы отправили слишком много сообщений ⏳ Наш специалист свяжется с вами, или продолжим завтра.",
        "uz": "Bugun juda ko'p xabar yubordingiz ⏳ Mutaxassisimiz siz bilan bog'lanadi yoki ertaga davom ettiramiz.",
        "en": "You've sent a lot of messages today ⏳ A specialist will contact you, or we can continue tomorrow.",
    },
    "denied": {
        "tj": "Ин амал барои шумо дастрас нест.", "ru": "Это действие вам недоступно.",
        "uz": "Bu amal siz uchun ruxsat etilmagan.", "en": "This action is not available to you.",
    },
    # Operator so'raldi, lekin menejer yo'q / javob bermadi: va'da bermaymiz, auditni davom ettiramiz (suhbat qotib qolmasin)
    "handoff_no_manager": {
        "tj": "Ҳоло операторҳои мо банд ҳастанд 🙏 Дархости шумо сабт шуд — мутахассис ҳамин ки озод шавад, бо шумо тамос мегирад. То ин вақт аудитро идома медиҳем — ин корро суръат мебахшад 👇",
        "ru": "Сейчас все операторы заняты 🙏 Ваш запрос записан — специалист свяжется с вами, как только освободится. А пока продолжим аудит — так будет быстрее 👇",
        "uz": "Hozir operatorlarimiz band 🙏 So'rovingiz qayd etildi — mutaxassis bo'shashi bilan siz bilan bog'lanadi. Shu orada auditni davom ettiramiz — bu uni tezlashtiradi 👇",
        "en": "All our operators are busy right now 🙏 Your request is logged — a specialist will reach out as soon as one is free. Meanwhile let's continue the audit — it speeds things up 👇",
    },
    "handoff_timeout": {
        "tj": "Мутахассиси мо ҳоло банд аст ⏳ Дархости шумо сабт шудааст — ҳатман тамос мегирад. То ин вақт аудитро идома медиҳем 👇",
        "ru": "Специалист пока занят ⏳ Ваш запрос записан — он обязательно свяжется. А пока продолжим аудит 👇",
        "uz": "Mutaxassisimiz hozircha band ⏳ So'rovingiz qayd etilgan — albatta bog'lanadi. Shu orada auditni davom ettiramiz 👇",
        "en": "Our specialist is busy for now ⏳ Your request is logged — they will definitely reach out. Meanwhile, let's continue the audit 👇",
    },
    "relay_ack": {
        "tj": "✅ Паёми шумо ба мутахассис расонида шуд. Ҷавоб ҳамин ҷо меояд.",
        "ru": "✅ Ваше сообщение передано специалисту. Ответ придёт сюда.",
        "uz": "✅ Xabaringiz mutaxassisga yetkazildi. Javob shu yerga keladi.",
        "en": "✅ Your message was passed to a specialist. The reply will arrive here.",
    },
    # Operator mijoz bilan bog'langach: xizmat bahosi (1–5); 1–2 bo'lsa sabab so'raladi
    "svc_ask": {
        "tj": "🤝 Мутахассисамон бо шумо тамос гирифт. Хизмати моро чӣ гуна баҳо медиҳед? ⭐",
        "ru": "🤝 Наш специалист связался с вами. Как вы оцениваете наш сервис? ⭐",
        "uz": "🤝 Operatorimiz siz bilan bog'landi. Xizmatimizni qanday baholaysiz? ⭐",
        "en": "🤝 Our specialist has contacted you. How would you rate our service? ⭐",
    },
    "svc_thanks": {
        "tj": "Ташаккур! 🙏 Фикри шумо барои мо хеле муҳим аст.", "ru": "Спасибо! 🙏 Ваше мнение очень важно для нас.",
        "uz": "Rahmat! 🙏 Fikringiz biz uchun juda muhim.", "en": "Thank you! 🙏 Your feedback matters a lot to us.",
    },
    "svc_reason_ask": {
        "tj": "Мутаассифем 😔 Барои беҳтар шудани хизматамон, лутфан, сабаби баҳои худро кӯтоҳ нависед — чӣ маъқул набуд? 🙏",
        "ru": "Нам жаль 😔 Чтобы мы стали ещё лучше, напишите, пожалуйста, причину оценки — что не понравилось? 🙏",
        "uz": "Afsusdamiz 😔 O'zimizni yanada yaxshilashimiz uchun, iltimos, bahoingiz sababini qisqacha yozib qoldiring — nima yoqmadi? 🙏",
        "en": "We're sorry 😔 To help us improve, please tell us the reason for your rating — what went wrong? 🙏",
    },
    # Operator so'raldi, lekin telefon yo'q: raqamsiz mutaxassisga ULANMAYDI
    "phone_for_operator": {
        "tj": "📱 Барои он ки мутахассис бо шумо тамос гирад, рақами телефони шумо лозим аст. Онро бо тугмаи поён фиристед ё ба шакли +992… нависед 👇",
        "ru": "📱 Чтобы специалист мог с вами связаться, нужен ваш номер телефона. Отправьте его кнопкой ниже или напишите в формате +992… 👇",
        "uz": "📱 Mutaxassis siz bilan bog'lanishi uchun telefon raqamingiz kerak. Pastdagi tugma orqali yuboring yoki +992… ko'rinishida yozing 👇",
        "en": "📱 A specialist needs your phone number to contact you. Share it with the button below or type it as +992… 👇",
    },
    "phone_nag": {
        "tj": "🙏 Бе рақами телефон мутахассис бо шумо тамос гирифта наметавонад. Лутфан, рақамро бо тугма фиристед ё ба шакли +992… нависед.",
        "ru": "🙏 Без номера телефона специалист не сможет с вами связаться. Пожалуйста, отправьте номер кнопкой или напишите в формате +992….",
        "uz": "🙏 Telefon raqamisiz mutaxassis siz bilan bog'lana olmaydi. Iltimos, raqamni tugma orqali yuboring yoki +992… ko'rinishida yozing.",
        "en": "🙏 Without a phone number a specialist cannot reach you. Please share it with the button or type it as +992….",
    },
    "svc_reason_thanks": {
        "tj": "Ташаккур, фикри шумо қабул шуд 🙏 Мо онро ҳатман ба назар мегирем.", "ru": "Спасибо, ваш отзыв принят 🙏 Мы обязательно учтём его.",
        "uz": "Rahmat, fikringiz qabul qilindi 🙏 Biz buni albatta hisobga olamiz.", "en": "Thank you, your feedback has been recorded 🙏 We will take it into account.",
    },
    # Operator faol bo'lganda mijoz /start yoki «Boshlaymiz» bossa — jim qolmaymiz
    "human_hold": {
        "tj": "👨‍💼 Мутахассис ҳоло бо шумо дар тамос аст — паёмҳои шумо ба ӯ мерасанд. Баъд аз анҷоми сӯҳбат бо /start аудити нав оғоз кардан мумкин аст.",
        "ru": "👨‍💼 Специалист сейчас на связи с вами — ваши сообщения передаются ему. После завершения диалога можно начать новый аудит через /start.",
        "uz": "👨‍💼 Mutaxassis hozir siz bilan aloqada — yozganlaringiz unga yetkaziladi. Suhbat tugagach /start orqali yangi audit boshlashingiz mumkin.",
        "en": "👨‍💼 A specialist is in touch with you now — your messages are passed to them. Once the chat is over you can start a new audit with /start.",
    },
    "handoff_again": {
        "tj": "✅ Дархости шумо аллакай ба мутахассис фиристода шудааст — ба зудӣ бо шумо тамос мегирад 🤝",
        "ru": "✅ Ваш запрос уже передан специалисту — он скоро свяжется с вами 🤝",
        "uz": "✅ So'rovingiz allaqachon mutaxassisga yuborilgan — tez orada siz bilan bog'lanadi 🤝",
        "en": "✅ Your request has already been passed to a specialist — they will contact you shortly 🤝",
    },
    # «🆘 Muammo»: mijoz muammo yozadi → xodim ulanadi → hal qilingach baho + izoh
    "btn_problem": {"tj": "🆘 Мушкилот", "ru": "🆘 Проблема", "uz": "🆘 Muammo", "en": "🆘 Problem"},
    "problem_ask": {
        "tj": "📝 Мушкилотатонро муфассал нависед: чӣ шуд ва дар кадом қисм (хазина, анбор, ҳисобот...)? Паёми шумо фавран ба мутахассисон мерасад 👇",
        "ru": "📝 Опишите проблему подробно: что случилось и в каком разделе (касса, склад, отчёты...)? Сообщение сразу уйдёт специалистам 👇",
        "uz": "📝 Muammoingizni batafsil yozing: nima bo'ldi va qaysi bo'limda (kassa, ombor, hisobot...)? Xabaringiz darhol mutaxassislarga boradi 👇",
        "en": "📝 Describe the problem in detail: what happened and where (POS, warehouse, reports...)? It goes straight to our specialists 👇",
    },
    "staff_contacting": {
        "tj": "👨‍💼 Бо шумо корманди мо <b>{name}</b> тамос мегирад — саволҳоро ҳамин ҷо нависед.",
        "ru": "👨‍💼 С вами связывается наш сотрудник <b>{name}</b> — пишите вопросы сюда.",
        "uz": "👨‍💼 Siz bilan xodimimiz <b>{name}</b> bog'lanmoqda — savollaringizni shu yerga yozing.",
        "en": "👨‍💼 Our team member <b>{name}</b> is contacting you — write your questions here.",
    },
    "problem_rate": {
        "tj": "✅ Мушкилоти шумо ҳалшуда қайд шуд. <b>{name}</b> ба шумо чӣ гуна кӯмак кард? Баҳо диҳед ⭐",
        "ru": "✅ Ваша проблема отмечена как решённая. Как <b>{name}</b> вам помог(ла)? Оцените ⭐",
        "uz": "✅ Muammoingiz hal qilindi deb belgilandi. <b>{name}</b> sizga qanday yordam berdi? Baholang ⭐",
        "en": "✅ Your problem was marked as solved. How well did <b>{name}</b> help you? Please rate ⭐",
    },
    "problem_comment_ask": {
        "tj": "🙏 Ташаккур! Дар бораи кори {name} шарҳи кӯтоҳ нависед — ин ба мо барои беҳтар шудан кӯмак мекунад.",
        "ru": "🙏 Спасибо! Напишите короткий комментарий о работе {name} — это помогает нам становиться лучше.",
        "uz": "🙏 Rahmat! {name} ishi haqida qisqa izoh qoldiring — bu bizga yaxshilanishga yordam beradi.",
        "en": "🙏 Thank you! Leave a short comment about {name}'s work — it helps us improve.",
    },
    # qaytgan mijoz /start bosganda: tanib, ismi bilan kutib oladi (ma'lumotlari qayta so'ralmaydi)
    "welcome_back": {
        "tj": "👋 Аз дубора дидани шумо шодам{name}! Шуморо дар ёд дорам 🙂\nАз поён интихоб кунед 👇",
        "ru": "👋 Рада снова вас видеть{name}! Я вас помню 🙂\nВыберите ниже 👇",
        "uz": "👋 Yana ko'rishganimizdan xursandman{name}! Sizni eslayman 🙂\nQuyidagidan tanlang 👇",
        "en": "👋 Good to see you again{name}! I remember you 🙂\nChoose below 👇",
    },
    "btn_continue": {"tj": "🚀 Идомаи аудит", "ru": "🚀 Продолжить аудит", "uz": "🚀 Auditni davom ettirish", "en": "🚀 Continue the audit"},
    "btn_my": {"tj": "📋 Дархостҳои ман", "ru": "📋 Мои заявки", "uz": "📋 Mening so'rovlarim", "en": "📋 My requests"},
    "btn_ask": {"tj": "❓ Савол додан", "ru": "❓ Задать вопрос", "uz": "❓ Savol berish", "en": "❓ Ask a question"},
    "ask_prompt": {"tj": "❓ Саволатонро нависед — ба ҳар саволи дар бораи BITO ҷавоб медиҳам 👇", "ru": "❓ Напишите вопрос — отвечу на любой вопрос о BITO 👇",
                   "uz": "❓ Savolingizni yozing — BITO haqida istalgan savolga javob beraman 👇", "en": "❓ Type your question — I'll answer anything about BITO 👇"},
    "stale_button": {
        "tj": "Тугма кӯҳна шуд — саволи ҷориро дубора мефиристам 👇",
        "ru": "Кнопка устарела — повторяю текущий вопрос 👇",
        "uz": "Tugma eskirgan — joriy savolni qayta yuboraman 👇",
        "en": "That button has expired — repeating the current question 👇",
    },
}


def greet_start() -> str:
    """Boshlang'ich salomlashuv: HAR DOIM tojik + rus (Tojikistondagi mijozlar uchun asosiy tillar). Boshqa tilni mijoz tugma bilan tanlaydi."""
    return T["greet"]["tj"] + "\n\n" + T["greet"]["ru"]


def tr(key: str, lang: Optional[str], **kw) -> str:
    d = T[key]
    s = d.get(lang or "") or d["uz"]
    return s.format(**kw) if kw else s


# --------------------------------------------------------------------------- #
# Til va yozuv aniqlash (shablonlar uchun; haqiqiy aniqlashni LLM ham qiladi)
# --------------------------------------------------------------------------- #
TJ_ONLY = set("ӣӯҷӢӮҶ")                 # faqat tojik kirilida
UZ_ONLY = set("ўЎ")                      # faqat o'zbek kirilida
SHARED_TJ_UZ = set("ғқҳҒҚҲ")             # tojik va o'zbek kirilida bor, rus tilida yo'q
CYR = re.compile(r"[а-яёА-ЯЁғӣқӯҳҷўЎҚҒҲӢӮҶ]")
LAT = re.compile(r"[a-zA-Z]")

_TJ_CYR_WORDS = {"ман", "шумо", "аст", "нест", "барои", "ва", "дар", "мехоҳам", "мехохам", "мекунам", "тиҷорат", "дорам", "чӣ", "кор", "ҳоло",
                 "хазина", "анбор", "фурӯш", "хуб", "лутфан", "салом", "бале", "не", "чанд", "нарх", "барнома", "кадом", "чаро", "кай", "куҷо",
                 "мекунад", "намекунад", "ҳаст", "дорад", "мешавад", "аз", "ба", "бо", "мо", "лозим", "метавонам", "чист", "кист", "бояд", "чи",
                 "ташаккур", "мағоза", "мушкилот", "мувофиқ", "кумак", "кӯмак", "дар бораи", "маълумот", "интернет", "бақия", "қарз"}
_RU_WORDS = {"я", "мы", "что", "как", "это", "есть", "нет", "не", "магазин", "склад", "нужно", "хочу", "привет", "здравствуйте", "сколько",
             "ваш", "бизнес", "касса", "да", "для", "и", "в", "стоит", "цена", "можно", "работает", "почему", "какой", "какая", "какие", "где",
             "когда", "нужен", "нужна", "скажите", "подскажите", "расскажите", "у", "вас", "нас", "мне", "меня", "спасибо", "пожалуйста",
             "программа", "система", "без", "интернета", "с", "на", "по", "или", "проблема", "товар", "остатки", "клиенты", "продажи"}
_UZ_CYR_WORDS = {"бор", "йўқ", "керак", "ҳам", "мен", "биз", "нима", "қандай", "салом", "ассалому", "қанча", "нега", "мумкин", "борми",
                 "ишлайди", "ишлайдими", "қилади", "қилиш", "учун", "ҳақида", "маълумот", "бу", "дастур", "дўкон", "омбор", "савдо", "тизим",
                 "нархи", "сотув", "мижоз", "мижозлар", "пул", "яхши", "рахмат", "раҳмат"}
_UZ_LAT_WORDS = {"salom", "men", "bizda", "bor", "yo'q", "yoq", "kerak", "nima", "qanday", "ham", "do'kon", "dokon", "ombor", "assalomu",
                 "rahmat", "xodim", "narx", "qancha", "bilan", "uchun", "menda", "iltimos", "bormi", "qanaqa", "qaysi", "qachon", "qayerda", "nega",
                 "nimaga", "kerakmi", "mumkinmi", "mumkin", "ishlaydimi", "ishlaydi", "boladimi", "bo'ladimi", "qilish", "qilaman", "qiladi",
                 "haqida", "ma'lumot", "malumot", "bu", "va", "emas", "yaxshi", "savdo", "tovar", "dastur", "tizim", "narxi", "sotuv", "xodimlar",
                 "mijoz", "mijozlar", "pul", "oyiga", "biznes", "biznesim", "qoldiq", "nasiya", "muammo", "yordam", "nimalar", "qilsa"}
_UZ_SUFFIX = ("lar", "larni", "larga", "lardan", "dagi", "ning", "imiz", "ingiz", "yapti", "moqda", "dimi", "ormi", "akmi", "ekmi", "madi", "mayapti")
_EN_WORDS = {"the", "and", "hello", "hi", "we", "have", "my", "business", "need", "how", "what", "store", "shop", "price", "cost", "want",
             "please", "our", "you", "is", "are", "can", "does", "do", "work", "works", "much", "offline", "module", "modules", "warehouse",
             "which", "why", "where", "when", "there", "this", "that", "with", "without", "for", "it", "about", "tell", "me", "your", "problem"}
_TJ_LAT_WORDS = {"mexoham", "mekhoham", "nest", "dorem", "mekunam", "shumo", "chi", "kor", "tijorat", "magoza", "anbor", "xazina", "khazina",
                 "furush", "lutfan", "mana", "salom", "boz", "hamchun", "ca", "chand", "ast", "chist", "mekunad", "namekunad", "hast", "barnoma",
                 "baroi", "dar", "kadom", "meshavad", "narkh", "kunad", "lozim", "tashakkur"}
_RU_LAT_WORDS = {"skolko", "stoit", "cena", "tsena", "kak", "chto", "est", "rabotaet", "mozhno", "nuzhno", "nuzhen", "hochu", "khochu",
                 "privet", "zdravstvuyte", "pozhaluysta", "spasibo", "pochemu", "gde", "kogda", "kakoy", "eto", "sistema", "programma", "u", "vas"}


def _words(text: str):
    return re.findall(r"[\w'’ʻʼ]+", text.lower())


def detect(text: str, fallback: Optional[str] = None) -> Tuple[Optional[str], str]:
    """(lang, script) — script: 'cyr' | 'lat'. Aniqlab bo'lmasa lang=fallback. Javob DOIM savol tilida bo'lishi uchun ishlatiladi."""
    t = text or ""
    cyr, lat = len(CYR.findall(t)), len(LAT.findall(t))
    if cyr > lat:
        if any(ch in UZ_ONLY for ch in t):
            return "uz", "cyr"
        if any(ch in TJ_ONLY for ch in t):
            return "tj", "cyr"
        ws = set(_words(t))
        tj, ru, uz = len(ws & _TJ_CYR_WORDS), len(ws & _RU_WORDS), len(ws & _UZ_CYR_WORDS)
        if any(ch in SHARED_TJ_UZ for ch in t):              # ғ қ ҳ — rus tili emas: tojik yoki o'zbek
            return ("uz" if uz > tj else "tj"), "cyr"
        if uz > max(tj, ru):
            return "uz", "cyr"
        if tj > ru:
            return "tj", "cyr"
        return "ru", "cyr"
    if lat > 0:
        t2 = t.lower().replace("’", "'").replace("ʻ", "'").replace("ʼ", "'").replace("‘", "'")
        ws = set(_words(t2))
        uz = len(ws & _UZ_LAT_WORDS) + (1 if re.search(r"\b\w*[og]'\w*", t2) else 0)
        uz += min(2, sum(1 for w in ws if len(w) >= 5 and w.endswith(_UZ_SUFFIX)))
        en, tj, ru = len(ws & _EN_WORDS), len(ws & _TJ_LAT_WORDS), len(ws & _RU_LAT_WORDS)
        best = max(uz, en, tj, ru)
        if best == 0:
            return fallback, "lat"
        if en == best and en > max(uz, tj, ru):
            return "en", "lat"
        if ru == best and ru > max(uz, tj):
            return "ru", "lat"                               # lotinda yozilgan rus — javob ruscha (kirillda)
        if tj > uz:
            return "tj", "lat"                               # lotinda yozilgan tojik — javob kirillda (TZ 3.1)
        return "uz", "lat"
    return fallback, "lat"


def lang_from_telegram(code: Optional[str]) -> Optional[str]:
    """Telegram interfeys tili → taxminiy til (tojik UI yo'q, shuning uchun ishonchsiz)."""
    c = (code or "").lower()[:2]
    return {"uz": "uz", "ru": "ru", "en": "en", "tg": "tj"}.get(c)


# «📋 Mening so'rovlarim» — mijoz o'z so'rovlari holatini ko'radi
MY: Dict[str, Dict[str, str]] = {
    "uz": {"title": "📋 <b>Sizning so'rovlaringiz</b>", "audit_done": "✅ Audit yakunlangan", "audit_on": "⏳ Audit davom etmoqda — «🚀 Auditni davom ettirish»",
           "wait": "⏳ navbatda — mutaxassis tez orada bog'lanadi", "staff": "👨‍💼 mutaxassis: {name}", "done": "✅ yakunlangan", "demo": "📅 Demo: {t}",
           "lead": "💼 Biznes auditi bo'yicha", "ticket": "🆘 «{p}»", "none": "Hozircha faol so'rovingiz yo'q. Savol bering yoki «🆘 Muammo» tugmasini bosing."},
    "ru": {"title": "📋 <b>Ваши заявки</b>", "audit_done": "✅ Аудит завершён", "audit_on": "⏳ Аудит не завершён — «🚀 Продолжить аудит»",
           "wait": "⏳ в очереди — специалист скоро свяжется", "staff": "👨‍💼 специалист: {name}", "done": "✅ завершено", "demo": "📅 Демо: {t}",
           "lead": "💼 По аудиту бизнеса", "ticket": "🆘 «{p}»", "none": "Активных заявок пока нет. Задайте вопрос или нажмите «🆘 Проблема»."},
    "tj": {"title": "📋 <b>Дархостҳои шумо</b>", "audit_done": "✅ Аудит анҷом ёфт", "audit_on": "⏳ Аудит идома дорад — «🚀 Идомаи аудит»",
           "wait": "⏳ дар навбат — мутахассис ба зудӣ тамос мегирад", "staff": "👨‍💼 мутахассис: {name}", "done": "✅ анҷом ёфт", "demo": "📅 Намоиш: {t}",
           "lead": "💼 Оид ба аудити тиҷорат", "ticket": "🆘 «{p}»", "none": "Ҳоло дархости фаъол надоред. Савол диҳед ё «🆘 Мушкилот»-ро пахш кунед."},
    "en": {"title": "📋 <b>Your requests</b>", "audit_done": "✅ Audit completed", "audit_on": "⏳ Audit in progress — «🚀 Continue the audit»",
           "wait": "⏳ in the queue — a specialist will contact you soon", "staff": "👨‍💼 specialist: {name}", "done": "✅ completed", "demo": "📅 Demo: {t}",
           "lead": "💼 Business audit", "ticket": "🆘 «{p}»", "none": "No active requests yet. Ask a question or press «🆘 Problem»."},
}
