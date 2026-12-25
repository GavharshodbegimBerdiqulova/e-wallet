# E-Wallet: bajarish rejasi

TZ: [texnik-topshiriq.pdf](texnik-topshiriq.pdf)

**Belgilash:** `[ ]` qilinmagan, `[x]` bajarilgan (yonida sana: `✅ 2026-12-25`).
Qadam faqat tekshiruvdan o'tgandan keyin `[x]` bo'ladi.

**Har bir bosqich tartibi:** kod → test → qisqa tushuntirish → commit (hammasi `main` branch'ida).

---

## 0-bosqich. Tayyorgarlik

- [x] 0.1 Monorepo skeleti (papkalar, `Dockerfile`, `requirements.txt`) ✅ 2026-12-25
- [x] 0.2 `docker-compose.yml`, `docker-compose.dev.yml`, `.env.example`, `.gitignore` yozildi ✅ 2026-12-25
- [x] 0.3 Skelet commit qilindi ✅ 2026-12-25
- [x] 0.4 Docker Desktop o'rnatish ✅ 2026-12-25
- [ ] 0.5 `.env.example`dan `.env` yaratish
- [x] 0.6 `docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build` bilan tekshirish ✅ 2026-12-25 (asosiy compose fayli bilan)

## 1-bosqich. auth-service

### 1A. Asos
- [x] 1.1 `settings.py`: PostgreSQL, BCrypt, Simple JWT (access 15 daqiqa) ✅ 2026-12-25
- [x] 1.2 `User` modeli (email bilan) va `0001_initial` migratsiyasi ✅ 2026-12-25
- [x] 1.3 Servisni ko'tarish: `/health` va `/api/docs/` ochilishini tekshirish ✅ 2026-12-25

### 1B. Ro'yxatdan o'tish
- [x] 1.4 `RegisterSerializer`: email, parol (minimal uzunlik, parol javobda qaytmaydi) ✅ 2026-12-25
- [x] 1.5 `services.py`: `register_user()`, email kichik harfda, takroriy email rad etiladi ✅ 2026-12-25
- [x] 1.6 `views.py` va `urls.py`: `POST /api/v1/auth/register` ✅ 2026-12-25
- [x] 1.7 Test: muvaffaqiyatli, takroriy email, noto'g'ri ma'lumot, parol BCrypt'da saqlangan ✅ 2026-12-25

### 1C. Login va refresh
- [x] 1.8 `POST /api/v1/auth/login`: access va refresh token ✅ 2026-12-25
- [x] 1.9 `POST /api/v1/auth/refresh`: yangi access token ✅ 2026-12-25
- [x] 1.10 Test: login → refresh oqimi, noto'g'ri parol, yaroqsiz token (TZ talabi) ✅ 2026-12-25

### 1D. Joriy foydalanuvchi
- [x] 1.11 `GET /api/v1/users/me`: `X-User-Id` header bo'yicha (JWT'ni gateway tekshiradi) ✅ 2026-12-25
- [x] 1.12 Test: header bor, header yo'q, bunday foydalanuvchi yo'q ✅ 2026-12-25

### 1E. `user.registered` eventi
- [x] 1.13 `events.py`: `pika` orqali publish (`event_id`, `user_id`, `email`; xabar durable) ✅ 2026-12-25
- [x] 1.14 `transaction.on_commit()` orqali chaqirish ✅ 2026-12-25
- [x] 1.15 RabbitMQ o'chiq bo'lsa: ro'yxatdan o'tish buzilmaydi, xato log'ga yoziladi ✅ 2026-12-25
- [x] 1.16 Test: event commit'dan keyin bir marta chiqadi ✅ 2026-12-25

### 1F. Yakunlash
- [x] 1.17 Correlation ID'ni log'ga yozish ✅ 2026-12-25
- [x] 1.18 Swagger'da hamma endpoint to'g'ri ko'rinishini tekshirish ✅ 2026-12-25
- [ ] 1.19 Postman'da to'liq oqim, hamma testlar o'tadi

## 2-bosqich. wallet-service

- [x] 2.1 `Wallet` modeli: `user_id`, `email`, `balance` (tiyin, `BigIntegerField`, `CheckConstraint`) ✅ 2026-12-25
- [x] 2.2 `Transaction` va `IdempotencyRecord` modellari, migratsiya ✅ 2026-12-25
- [x] 2.3 `open_wallet()` service (takroriy chaqirilsa ikkinchi hamyon ochilmaydi) ✅ 2026-12-25
- [x] 2.4 Consumer: `user.registered` → hamyon; `ack` commit'dan keyin; yaroqsiz xabar DLQ'ga (eslatma: navbat hali yaratilmagan paytda chiqqan event yo'qoladi) ✅ 2026-12-25
- [x] 2.5 `GET /api/v1/wallets/my` ✅ 2026-12-25
- [x] 2.6 `Idempotency-Key` tekshiruvi (body boshqa bo'lsa 409) ✅ 2026-12-25
- [x] 2.7 `POST /api/v1/wallets/my/topup` ✅ 2026-12-25
- [x] 2.8 Transfer service: `atomic`, `id` tartibida `select_for_update()`, mablag' yetmasa 422 ✅ 2026-12-25
- [x] 2.9 `POST /api/v1/transfers` (email bo'yicha; o'ziga o'tkazish rad etiladi) ✅ 2026-12-25
- [x] 2.10 `GET /api/v1/wallets/my/transactions` (pagination, filtr) ✅ 2026-12-25
- [x] 2.11 Testlar: service va API ✅ 2026-12-25
- [x] 2.12 Test: 50 ta parallel transfer, qarama-qarshi yo'nalish (`TransactionTestCase`) ✅ 2026-12-25
- [x] 2.13 Test: idempotentlik ✅ 2026-12-25

**1-hafta nazorati:** register → login → top-up → transfer Postman'da ishlaydi.

## 3-bosqich. gateway

- [x] 3.1 So'rovni kerakli servisga uzatish (routing) ✅ 2026-12-25
- [x] 3.2 JWT tekshiruvi (register, login, refresh ochiq) ✅ 2026-12-25
- [x] 3.3 Mijoz yuborgan `X-User-Id`ni o'chirish, o'zinikini qo'shish ✅ 2026-12-25
- [x] 3.4 `X-Correlation-Id` yaratish va uzatish ✅ 2026-12-25
- [x] 3.5 CORS va servis ishlamayotgandagi xato javobi ✅ 2026-12-25
- [x] 3.6 Test: tokensiz 401, soxta `X-User-Id` o'tmaydi ✅ 2026-12-25

## 4-bosqich. Eventlar va notification-service

- [x] 4.1 wallet: `wallet.topup.completed` va `wallet.transfer.completed` (`on_commit`) ✅ 2026-12-25
- [x] 4.2 `Notification` va `ProcessedEvent` modellari, migratsiya ✅ 2026-12-25
- [x] 4.3 Consumer: `wallet.#`, `event_id` bo'yicha deduplikatsiya, `ack` commit'dan keyin ✅ 2026-12-25
- [x] 4.4 Yaroqsiz xabar DLQ'ga ✅ 2026-12-25
- [x] 4.5 `GET /api/v1/notifications/my` (o'qilgan/o'qilmagan filtri), o'qilgan deb belgilash ✅ 2026-12-25
- [x] 4.6 Test: takroriy event bitta bildirishnoma yaratadi ✅ 2026-12-25

**2-hafta nazorati:** gateway, RabbitMQ, notification ulangan; concurrency va idempotency testlari o'tadi.

## 5-bosqich. frontend

- [x] 5.1 `api.js`: `fetch`, token saqlash, avtomatik refresh, login'ga yo'naltirish ✅ 2026-12-25
- [x] 5.2 Register va login sahifalari ✅ 2026-12-25
- [x] 5.3 Dashboard: balans va oxirgi 10 tranzaksiya ✅ 2026-12-25
- [x] 5.4 Top-up sahifasi ✅ 2026-12-25
- [x] 5.5 Transfer sahifasi (tushunarli xato xabarlari) ✅ 2026-12-25
- [x] 5.6 Bildirishnomalar sahifasi ✅ 2026-12-25

## 6-bosqich. Yakunlash

- [ ] 6.1 README: diagramma, ishga tushirish, qarorlar va trade-off'lar, "Nimani qilmadim va nega"
- [ ] 6.2 Noldan `docker compose up` bilan butun tizimni tekshirish
- [x] 6.3 UI orqali to'liq oqim ✅ 2026-12-25
- [ ] 6.4 Himoya savollari (TZ 7-bo'lim)

**3-hafta nazorati:** UI tayyor, butun tizim ishga tushadi, himoyaga tayyor.

## Qo'shimcha funksiyalar (TZ'dan tashqari)

- [x] 7.1 Ism, familiya va profil rasmi (auth-service) ✅ 2026-12-25
- [x] 7.2 Hamyon raqami (wallet-service) ✅ 2026-12-25
- [x] 7.3 Qabul qiluvchini email yoki raqam bo'yicha qidirish ✅ 2026-12-25
- [x] 7.4 UI: profil sahifasi, transferda profil va tugma holati ✅ 2026-12-25

## Bonus (vaqt qolsa)

- [ ] Outbox pattern
- [ ] Refresh token rotation
- [ ] Kunlik transfer limiti
- [ ] Prometheus va Grafana
- [ ] Real-time bildirishnoma (SSE yoki WebSocket)
