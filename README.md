# CORA AI — BITO bo'yicha Jarvis savdo-audit bot

Telegram (va Instagram/Messenger) orqali mijoz bilan 4 tilda (tojik, rus, o'zbek, ingliz) suhbatlashib biznesini audit qiladi, lidni baholaydi va
**lidlarni BITO akkauntiga** (mijoz + buyurtma «Yangi» + vazifa) tushiradi. Claude suhbatni yuritadi; hisob, skoring, filtr, hisobot, BITO yozuvi — **deterministik kod**.
Narx/muddat/keys faqat `data/admin_kb.json` dan — bot o'ylab topmaydi. **Xavfsizlik** birinchi o'rinda: [SECURITY.md](SECURITY.md).

## Tez boshlash
```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.lock   # Python 3.12+ (aniq versiyalar; yoki: -r requirements.txt)
cp .env.example .env && chmod 600 .env       # TELEGRAM_BOT_TOKEN ni to'ldiring (qolganlari ixtiyoriy)
scripts/botctl.sh start                      # ishga tushirish   (stop | restart | status | logs | follow | check)
.venv/bin/python -m pytest -q tests          # 378 test
```
Birinchi ishga tushganda `CORA_ENC_KEY` (shifrlash) va `ADMIN_TOKEN` avtomatik yaratiladi — **`.env` ni zaxiralang**. Ishga tushirishda `doctor` xavfsizlikni tekshiradi (❌ bo'lsa bot ishga tushmaydi).
Kompyuter yoqilganda avtomatik ishga tushirish (macOS): `scripts/launchd.sh install`. `botctl.sh` Mac'ni bot ishlayotganda uxlatmaydi (`caffeinate`), lekin **noutbuk qopqog'i yopilsa yoki o'chsa bot to'xtaydi** — 24/7 uchun server (VPS) tavsiya etiladi.

## Rejimlar
| Rejim | Qachon | Nima qiladi |
|---|---|---|
| 🧠 **Jarvis** (Claude) | `ANTHROPIC_API_KEY` bor | erkin suhbat, 4 tilda, tool-calling, savdo texnikalari |
| 🧩 **Shablon** | kalit yo'q yoki `CORA_MODE=template` | tugmali audit (13 savol, 4 til): hisob, skoring, PDF, hisobot — Claude'siz |
| 🛟 **Zaxira** | Claude ishlamay qolsa / byudjet tugasa | Jarvis avtomatik shablonga o'tadi, yig'ilgan javoblar qayta so'ralmaydi |
Kalitni `.env` ga yozib `scripts/botctl.sh restart` — Jarvis rejimi yoqiladi (qo'shimcha sozlash kerak emas). `/status` (menejer chatida) joriy rejimni ko'rsatadi.

## Hisobotlar Telegram'da menejerga (BITO shart emas)
`.env`: `MANAGER_USERNAMES=khalix_cvo`. Shu username egasi botga **/start** bossa — avtomatik **menejer** sifatida ulanadi va hammasi **shaxsiy chatiga** keladi.
Ulangandan keyin menejer **raqamli ID** bo'yicha tanib olinadi (username'ni keyin boshqa odam egallasa ham huquq bermaydi); ulanish qayta ishga tushganda saqlanadi.
Jamoa uchun alohida guruh: `MANAGER_CHAT_ID=-100…`. Shaxsiy chatda botni mijoz sifatida ham sinash mumkin: kartaga *reply* qilmagan oddiy xabar = mijoz xabari.

**Har mijoz = BITTA karta** (to'liq ma'lumot: biznes, muammolar, yo'qotish, byudjet, ball, demo; **Telegram @username** va **WhatsApp havolasi (wa.me)** — Tojikistonda mijoz bilan eng oson bog'lanish yo'llari).
Karta holati: **⏳ KUTILMOQDA → ✋ Olgan: ism → ✅ BAJARILDI** (yoki ❌ Rad etilgan + sabab). Tugmalar kartaning *o'zida* ishlaydi (yangi xabar yo'q, karta joyida yangilanadi):
`✋ Olaman` · `✅ Bajarildi` · `💬 Suhbatga kirish` · `✍️ Qayta yozish` · `📄 KP` · `❌ Rad etish` (sabab tugmalari) · `↩️ Kutilmoqdaga qaytarish`.
Kartaga **reply** qilsangiz — matn mijozga boradi, bot to'xtaydi va lid sizga biriktiriladi. Mijoz yozganlari hech kim olmagan suhbatda 12 soniya ichida BITTA xabarga yig'iladi, mijozga «yetkazildi» belgisi boradi.
Qisman karta (operatorga o'tdi) keyin to'liq auditga aylansa — eskisi o'chiriladi, yangisi keladi (chatda bitta qoladi). Bajarilgan lidga mijoz yana operator so'rasa — karta qayta ochiladi.

| Buyruq (menejer chatida) | Nima qiladi |
|---|---|
| `/analytics` (`/stats`) | Bugun · 7 kun · 30 kun · Hammasi: suhbat/audit/lidlar (A·B·C), kutilmoqda/bajarildi/rad, o'rtacha olish va bajarish vaqti, **A-lid 15 daqiqa SLA**, sohalar, shaharlar, muammolar, tizim, byudjet, muddat, kanal, til, baho, menejerlar |
| `/pending` | Kutilayotgan lidlar ro'yxati (`#raqam` tugmasi shu mijoz kartasiga olib boradi) |
| `/settings` | **Bildirishnoma rejimi**: 🔔 har lid ovozli · 🟢 faqat A-lid va operator so'rovi ovozli (qolganlari ovozsiz, karta baribir chatda turadi) · 🌙 hammasi ovozsiz (kunlik xulosa 19:00) |
| `/status` | Bot rejimi, bugungi hisobotlar, CRM navbati |
Kunlik xulosa (19:00) — analitika + kutilayotganlar BITTA xabarda.

**Support guruhi (operatorlar jamoasi).** Guruh yarating → botni qo'shing (**menejer** qo'shsa avtomatik ulanadi; boshqa akkaunt qo'shsa menejer guruhda **/start** yozadi — 15 daqiqa kutiladi, bo'lmasa bot chiqib ketadi).
Ulangach hamma narsa guruhga ham tushadi: har yangi lid kartasi, **operator so'rovlari** (ovozli), mijoz xabarlari. Guruh a'zolari `Men olaman` · `Suhbatga kirish` · `Bog'lanildi` · `Bajarildi` tugmalarini bosadi va kartaga/mijoz xabariga **reply** qilib mijozga yozadi;
**KP yuborish, rad etish, «Qayta yozish» faqat menejerga**. Forum-guruhda hammasi «General»ga; kerak bo'lsa mavzu tanlanadi: kerakli mavzuda `/topic leads` · `/topic operator` · `/topic ratings` (hammasini qaytarish: `/topic off`). `/pending` — kutilayotganlar; `/support` — ulash/holat.
Guruhni **yopiq (faqat taklif bilan)** qiling: a'zolar mijoz ma'lumotini ko'radi.

**Guruhda bot TO'LIQ javob beradi** (Support guruhi va menejer guruhi). Hamma a'zo (o'qish): `/help` · `/analytics` · `/pending` · `/status`; faqat menejer: `/settings` · `/topic` · KP/rad etish. Javob **o'sha mavzuda va o'sha xabarga reply** bo'lib keladi; oddiy a'zo menejer buyrug'ini bossa jim qolmaydi — «🔒 faqat menejer» deydi.
Botga yozish usullari: `@cora_tj_bot kutilayotganlar` · `@cora_tj_bot statistika 7 kun` · `@cora_tj_bot #12` (lid kartasiga o'tkazadi) · `holat` · `yordam` · `salom` — yoki botning o'z xabariga **reply**. Tillar: o'zbek, rus, tojik, ingliz.
**Mention'siz** faqat BUTUN xabar ma'lum so'zlardan iborat bo'lsa javob beradi («pending», «статистика сегодня», «holat»…): xodimlarning o'zaro gapiga aralashmaydi, salomga 5 daqiqada bir marta.
**Rasm/fayl/ovoz ikki tomonlama:** kartaga rasm, fayl, PDF yoki ovozli xabar bilan **reply** → mijozga aslicha boradi (matn bilan bir xil: bot to'xtaydi, lid sizga biriktiriladi); operator rejimidagi mijoz yuborgan rasm/fayl/ovoz ham shu guruhga tushadi (kartaga reply bo'lib).
**Bot hamma xabarni ko'ra oladimi?** Telegram maxfiylik rejimida bot faqat `/buyruq`, `@mention` va o'ziga reply'ni ko'radi. Guruhdagi hamma xabarni ko'rishi uchun botni guruh **admini** qiling (yoki @BotFather → `/setprivacy` → Disable va botni qayta qo'shing) — bot buni o'zi tekshiradi va `/help`, `/status` hamda ulanish xabarida aytadi. Admin qilinganda «Rahmat» deb yozadi.
Ulanmagan (begona) guruhda `/start` yozilsa bot jim turmaydi: «menejer akkauntidan `/start` yozing» deydi (1 daqiqada bir marta). Guruhda `/` bosilganda buyruqlar menyusi chiqadi.

**Operator xizmati va baho.** Operator so'rovida karta tugmasi `📞 Bog'lanildi`: bosilishi bilan mijozga «Operatorimiz siz bilan bog'landi, qanday baholaysiz?» va 1–5 ⭐ tugmalari boradi. Baho kelishi bilan **darhol** guruhga (va menejerga): kim kim bilan bog'landi, necha daqiqada, qanday baholandi.
**1–2 ⭐ bo'lsa** mijozdan sabab so'raladi («o'zimizni yanada yaxshilash uchun») va sabab ham guruhga yoziladi (shifrlangan saqlanadi). Karta holati: `✅ BOG'LANILDI · 👤 xodim · ⭐⭐⭐⭐ 4/5 · ⏱ 7 daq`. `/analytics` da «🆘 Operator xizmati»: bog'lanish tezligi, o'rtacha baho, past baholar, xodimlar.

**📱 Telefon raqami MAJBURIY.** Raqamsiz lid menejerga, Support guruhiga, CRM/BITO'ga **umuman tushmaydi**. Mijoz «operator» desa (imlo xatosi bilan ham: «opertor», «aperator») va raqami yo'q bo'lsa — operator ulanmaydi, avval raqam so'raladi (kontakt tugmasi yoki +992… yozib); raqam kelishi bilan so'rov bajariladi.
Audit ham raqamsiz tugamaydi («yo'q», «keyinroq» o'tkazib yubormaydi); Claude rejimida `finish_audit` raqamsiz rad etiladi; 30 daqiqa jim turgan raqamsiz suhbat hisobotga olinmaydi.

**Salomlashuv:** mijoz ismini aytgach bot ism bilan salomlashadi — «Salom, Rustam!» (ruscha «Здравствуйте, Рустам!», tojikcha «Салом, Рустам!»).

**Mijoz qotib qolmasin:** menejer ulanmagan/javob bermagan bo'lsa bot *yolg'on va'da bermaydi* — «operatorlar band, so'rovingiz qayd etildi» deydi va auditni davom ettiradi
(operator so'rovi CRM/BITO'ga baribir yoziladi, kartada «🙋 operator so'ragan» belgisi). Operator so'ragan mijozga `HANDOFF_TIMEOUT_MIN` (15) daqiqa hech kim javob bermasa — bot o'zi davom etadi.
Bot qayta ishga tushgandan keyin bosilgan eski tugma yoki muddati o'tgan tugma ham javobsiz qolmaydi — joriy savol qayta yuboriladi.

**Pul formati:** har bir summa OLDIDA valyuta belgisi — dollar: `$500–1 500`, somoni: `Somoni 2 000` (ruscha `Сомони`, tojikcha `Сомонӣ`). Tugmalar, xabarlar, menejer kartasi, PDF audit/KP, analitika va BITO izohi hammasi shunday (`cora/money.py`); Claude rejimida model "500$" yoki "45 600 somoni" yozsa ham javob avtomatik to'g'rilanadi.

**Boshlanish tili:** bot ochilganda ko'rinadigan tavsif va `/start` salomlashuvi **har doim tojik + rus** (mijozning Telegram tili inglizcha/o'zbekcha bo'lsa ham). Tugmalar: `🚀 Шурӯъ` (tojikcha) · `🚀 Начнём` (ruscha) · `O'zbekcha` · `English`.

## Lidlar BITO'ga tushishi
Har lid hisoboti (A/B/C, operatorga o'tish) navbatga (outbox) tushadi va BITO'ga yoziladi: **mijoz** (telefon bo'yicha qidiriladi — takror yaratilmaydi) → **buyurtma** (holat «Yangi», mas'ul navbat bilan) → **vazifa** (qo'ng'iroq) + demo bo'lsa **uchrashuv vazifasi**. Keyingi hodisalar (operator so'radi, demo band) yangi vazifa bo'lib qo'shiladi (bot tahrirlay olmaydi).
Format haqiqiy BITO akkauntida tekshirilgan. Bot **faqat 4 ta vositani** chaqiradi (telefon qidirish, mijoz/buyurtma/vazifa yaratish); o'chirish va tahrirlash kodda yo'q.

`.env` (ID lar akkauntingizdan topilgan, `BITO_*`): `BITO_ORGANIZATION_ID`, `BITO_RESPONSIBLE_IDS`, `BITO_TASK_FOLLOWUP_TYPE_ID`, `BITO_TASK_MEETING_TYPE_ID`, `BITO_SALE_ORDER_STATE=new`.
**Faqat ikkita narsa yetishmaydi:** `BITO_MCP_URL` (https) va `BITO_API_TOKEN` — BITO sozlamalaridan/yordamidan oling.
```bash
.venv/bin/python -m cora.bito_check                    # FAQAT O'QISH: ulanish va token tekshiriladi, hech narsa yaratilmaydi
.venv/bin/python -m cora.bito_check --send-test-lead   # "[CORA TEST]" lid yaratadi (BITO'da qo'lda o'chirasiz)
BITO_DRY_RUN=1                                          # BITO'ga yozmasdan sinash
```
Qo'shimcha: `CRM_WEBHOOK_URL` — boshqa dasturga ham yuborish uchun universal webhook (imzolangan JSON, `idempotency_key` bilan; 8 marta qayta uriniladi).

## Tuzilma
| Fayl | Vazifa |
|---|---|
| `cora/brain.py`, `prompts.py` | Claude tool-loop, Jarvis shaxsiyati, nazoratchi (summa/prompt/kalit oqishi), limitlar |
| `cora/template_brain.py`, `factory.py` | Claude'siz tugmali audit (4 til), rejim tanlash va zaxira |
| `cora/profile.py`, `scripts/` | bot tavsifi/menyusi (4 til), `botctl.sh`, `launchd.sh` |
| `cora/calculator.py`, `scoring.py`, `filters.py` | ROI/payback (LLM hisoblamaydi), 0–100 skoring + BANT, spam/injection |
| `cora/bito.py`, `crm.py`, `bito_check.py` | BITO sink (MCP/HTTPS, oq ro'yxat), outbox, webhook, ulanish tekshiruvi |
| `cora/bot.py`, `meta.py`, `server.py` | Telegram, Instagram/Messenger, admin panel + webhook serveri |
| `cora/store.py`, `secure.py` | shifrlangan SQLite, audit zanjiri, sirlarni yashirish, kirishni tozalash |
| `cora/doctor.py` | xavfsizlik tekshiruvi |
| `cora/report.py`, `docs.py`, `ics.py`, `stt.py` | menejer kartasi/PDF/KP, Excel tahlili, kalendar, ovoz (Whisper) |
| `cora/analytics.py` | menejer analitikasi (`/analytics`, `/pending`, kunlik xulosa) — hamma raqam bazadan |
| `data/admin_kb.json` | **narx, muddat, keys, koeffitsientlar** (admin paneldan tahrirlanadi; `null` = bot aytmaydi) |

## Admin panel
`.env` da `ADMIN_TOKEN` (avtomatik) → `http://127.0.0.1:8080/admin` → kirish formasi. KPI (TZ maqsadlari bilan), lidlar (shifrlangan ism/slotlar bo'yicha qidiruv), suhbat, menejer sifatida yozish, yutildi/yutqazildi, bilim bazasi (sxema tekshiruvi bilan), **Xavfsizlik** sahifasi (audit yaxlitligi, bloklanganlar, hodisalar, token sarfi, CRM navbati).
Internetga faqat TLS-proksi orqali chiqaring (SECURITY.md).

## Cora to'ldirishi kerak
1. `data/admin_kb.json`: narxlar, joriy etish muddati, soliq/fiskal, keyslar, `costs`, `labor`, `reduction_k` (`approved: true`), `benchmarks`. Tasdiqlanmaguncha bot ROI/narxni **aytmaydi**.
2. Tojik matnlari (`i18n.py`, `knowledge.py`) — ona tili muharriri tekshirsin; glossariy (~30 atama) kengaytirilsin.

## Hali qilinmagan / sinalmagan
- **Jonli sinalgan**: Telegram'ga ulanish (token, polling, bot profili). **Sinalmagan**: Claude (kalit yo'q), BITO (MCP URL/token yo'q), Meta, STT — testlar soxta serverlar bilan (378 test). BITO yozuv *formati* haqiqiy akkauntda tekshirilgan.
- Meta: App Review kerak; rasm/ovoz/fayl qabul qilinmaydi, PDF yuborilmaydi.
- **WhatsApp:** hozircha faqat kartada mijoz raqami bo'yicha `wa.me` havolasi. To'liq WhatsApp kanali (Meta WhatsApp Cloud API — Instagram/Messenger shlyuzi bilan bir xil asosda) — keyingi bosqich; uchun WhatsApp Business akkaunt va alohida raqam kerak.
- II qism: ML skoring (300+ yopilgan lid), haftalik o'rganish agenti, demo-sandbox, onboarding, RAG/pgvector, React admin, PostgreSQL.
- **Python 3.12** (2026-11-21 dan): kutubxonalar yangilandi, `pip-audit` — zaiflik topilmadi. Har oy `.venv/bin/python -m pip_audit` ni qayta ishga tushiring.
  Tizimga tegmasdan o'rnatish (macOS): `pip install uv` → `UV_PYTHON_INSTALL_DIR=.uv-python uv python install 3.12` → `uv venv --seed --python .uv-python/cpython-3.12*/bin/python3.12 .venv` → `uv pip install -r requirements.lock`.
