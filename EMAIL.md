# Сервис отправки сообщений (Email)

В проекте настроен сервис отправки email через SMTP. Используется для:

- **Верификация email** — после регистрации пользователю отправляется письмо со ссылкой для подтверждения адреса.
- **Сброс пароля** — при запросе сброса пароля генерируется токен, сохраняется в Redis, на email отправляется ссылка для смены пароля.

## Включение

По умолчанию отправка отключена (`EMAIL_ENABLED=false`). Чтобы включить:

```bash
export EMAIL_ENABLED=true
export SMTP_HOST=smtp.example.com
export SMTP_PORT=587
export SMTP_USER=your-user
export SMTP_PASSWORD=your-password
export SMTP_FROM=noreply@example.com
export SMTP_FROM_NAME="Family Budget"
export SMTP_USE_TLS=true
export FRONTEND_ORIGIN=https://app.example.com
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `EMAIL_ENABLED` | Включить отправку писем (`true`/`false`) | `false` |
| `SMTP_HOST` | Хост SMTP-сервера | `localhost` |
| `SMTP_PORT` | Порт (25, 465, 587 и т.д.) | `1025` |
| `SMTP_USER` | Логин SMTP (пусто — без авторизации) | — |
| `SMTP_PASSWORD` | Пароль SMTP | — |
| `SMTP_FROM` | Адрес отправителя | `noreply@localhost` |
| `SMTP_FROM_NAME` | Имя отправителя в письме | `Family Budget` |
| `SMTP_USE_TLS` | Использовать STARTTLS | `false` |
| `SMTP_TIMEOUT` | Таймаут подключения (сек) | `10` |
| `FRONTEND_ORIGIN` | Базовый URL фронта для ссылок в письмах | `http://localhost:5173` |

Для порта 465 используется неявный TLS (SSL). Для 587 обычно нужен `SMTP_USE_TLS=true`.

## Локальная разработка

Для проверки писем без реального SMTP можно использовать [MailHog](https://github.com/mailhog/MailHog) или [Mailpit](https://github.com/axllent/mailpit):

```bash
# Mailpit (одна команда)
docker run -d -p 8025:8025 -p 1025:1025 axllent/mailpit

# В .env
EMAIL_ENABLED=true
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_FROM=dev@localhost
FRONTEND_ORIGIN=http://localhost:5173
```

Письма будут видны в веб-интерфейсе Mailpit: http://localhost:8025.

## API сервиса

Модуль: `services.email.sender`.

- **`email_service.send_email(to_email, subject, body_text, body_html=None)`** — отправить произвольное письмо.
- **`email_service.send_password_reset(to_email, reset_token, reset_link=None)`** — письмо со ссылкой для сброса пароля (ссылка по умолчанию: `{FRONTEND_ORIGIN}/reset-password?token=...`).
- **`email_service.send_verification(to_email, verify_token, verify_link=None)`** — письмо для подтверждения email (ссылка: `{FRONTEND_ORIGIN}/verify-email?token=...`).

При `EMAIL_ENABLED=false` вызовы отправки не выполняются, в лог пишется сообщение о пропуске.
