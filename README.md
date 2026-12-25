# E-Wallet

Monorepo, mikroservis arxitekturasi.

```
UI -> Gateway -> auth-service / wallet-service / notification-service
auth-service --user.registered--> RabbitMQ --> wallet-service
wallet-service --wallet.#--> RabbitMQ --> notification-service
```

## Ishga tushirish

```bash
docker compose up --build
```

- UI: http://localhost:3000
- Gateway: http://localhost:8000
- RabbitMQ: http://localhost:15672

## Qabul qilingan qarorlar

TODO

## Nimani qilmadim va nega

TODO

## Hujjatlar

[docs/](docs/) papkasida.
# e-wallet
