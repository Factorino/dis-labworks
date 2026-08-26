dev-env:
    uv sync --group dev

gen-keys:
    mkdir -p .config/secrets
    openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out .config/secrets/private.pem
    openssl rsa -in .config/secrets/private.pem -pubout -out .config/secrets/public.pem
    chmod 600 .config/secrets/private.pem

lint:
    ruff format
    ruff check --fix
    mypy

bench-sort:
    uv run python scripts/bench_sort.py

up-patient-db:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up patient-db -d

up-broker:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up rabbitmq -d

up-auth-db:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up auth-db -d

migrate:
    just up-patient-db
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env run --rm --no-deps --build patient-service alembic -c alembic.patient.ini upgrade head

generate-migration NAME:
    just up-patient-db
    sleep 1s
    PATIENT_DB_HOST=localhost alembic -c alembic.patient.ini revision --autogenerate -m "{{NAME}}"

migrate-auth:
    just up-auth-db
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env run --rm --no-deps --build auth-service alembic -c alembic.auth.ini upgrade head

generate-auth-migration NAME:
    just up-auth-db
    sleep 1s
    AUTH_DB_HOST=localhost AUTH_DB_PORT=5433 alembic -c alembic.auth.ini revision --autogenerate -m "{{NAME}}"

patient-service:
    PATIENT_DB_HOST=localhost \
    PATIENT_REPORT_SERVICE_URL=http://localhost:8001 \
    PATIENT_STORAGE_SERVICE_URL=http://localhost:8002 \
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

auth-service:
    AUTH_DB_HOST=localhost \
    AUTH_DB_PORT=5433 \
    CONFIG_PATH=./.config/auth-configs.toml \
    uv run python -m auth_service.main.api

gateway-service:
    GATEWAY_PATIENT_SERVICE_URL=http://localhost:8000 \
    GATEWAY_AUTH_SERVICE_URL=http://localhost:8003 \
    CONFIG_PATH=./.config/gateway-configs.toml \
    uv run python -m gateway_service.main.api

up-local:
    #!/usr/bin/env bash
    set -euo pipefail
    just migrate
    just migrate-auth
    trap 'kill 0' EXIT
    just auth-service &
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
