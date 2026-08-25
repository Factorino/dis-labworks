dev-env:
    uv sync --group dev

lint:
    ruff format
    ruff check --fix
    mypy

up-patient-db:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up patient-db -d

up-broker:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up rabbitmq -d

migrate:
    just up-patient-db
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env run --rm --no-deps --build patient-service alembic -c alembic.patient.ini upgrade head

generate-migration NAME:
    just up-patient-db
    sleep 1s
    PATIENT_DB_HOST=localhost alembic -c alembic.patient.ini revision --autogenerate -m "{{NAME}}"

patient-service:
    PATIENT_DB_HOST=localhost \
    PATIENT_REPORT_SERVICE_URL=http://localhost:8001 \
    uv run python -m patient_service.main.api

report-service:
    just up-broker
    PATIENT_DB_HOST=localhost \
    REPORT_BROKER_URL=amqp://guest:guest@localhost:5672/ \
    CONFIG_PATH=./.config/report-configs.toml \
    uv run python -m report_service.main.api

storage-service:
    just up-broker
    STORAGE_BROKER_URL=amqp://guest:guest@localhost:5672/ \
    CONFIG_PATH=./.config/storage-configs.toml \
    uv run python -m storage_service.main.api

gateway-service:
    GATEWAY_PATIENT_SERVICE_URL=http://localhost:8000 \
    CONFIG_PATH=./.config/gateway-configs.toml \
    uv run python -m gateway_service.main.api

up-local:
    #!/usr/bin/env bash
    set -euo pipefail
    just migrate
    trap 'kill 0' EXIT
    just patient-service &
    just report-service &
    just storage-service &
    just gateway-service &
    wait

up:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up --build

up-silent:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up --build -d

down:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env down

clear:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env down -v
