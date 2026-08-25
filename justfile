dev-env:
    uv sync --group dev

lint:
    ruff format
    ruff check --fix
    mypy

up-patient-db:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up patient-db -d

migrate:
    just up-patient-db
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env run --rm --build patient-service alembic -c alembic.patient.ini upgrade head

generate-migration NAME:
    just up-patient-db
    sleep 1s
    PATIENT_DB_HOST=localhost alembic -c alembic.patient.ini revision --autogenerate -m "{{NAME}}"

patient-service:
    PATIENT_DB_HOST=localhost uv run python -m patient_service.main.api

up-local:
    just migrate
    just patient-service

up:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up --build

up-silent:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env up --build -d

down:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env down

clear:
    docker compose -f docker/docker-compose.yml --env-file=./.config/.env down -v
