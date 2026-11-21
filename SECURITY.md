# CORA AI — Xavfsizlik

Bu hujjat: nimani himoya qilamiz, qanday va qaysi test bilan isbotlangan, joylashtirishdan oldin nima qilish kerak, va **hali qolgan xavflar**.
Tekshirish: `python -m cora.doctor` · `pytest` · `bandit -r cora` · `pip-audit`

## 1. Nimani himoya qilamiz
| Aktiv | Nega muhim |
|---|---|
| Mijoz ma'lumoti (ism, telefon, biznes, suhbat) | shaxsiy/tijoriy sir |
| BITO akkaunti (CRM) | yolg'on lid, ma'lumot o'g'irlash |
| Telegram bot tokeni, Anthropic kaliti, Meta/BITO tokenlari | to'liq nazorat, pul sarfi |
| Admin panel | barcha suhbatlar, bilim bazasi (narxlar) |
| Bot obro'si va pul hisobi | spam/injection orqali zarar, token sarfi (denial-of-wallet) |

## 2. Nazorat jadvali
| Xavf | Himoya | Isbot (test) |
|---|---|---|
| Kalit/token log yoki xatoga tushishi | `redact()` + `RedactingFormatter` (traceback ham), httpx/telegram URL loglari o'chirilgan, Settings `repr` yashirin, Graph tokeni URL'da emas — sarlavhada | `test_security_core`: redact, formatter, repr · `test_security_app`: graph header |
| `.env` da izoh qiymat bo'lib qolishi (`KEY=  # izoh`) | kod `#` bilan boshlangan qiymatni bo'sh deb oladi; `doctor` aniqlaydi; token faqat `A-Za-z0-9._~-`, >=24 belgi | `test_dotenv_inline_comment…`, `test_weak_or_comment_admin_tokens…` |
| Diskdan ma'lumot o'qilishi | xabarlar, slotlar, ism, telefon, navbat **shifrlangan** (Fernet); kalit aylantirish (MultiFernet); fayl 0600, papka 0700 | `test_pii_is_encrypted_on_disk`, `test_key_rotation…`, `test_database_file…` |
| Bazani yashirincha o'zgartirish | audit-log HMAC zanjiri (kalitsiz qayta hisoblab bo'lmaydi); kunlik tekshiruv + menejerga ogohlantirish | `test_audit_chain_*` |
| SQL-injection | barcha qiymatlar parametrli; ustun nomlari oldindan qurilgan oq ro'yxatdan | `test_column_whitelist_and_sql_injection_attempts` · bandit: 0 topilma |
| Prompt-injection (mijoz matni) | mijoz matni `<client_message>` ma'lumot bloki, chegaradan chiqib bo'lmaydi; ko'rinmas/Unicode "tag" belgilar olib tashlanadi; state JSON'da `<`/`>` neytral | `test_user_text_cannot_break_out…`, `test_slot_values_cannot_close…` |
| Prompt/kalit/tool nomlari oqishi | nazoratchi: 6 so'zli prompt bo'laklari, token shakllari, ichki teglar → javob almashtiriladi, strike | `test_system_prompt_leak_is_blocked…`, `test_secrets_and_internals…` |
| Yolg'on narx/summa (gallyutsinatsiya) | tasdiqlanmagan pul summalari kesiladi; hisobni faqat kalkulyator qiladi | `test_guard_blocks_invented_money` |
| Tool'ni suiiste'mol | tool kirishi sxema bo'yicha tozalanadi; tool faqat JORIY suhbatga tegadi (model boshqa suhbat ID bera olmaydi) | `test_tools_are_scoped…`, `test_tool_boundary_fuzz…` |
| Injection bilan "A-lid" yasash | injection urinishi bo'lgan lid A bo'lmaydi + belgi; takror urinish → avtomatik blok | `test_injection_attempt_caps_tier…`, `test_repeated_injection_blocks…` |
| Xarajat hujumi | kunlik per-user limit, global token byudjeti, bir vaqtdagi LLM chaqiruvlar chegarasi, rasm/fayl/ovoz kvotalari, matn uzunligi | `test_daily_message_cap…`, `test_global_token_budget…`, `test_llm_concurrency…` |
| Spam, flood, haqorat | filtrlar + strike → 24 soatlik blok; bloklangan mijozga Claude chaqirilmaydi | `test_flood_leads_to_temporary_block`, `test_spam_and_abuse…` |
| Menejer huquqini olish | faqat menejer guruhi + (`MANAGER_USER_IDS` yoki guruh ADMINLARI); Telegram xatosi → rad (fail-closed); soxta callback rad etiladi (qat'iy format) | `test_manager_actions_need_allowlist…`, `test_forged_manager_callbacks…` |
| Menejerni ulash (username) | faqat `MANAGER_USERNAMES` dagi username, faqat shaxsiy chatda, faqat BIR marta; ulangach raqamli ID (username'ni boshqa odam egallasa ham huquq yo'q); hodisalar audit-logda | `test_owner_username_pairs_once…`, `test_username_cannot_be_taken_over…` |
| Menejer paneli: analitika / bildirishnoma / holat tugmalari | `an:` (davr), `ns:` (rejim) va yangi `mg:done/pend/back/show` — faqat menejer chati + ruxsat etilgan menejer; qat'iy oq ro'yxat va uzunlik; begona bosish rad + audit-log | `test_analytics_and_pending_are_manager_only…`, `test_notify_modes_silence_cards…`, `test_manager_callback_parser_is_strict_for_new_actions` |
| Mijozning @username/telefoni kartada | username qat'iy regex (`[A-Za-z][A-Za-z0-9_]{3,31}`), bazada **shifrlangan**; havolalar faqat tekshirilgan belgilardan quriladi (t.me / wa.me: faqat raqamlar) — HTML/havola in'ektsiyasi yo'q | `test_card_shows_telegram_username_and_whatsapp_link_and_stores_username_safely` |
| Mijoz "qotib qolishi" (mavjudlik) | menejer yo'q bo'lsa yolg'on va'da yo'q, suhbat davom etadi; muddati o'tgan/eski tugma qayta ishlashni to'xtatmaydi; operatorga javob bo'lmasa avtomatik davom | `test_operator_without_manager_never_freezes_the_client`, `test_stale_inline_button…`, `test_expired_callback_query…`, `test_handoff_not_answered_resumes…` |
| Bot begona guruhda | Support guruhi faqat **menejer** (raqamli ID) qo'shsa yoki guruhda `/start`/`/support` yozsa ulanadi; boshqa odam qo'shsa 15 daqiqa kutiladi (bu vaqtda hech narsa bermaydi), keyin chiqib ketadi; kanal — darhol; guruh ko'chsa (supergroup) ulanish saqlanadi | `test_bot_leaves_unknown_chats_keeps_manager_group_and_gives_strangers_a_grace_period`, `test_stranger_adding_the_bot…`, `test_support_group_follows_supergroup_migration` |
| Guruh yordamchisi | faqat Support/menejer guruhida; a'zo faqat **o'qish** buyruqlarini (`/help /analytics /pending /status`) ishlatadi — PII yo'q, faqat agregat raqam; `/settings /topic` va KP/rad etish — menejerning raqamli ID'si; kalit-so'z qoidalari (LLM yo'q), mention'siz faqat butun-xabar-so'z mosligi; per-user flood limiti va guruhda takror javob to'sig'i; xodim rasm/fayl/ovozi mijozga faqat kartaga **reply** bo'lsa va faqat Telegram mijoziga `copy_message` bilan boradi; begona guruhda hech qanday ma'lumot berilmaydi (faqat «menejer /start yozsin» ko'rsatmasi) | `tests/test_group_assistant.py` (22 test, jumladan haqiqiy PTB marshrutlash) |
| Support guruhi a'zosi nazorati | a'zo faqat operativ amallarni bosa oladi (olaman/suhbatga kirish/bog'lanildi/bajarildi); KP yuborish, rad etish, «Qayta yozish» — faqat menejerning raqamli ID'si; boshqa guruhdagi tugmalar rad + audit-log | `test_members_cannot_use_manager_only_actions_but_the_manager_can_inside_the_group` |
| Mijoz bahosi va sababi | `sr:<id>:<1-5>` qat'iy format, faqat xizmat egasi baholay oladi, bitta baho; sabab matni tozalanadi, **shifrlangan** saqlanadi va guruhga HTML-escape bilan yuboriladi | `test_only_the_owner_can_rate_and_forged_ratings_are_ignored`, `test_reason_is_stored_encrypted_and_html_is_escaped_in_reports` |
| Raqamsiz lid | telefon MAJBURIY: raqamsiz lid/operator so'rovi menejerga, guruhga, CRM/BITO'ga tushmaydi (`report_blocked_no_phone`); operator avval raqam so'raydi; Claude `finish_audit` raqamsiz rad etiladi | `test_report_without_a_phone_is_blocked_everywhere`, `test_operator_request_without_a_phone_asks_for_the_number_and_reaches_nobody` |
| Zararli fayl (Excel) | kengaytma/hajm oq ro'yxati, zip-bomba/yo'l tekshiruvi, qator chegarasi, defusedxml, formulalar bajarilmaydi, fayl nomi tozalanadi | `test_zip_bomb…`, `test_row_cap_and_filename_injection` |
| Admin panelga hujum | yopiq tokenli kirish (URL'da emas), tasodifiy sessiya, CSRF, Origin tekshiruvi, 5 xato → 15 daq qulf, CSP/XFO/nosniff/no-store, Host tekshiruvi (DNS-rebinding), so'rov hajmi/IP limiti, to'liq HTML-escape | `test_admin_login_session_csrf_and_kb`, `test_brute_force_lockout…`, `test_dns_rebinding…`, `test_request_size_limit…` |
| Meta webhook soxtalashtirish | HMAC imzo (doimiy vaqt), takroriy `mid` e'tiborsiz, begona ID rad | `test_meta_signature_and_parsing` |
| BITO'ga suiiste'mol | **faqat 4 vosita** (o'qish/yaratish); o'chirish/tahrirlash kodda mavjud emas; faqat HTTPS; LLM BITO'ga tegmaydi; ma'lumot tozalanadi; takroriy yozuv yo'q; circuit breaker | `test_bito.py` (17 test) |
| Mijoz ma'lumotini o'chirish | `/delete` darhol hammasini o'chiradi; BITO yozuvlari uchun menejerga ID'lar bilan ogohlantirish (bot o'chira olmaydi) | `test_erasure_reports_bito_ids…` |
| Ma'lumotni ortiqcha saqlash | `RETENTION_DAYS` (365) dan keyin avtomatik o'chirish | `test_retention_purge…` |
| Sirning repoga tushishi | `.gitignore`, `doctor` kod/hujjatni skanerlaydi va git'da `.env` ni tekshiradi | `test_real_repo_has_no_secrets_committed` |

## 3. Joylashtirishdan oldin (checklist)
1. `python -m cora.doctor` — hamma ❌ yo'qolsin.
2. **Python 3.12+** (loyihada o'rnatilgan) va `pip install -r requirements.lock`; `.venv/bin/python -m pip_audit` toza bo'lsin.
3. `.env` ni zaxiralang (ayniqsa `CORA_ENC_KEY` — yo'qolsa ma'lumot qaytmaydi) va faqat egasi o'qisin (`chmod 600`).
4. Internetga **faqat TLS-proksi** orqali chiqing; bot `127.0.0.1` da qoladi (`WEBHOOK_HOST` standarti). Namuna (Caddy):
   ```
   cora.sizning-domen.uz {
       handle /webhook/meta { reverse_proxy 127.0.0.1:8080 }
       handle /admin*       { reverse_proxy 127.0.0.1:8080 }   # imkon bo'lsa IP bo'yicha ham cheklang
       handle               { respond 404 }
   }
   ```
   `.env`: `PUBLIC_BASE_URL=https://cora.sizning-domen.uz`, `TRUST_PROXY=1`. (Namuna hujjat sifatida; sinalmagan.)
5. Serverda: alohida foydalanuvchi, xavfsizlik devori (faqat 443), avtomatik OS yangilanishlari, diskni shifrlash. systemd uchun: `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ReadWritePaths=<data papkasi>`, `PrivateTmp=yes`, `User=cora`.
6. Telegram: BotFather → `/setjoingroups` ni **Enabled** qoldiring (Support guruhiga qo'shish uchun; begona guruhdan bot o'zi 15 daqiqada chiqib ketadi). `/setprivacy` — Enabled qolsa ham bot ishlaydi (buyruq, @mention, reply); guruhdagi hamma xabarni ko'rishi uchun Support guruhida botni **admin** qiling. `MANAGER_USER_IDS` ni to'ldiring.
7. BITO: bot tokenini **faqat yaratish/o'qish** huquqi bilan so'rang (qarang: 5-bo'lim). `python -m cora.bito_check` (faqat o'qish).
8. Bazani muntazam zaxiralang (shifrlangan holda qoladi) va tiklashni sinab ko'ring.

## 4. Token sizib chiqsa (incident)
| Nima | Qiling |
|---|---|
| Telegram bot tokeni | BotFather → `/revoke` → yangi token `.env` ga → botni qayta ishga tushiring |
| Anthropic kaliti | Console'da kalitni o'chiring/yangisini oling → `.env` |
| `ADMIN_TOKEN` | `.env` da qiymatni o'chirib qoldiring → ishga tushganda yangisi avtomatik yaratiladi |
| `CORA_ENC_KEY` | **Eski kalitni o'chirmang**: `CORA_ENC_KEY=YANGI,ESKI` qiling (yangi yozuvlar yangi kalit bilan, eskilari o'qiladi); keyin eski ma'lumotni qayta shifrlab, ESKI ni olib tashlang |
| BITO / Meta / webhook tokeni | manbada bekor qiling, yangisini `.env` ga yozing |
| Audit-log buzilgan degan ogohlantirish | serverni izolyatsiya qiling, bazaga kim kirganini tekshiring, kalitlarni almashtiring |
Barcha loglar tokenlarni avtomatik yashiradi, lekin **tarixiy** loglarda (eski versiya) qolgan bo'lishi mumkin — tozalang.

## 5. Qoldiq xavflar (halol ro'yxat)
1. **Kutubxona zaifliklari doimiy kuzatuvni talab qiladi.** 2026-11-21 da Python 3.9 → **3.12** ga o'tildi va hamma kutubxona yangilandi (aiohttp 3.14, Pillow 13, anyio, python-dotenv, urllib3…): `pip-audit` — **zaiflik topilmadi**, 378 test o'tdi. Lekin yangi zaifliklar muntazam chiqadi: **oyiga bir marta** `.venv/bin/python -m pip_audit` ni ishga tushiring va `requirements.lock` ni yangilang (`uv pip compile requirements.txt -o requirements.lock`). Eski Python 3.9 muhiti `.venv39-backup` da (qaytish uchun; keraksiz bo'lsa o'chiring). Veb-server baribir faqat `127.0.0.1` da; webhook'ni internetga ochishdan oldin TLS-proksi va yangi `pip-audit` shart.
2. **Prompt-injection 100% yo'q qilinmaydi** (hech bir tizimda). Shuning uchun ko'p qatlam: ma'lumot/ko'rsatma ajratish, tool'larning tor doirasi, nazoratchi, strike/blok va **inson tasdig'i** (KP mijozga faqat menejer tasdig'i bilan; BITO'ga LLM emas, deterministik kod yozadi). Mijoz yolg'on gapirishi (masalan byudjet) — texnik emas, biznes xavfi.
3. **BITO tokeni kengligi.** Bot kodi faqat 4 vositani chaqiradi, lekin token o'zi ko'proq qila olishi mumkin. Imkon bo'lsa BITO'da cheklangan (yaratish/o'qish) token so'rang. Bot BITO yozuvlarini o'chira/tahrirlay olmaydi (ataylab), shuning uchun "sinov lid" va `/delete` so'rovlari BITO'da **qo'lda** tozalanadi.
4. **Telegram/Meta serverlari xabarlarni ko'radi** (bot chatlari end-to-end shifrlanmagan). Maxfiy hujjatlarni (parol, karta) botga yubormaslikni mijozga eslatish tavsiya etiladi.
5. **Ovozli xabar (STT)** yoqilsa, ovoz fayli OpenAI'ga yuboriladi. Siyosatingizga mos kelmasa `OPENAI_API_KEY` ni bermang.
6. **Audit-log qisqartirilishi** (oxirgi qatorlarni o'chirish) zanjir bilan aniqlanmaydi; tashqi (WORM/syslog) nusxa tavsiya etiladi.
7. **Bitta serverli SQLite** — yuqori yuklama/ko'p instansiya uchun PostgreSQL kerak (interfeys shunga tayyor).
8. **Menejerni ulash oynasi:** `MANAGER_USERNAMES` berilgan, lekin hali hech kim /start bosmagan davrda shu username egasi menejer bo'ladi. Username'lar Telegram'da noyob, shuning uchun amalda faqat egasi; baribir bot ishga tushgach darhol o'zingiz /start bosing.
9. Joylashtirish namunalari (Caddy, systemd) hujjat sifatida; real serverda sinalmagan. Meta, BITO, Telegram, Anthropic bilan **jonli** aloqa bu muhitda sinalmagan (testlar soxta serverlar bilan).
