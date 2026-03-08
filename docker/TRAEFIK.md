# Traefik: JWT, Google OAuth, реальный IP, рейт-лимит

В проекте настроен **Traefik v3** как обратный прокси перед FastAPI с:

- **Плагин JWT** — проверка Bearer JWT на уровне прокси (опционально).
- **Плагин Google OIDC** — аутентификация через Google OAuth (опционально).
- **Реальный IP клиента** — через `X-Forwarded-For` / `X-Real-IP` и `forwardedHeaders.trustedIPs`.
- **Рейт-лимит по реальному IP** — встроенный middleware `rateLimit` с `sourceCriterion.ipStrategy.depth: 1`.

## Запуск

```bash
# Из корня проекта
docker compose -f docker/docker-compose.yml up -d

# API через Traefik
curl http://localhost/api/health
curl http://localhost/api/auth/login -X POST -H "Content-Type: application/json" -d '{"email":"...","password":"..."}'

# Прямой доступ к приложению (порт 8000)
curl http://localhost:8000/api/health

# Dashboard Traefik (если включён)
# Добавьте в hosts: 127.0.0.1 traefik.localhost
open http://traefik.localhost:8080/dashboard/
```

## Файлы

| Файл | Назначение |
|------|------------|
| `docker/traefik.yml` | Статическая конфигурация: entrypoints, trusted IPs, подключение плагинов JWT и Google OIDC. |
| `docker/dynamic/middlewares.yml` | Middlewares: рейт-лимит по IP, JWT (плагин), Google OIDC (плагин), цепочка `api-chain`. |
| `docker/docker-compose.yml` | Сервисы Traefik и FastAPI, лейблы роутеров и middlewares. |

## Реальный IP клиента

- В **Traefik**: для entrypoints заданы `forwardedHeaders.trustedIPs` (локальные и частные сети). Traefik подставляет заголовки `X-Forwarded-For` и при необходимости `X-Real-IP`.
- В **бэкенде**: используется `utils.client_ip.get_client_ip(request)` — читается первый IP из `X-Forwarded-For`, иначе `X-Real-IP`, иначе `request.client.host`. На нём строится рейт-лимит (логин, refresh).

Если перед Traefik стоит ещё один прокси (CDN, балансировщик), добавьте его IP/CIDR в `forwardedHeaders.trustedIPs` в `traefik.yml`.

## Рейт-лимит по IP

- **В Traefik**: middleware `rate-limit-by-ip` в `dynamic/middlewares.yml` — 100 запросов/мин, burst 50, ключ — реальный IP (`ipStrategy.depth: 1` по правому краю `X-Forwarded-For`). Цепочка `api-chain` включает этот middleware для роутера API.
- **В приложении**: Redis-рейт-лимит по ключам `rl:login:{email}` и `rl:refresh:{client_ip}`; `client_ip` берётся из `get_client_ip(request)`.

Параметры Traefik можно поменять в `dynamic/middlewares.yml`:

```yaml
rate-limit-by-ip:
  rateLimit:
    average: 100   # запросов за period
    period: 1m
    burst: 50
    sourceCriterion:
      ipStrategy:
        depth: 1   # реальный клиент в X-Forwarded-For
```

## Плагин JWT

- **Статика**: в `traefik.yml` в `experimental.plugins` объявлен плагин `jwt` (traefik-plugins/traefik-jwt-plugin).
- **Динамика**: в `dynamic/middlewares.yml` задан middleware `jwt-auth` с `signingSecret` и `signingAlgorithm: HS256`. Секрет должен совпадать с `JWT_SECRET` бэкенда.
- **Использование**: раскомментируйте `jwt-auth` в цепочке `api-chain`, если нужно проверять JWT на уровне Traefik (например, для части роутов). Бэкенд по-прежнему проверяет токен по cookie/заголовку.

Для продакшена не храните секрет в файле: подставьте переменную окружения через `envsubst` или отдельный генератор конфига при старте контейнера.

## Плагин Google OAuth (OIDC)

- **Статика**: в `traefik.yml` объявлен плагин `googleoidc` (andrewkroh/google-oidc-auth-middleware).
- **Динамика**: в `dynamic/middlewares.yml` задан middleware `google-oidc-auth` с параметрами:
  - `oidc.clientID` — OAuth Client ID из Google Cloud Console.
  - `oidc.clientSecret` — Client Secret.
  - `cookie.secret` — HMAC-ключ для подписи cookie (минимум 32 символа).
  - При необходимости: `authorized.emails`, `authorized.domains` и др. (см. документацию плагина).

Чтобы использовать Google OAuth для части роутов:

1. Создайте OAuth 2.0 Client (Web application) в [Google Cloud Console](https://console.cloud.google.com/apis/credentials), укажите redirect URI вида `https://your-domain/oidc/callback` (или путь из плагина).
2. Подставьте `clientID`, `clientSecret` и `cookie.secret` в `dynamic/middlewares.yml` (или через env при сборке конфига).
3. Создайте отдельный роутер в Docker labels (или в file provider) и привяжите к нему middleware `google-oidc-auth@file`.

После аутентификации плагин добавляет заголовок `X-Forwarded-User` (email пользователя).

## Переменные окружения (рекомендации)

Для продакшена удобно вынести секреты в env и подставлять их в конфиг при старте:

- `TRAEFIK_JWT_SECRET` — секрет для плагина JWT (тот же, что `JWT_SECRET` у бэкенда).
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` — учётные данные Google OAuth.
- `OIDC_COOKIE_SECRET` — ключ для cookie плагина Google OIDC.

Пример генерации конфига при старте (в entrypoint или отдельном скрипте):

```bash
envsubst < /etc/traefik/dynamic/middlewares.yml.tpl > /etc/traefik/dynamic/middlewares.yml
```

Или храните готовый `middlewares.yml` в секретном хранилище и монтируйте его в контейнер.
