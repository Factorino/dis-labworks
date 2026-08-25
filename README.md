# dis-labworks

Лабораторные работы по дисциплине «Распределённые вычисления и приложения».

**Автор:** Масенькин Максим, группа ПИбд-41

## Вариант задания

20. Ведётся учёт больных. Имеется возможность принять больного, назначить ему лечение,
    выписать домой. Сформировать отчёт о том, сколько больных в данный момент проходят лечение
    в больнице, а сколько выписано.

## Ход работы

- ЛР 01: сервис `patient-service` — учёт пациентов (приём, лечение, выписка) с PostgreSQL.

## Конфигурация

Перед первым запуском создайте рабочие конфиги из примеров:

```bash
cp .config/.env.example .config/.env
cp .config/patient-configs.example.toml .config/patient-configs.toml
```

- `.config/.env` — credentials и порты (не коммитится). Читают docker compose (поднимает
  `patient-db`) и сам сервис (переопределяет одноимённые ключи `PATIENT_DB_*`/`PATIENT_API_PORT`
  в `patient-configs.toml`).
- `.config/patient-configs.toml` — основной конфиг сервиса (api, database), без секретов.
  По умолчанию `database.host = "patient-db"` — для запуска в Docker. При запуске сервиса **с
  хоста** добавляйте `PATIENT_DB_HOST=localhost` перед командой — переопределит `host` без
  правки файла (`just patient-service`/`just generate-migration` делают это сами).

Пути переопределяются переменными `CONFIG_PATH` и `ENV_PATH` (по умолчанию
`./.config/patient-configs.toml` и `./.config/.env`).

## Запуск

Два варианта, оба поднимают Postgres в Docker:

**Всё в Docker** (сервис + БД в одной сети `dis-nw`):

```bash
just up          # в терминале, с логами
just up-silent   # в фоне
```

**Сервис локально, БД в Docker** (для разработки):

```bash
just dev-env     # установить зависимости
just up-local    # БД в Docker + миграции + сервис на хосте
```

`just up-local` сам вызывает `just migrate`. При `just up`/`up-silent` миграции нужно применить
отдельно (до или после подъёма сервиса): `just migrate` — выполняется в контейнере, бьёт по
`patient-db` внутри докер-сети независимо от того, где крутится сам сервис. Для генерации новой
миграции: `just generate-migration NAME` (запускается с хоста).

Swagger UI: http://localhost:8000/docs

Остановить: `just down` (контейнеры) / `just clear` (контейнеры + volume с данными БД).

## Прочее

```bash
just lint    # ruff format + ruff check --fix + mypy
```
