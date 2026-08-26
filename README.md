# dis-labworks

Лабораторные работы по дисциплине «Распределённые вычисления и приложения».

**Автор:** Масенькин Максим, группа ПИбд-41

## Вариант задания

20. Ведётся учёт больных. Имеется возможность принять больного, назначить ему лечение,
    выписать домой. Сформировать отчёт о том, сколько больных в данный момент проходят лечение
    в больнице, а сколько выписано.

## Ход работы

- ЛР 01: сервис `patient-service` — учёт пациентов (приём, лечение, выписка) с PostgreSQL.
- ЛР 02: сервис `report-service` — отчёты (список пациентов, сводка по статусам) поверх той же
  БД, и `gateway-service` — единая точка входа, проксирующая запросы к обоим сервисам по HTTP.
- ЛР 03: `gateway-service` больше не проксирует напрямую к `report-service` — снаружи он
  недоступен. Эндпоинты `/reports/*` теперь отдаёт `patient-service`: он сам
  запрашивает данные у `report-service` по HTTP (аналог RestTemplate) и возвращает результат
  клиенту. В Docker `report-service` не публикуется на хост — доступен только внутри
  сети `dis-nw`.
- ЛР 04: сервис `storage-service` — файловое хранилище с абстракцией `IFileStorage` и одной
  реализацией поверх локальной ФС. `report-service` сериализует отчёт по пациентам в CSV и
  отправляет его в `storage-service` по HTTP (multipart), возвращая метаданные сохранённого
  файла; `patient-service` пробрасывает тот же ответ дальше. Точка входа —
  `POST /reports/patients/export` у `patient-service` (эндпоинты `/reports/*`, как и в ЛР 03,
  через шлюз не проксируются). Каждому запросу присваивается trace id (заголовок
  `X-Trace-Id`, при отсутствии генерируется и прокидывается дальше при вызовах между
  сервисами) и логируется в структурированном виде (structlog) вместе с остальными
  деталями запроса.
- ЛР 05: CSV-отчёт уходит из `report-service` в `storage-service` не по HTTP, а через
  RabbitMQ: `report-service` публикует его в topic exchange `dis.reports`, а
  `storage-service` читает очередь `storage.report-files` и сохраняет файл в хранилище.
  Прямого HTTP-клиента к `storage-service` у `report-service` больше нет. Экспорт стал
  асинхронным: `POST /reports/patients/export` отвечает `202 Accepted` и метаданными
  опубликованного отчёта, не дожидаясь его сохранения. Trace id едет в заголовке
  сообщения и восстанавливается в логах консьюмера. Сообщения, которые обработать не
  удалось, после `delivery_limit` попыток уходят в `storage.report-files.dlq`.
- ЛР 06: сервис `auth-service` — регистрация, вход и выдача JWT (RS256) поверх собственной
  БД `auth-db`. Приватный ключ есть только у него; `gateway-service` и `patient-service`
  проверяют токен локально по публичному ключу — проверка живёт в интеракторах, за портом
  `IIdentityProvider`. Всё, кроме `/auth/*`, требует заголовка
  `Authorization: Bearer <token>`. `storage-service` (вслед за `report-service`) больше не
  публикуется на хост: снаружи остались только шлюз, `patient-service` и `auth-service`.

## Конфигурация

Перед первым запуском создайте рабочие конфиги из примеров:

```bash
cp .config/.env.example .config/.env
cp .config/patient-configs.example.toml .config/patient-configs.toml
cp .config/report-configs.example.toml .config/report-configs.toml
cp .config/gateway-configs.example.toml .config/gateway-configs.toml
cp .config/storage-configs.example.toml .config/storage-configs.toml
cp .config/auth-configs.example.toml .config/auth-configs.toml
```

И сгенерируйте пару ключей для подписи токенов (кладётся в `.config/secrets/`, не
коммитится):

```bash
just gen-keys
```

- `.config/.env` — credentials и порты (не коммитится). Читают docker compose (поднимает
  `patient-db`, `auth-db` и `rabbitmq`) и сами сервисы (переопределяют одноимённые ключи
  `PATIENT_DB_*`/`AUTH_DB_*`/`RABBITMQ_*`/`PATIENT_API_PORT`/`REPORT_API_PORT`/
  `GATEWAY_API_PORT`/`AUTH_API_PORT` в соответствующих `*-configs.toml`).
- `.config/patient-configs.toml` — основной конфиг patient-service (api, database), без секретов.
  По умолчанию `database.host = "patient-db"` — для запуска в Docker. При запуске сервиса **с
  хоста** добавляйте `PATIENT_DB_HOST=localhost` перед командой — переопределит `host` без
  правки файла (`just patient-service`/`just generate-migration` делают это сами).
- `.config/report-configs.toml` — конфиг report-service (api, database). Читает ту же БД, что и
  patient-service — переопределяется теми же `PATIENT_DB_*`. В Docker наружу не публикуется —
  доступен только внутри сети `dis-nw` (при запуске `just report-service` на хосте порт,
  разумеется, слушается локально).
- `.config/gateway-configs.toml` — конфиг gateway-service (api, clients — базовый URL и таймаут
  для patient-service).
- `.config/storage-configs.toml` — конфиг storage-service (api, storage — корневой каталог
  хранилища `root_path` и лимит размера файла). В Docker корень переопределяется на
  `/app/storage` (`STORAGE_ROOT_PATH`) — это именованный том `storage-data`.
- `.config/report-configs.toml` и `.config/storage-configs.toml` — помимо прочего содержат
  секцию `[broker]`: подключение к RabbitMQ (`REPORT_BROKER_URL`/`STORAGE_BROKER_URL`),
  exchange и routing key, а у storage-service ещё очередь, dead letter exchange/queue,
  `prefetch_count` и `delivery_limit`.
- `.config/patient-configs.toml` — помимо api/database содержит `[clients]` — базовый URL и
  таймаут клиента к report-service (`PATIENT_REPORT_SERVICE_URL`), через который patient-service
  сам получает данные для `/reports/*`.
- `.config/auth-configs.toml` — конфиг auth-service (api, database, jwt). Своя БД `auth-db`
  в отдельном контейнере (`AUTH_DB_*`, на хосте порт 5433) — с БД пациентов он не
  пересекается. Секция `[jwt]` — алгоритм, пути к ключам и время жизни токенов.
- `.config/patient-configs.toml` и `.config/gateway-configs.toml` — секции `[auth]`: путь к
  **публичному** ключу, алгоритм, заголовок и схема. Эти сервисы токены только проверяют.
  У gateway в `[clients]` добавился `auth_service_url` (`GATEWAY_AUTH_SERVICE_URL`).
- Каждый сервис (`patient`/`report`/`gateway`/`storage`/`auth`) также читает секции `[logging]`
  (уровень и JSON/консольный формат — `*_LOG_LEVEL`/`*_LOG_JSON`) и `[tracing]` (заголовок
  trace id и обязателен ли он — `TRACE_ID_HEADER`/`*_TRACE_ID_REQUIRED`).

Пути переопределяются переменными `CONFIG_PATH` и `ENV_PATH` (по умолчанию
`./.config/<service>-configs.toml` и `./.config/.env`).

## Запуск

Два варианта, оба поднимают Postgres и RabbitMQ в Docker:

**Всё в Docker** (все сервисы + БД + брокер в одной сети `dis-nw`):

```bash
just up          # в терминале, с логами
just up-silent   # в фоне
```

**Сервисы локально, БД и брокер в Docker** (для разработки):

```bash
just dev-env    # установить зависимости
just up-local   # БД в Docker + миграции + все сервисы на хосте
```

`just up-local` сам вызывает `just migrate` и `just migrate-auth`, затем поднимает
auth-service, patient-service, report-service, storage-service и gateway-service параллельно в
одном терминале (Ctrl+C останавливает все пять). Поднять сервис по отдельности (например,
чтобы перезапустить только один) можно через `just patient-service` / `just report-service` /
`just storage-service` / `just auth-service` / `just gateway-service`.
`just report-service` и `just storage-service` сами поднимают брокер (`just up-broker`) и ходят
в него на `localhost:5672`; отдельно его можно запустить той же командой.

При `just up`/`up-silent` миграции нужно применить
отдельно (до или после подъёма сервиса): `just migrate` — выполняется в контейнере, бьёт по
`patient-db` внутри докер-сети независимо от того, где крутится сам сервис. Для генерации новой
миграции: `just generate-migration NAME` (запускается с хоста).

У auth-service своя БД и свой alembic (`alembic.auth.ini`): `just migrate-auth` и
`just generate-auth-migration NAME`. Саму базу создаёт контейнер `auth-db` из `AUTH_DB_NAME` —
alembic накатывает в неё только таблицы.

Swagger UI: http://localhost:8080/docs (gateway-service — единая точка входа для
Postman/клиентов), http://localhost:8000/docs (patient-service), http://localhost:8003/docs
(auth-service). `report-service` и `storage-service` с ЛР 06 наружу не публикуются — они
доступны только внутри сети `dis-nw` (при `just up-local`, где они крутятся прямо на хосте, —
на http://localhost:8001/docs и http://localhost:8002/docs).

## Авторизация (ЛР 06)

Токен выдаёт `auth-service`; `gateway-service` и `patient-service` его проверяют. Всё, кроме
`/auth/*`, требует заголовка `Authorization: Bearer <token>` — иначе `401` с
`WWW-Authenticate: Bearer`.

```bash
curl -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
     -d '{"username":"doctor","password":"password123"}'

TOKEN=$(curl -s -X POST localhost:8080/auth/login \
     -d 'username=doctor&password=password123' | jq -r .access_token)

curl -i localhost:8080/patients                                     # 401, до patient-service не дойдёт
curl -i localhost:8080/patients -H "Authorization: Bearer $TOKEN"   # 200
curl -i localhost:8000/reports/patients                             # 401 — мимо шлюза тоже закрыто
curl -i localhost:8080/patients -H 'Authorization: Bearer garbage'  # 401
curl localhost:8080/auth/me -H "Authorization: Bearer $TOKEN"       # кто я
```

`access_token` живёт 15 минут, `refresh_token` — 7 дней; обновление — `POST /auth/refresh`
с телом `{"refresh_token": "..."}`. Инвалидации токенов нет (упрощённый вариант): выданный
токен действителен до истечения срока.

Ключи создаются `just gen-keys` в `.config/secrets/`. Приватный нужен только auth-service,
остальные читают `public.pem` — путь задаётся в секции `[auth]` их конфигов.

Экспорт отчёта в файловое хранилище (ЛР 04–ЛР 05):

```bash
curl -X POST localhost:8000/reports/patients/export -H "Authorization: Bearer $TOKEN"  # 202
docker compose -f docker/docker-compose.yml --env-file=./.config/.env \
  exec storage-service ls /app/storage   # файлы в хранилище (порт 8002 наружу закрыт)
```

Очередь видна в RabbitMQ UI: http://localhost:15672 (guest/guest). Если остановить
`storage-service`, экспорт всё равно вернёт `202` — сообщения накопятся в
`storage.report-files` и обработаются после запуска сервиса.

Остановить: `just down` (контейнеры) / `just clear` (контейнеры + volume'ы с данными БД,
хранилища и брокера).

## Прочее

```bash
just lint    # ruff format + ruff check --fix + mypy
```
