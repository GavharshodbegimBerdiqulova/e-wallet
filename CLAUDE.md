# E-Wallet

Intern topshirig'i: mikroservis arxitekturasidagi elektron hamyon. Monorepo.
TZ: `docs/texnik-topshiriq.pdf`. Ziddiyat bo'lsa, TZ ustun.

## Ishlash uslubi
- Daraja junior: eng sodda yechim. Repository qatlami, umumiy kutubxona, Clean Architecture, ortiqcha infratuzilma qo'shilmaydi.
- Javob va tushuntirishlar o'zbek tilida (lotin). Muallif kodni himoyada o'zi tushuntiradi, shuning uchun har bir qarorning sababini qisqa ayting.
- Bir vaqtda bitta kichik vazifa.

## Arxitektura
- `gateway`: JWT tekshiradi, `X-User-Id` va `X-Correlation-Id` qo'shadi. Bazasi yo'q.
- `auth-service`, `wallet-service`, `notification-service`: har biri alohida Django loyiha va alohida PostgreSQL.
- `auth` --`user.registered`--> `wallet` --`wallet.#`--> `notification` (RabbitMQ, `pika`).
- `frontend`: oddiy HTML/CSS/JS, Nginx. Faqat gateway'ga murojaat qiladi.

## Buzilmaydigan qoidalar
- Servis boshqa servisning bazasiga ulanmaydi va kodini import qilmaydi.
- Pul tiyinda, `BigIntegerField`. `float` va `decimal` ishlatilmaydi.
- Balans manfiy bo'lmaydi (DB `CheckConstraint`), mablag' yetmasa 422.
- Transfer bitta `transaction.atomic()` ichida; hamyonlar `id` tartibida `select_for_update()` bilan qulflanadi.
- Top-up va transfer'da `Idempotency-Key` majburiy; kalit bir xil, body boshqa bo'lsa 409.
- Event `transaction.on_commit()` orqali chiqariladi. Consumer `ack`'ni commit'dan keyin yuboradi, event ID bo'yicha deduplikatsiya qiladi, yaroqsiz xabar DLQ'ga ketadi.
- Gateway mijoz yuborgan `X-User-Id`'ni o'chiradi. Ichki servis portlari tashqariga ochilmaydi (`docker-compose.dev.yml` faqat lokal sinov uchun).

## Kod tuzilishi
`views.py` faqat request/response, biznes mantiq `services.py`'da.

## Buyruqlar
```bash
docker compose up --build
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build   # portlar 8001-8003
docker compose run --rm wallet-service python manage.py test
docker compose run --rm wallet-service python manage.py makemigrations
```
Testlar PostgreSQL'da ishlaydi (SQLite emas). Concurrency testi `TransactionTestCase` bilan.

`makemigrations` natijasi konteyner ichida qolmasligi uchun: `docker compose run --rm -v ./wallet-service:/app wallet-service python manage.py makemigrations`.

## Git
Feature branch, mayda va mazmunli commit'lar, merge request. `.env` commit qilinmaydi.
