# VK Tests

Тесты VK Bot по [Gideone Test Standard](https://github.com/gooddelo/docs/tree/main/projects/gideone/runbooks/tests).

## Структура

```text
tests/
├── unit/           # отдельные компоненты без внешних систем
├── integration/    # взаимодействие с test dependencies
├── contract/       # DTO и message contracts
├── e2e/            # критические сквозные сценарии
├── fixtures/       # общие fixtures
├── helpers/        # общие test helpers
└── conftest.py     # pytest configuration и fixtures
```

## Что куда

```text
Unit        -> проверяем компонент
Integration -> проверяем взаимодействие с test dependencies
Contract    -> проверяем контракт сообщений/API
E2E         -> проверяем полный flow
```

## Test Environment

Integration и E2E tests запускаются только в отдельном тестовой окружении.

Внешние зависимости поднимаются через Docker Compose:

```bash
Docker Compose
    ├── RabbitMQ
    ├── Redis
    └── другие test dependencies
```

Test environment изолирован от production.

Пример запуска:

```bash
docker compose -f docker-compose.test.yaml up -d
```

Проверка готовности:

```bash
docker compose -f docker-compose.test.yaml ps
```

После тестов окружение останавливается:

```bash
docker compose -f docker-compose.test.yaml down
```

Удаление test volumes выполняется только при необходимости полного сброса состояния:

```bash
docker compose -f docker-compose.test.yaml down -v
```

## Запуск

```bash
# Unit
pytest tests/unit/ -v

# Contract
pytest tests/contract/ -v

# Integration
docker compose -f docker-compose.test.yaml up -d
pytest tests/integration/ -v
docker compose -f docker-compose.test.yaml down

# E2E
pytest tests/e2e/ -v

# Все
pytest tests/ -v
```

## Важно

Unit tests не используют реальные VK, RabbitMQ, Redis, PostgreSQL или S3.

Integration/E2E используют только test dependencies.

Production credentials и production данные в тестах запрещены.

Test environment не должен использовать production endpoints, queues, databases или storage.

Тесты должны быть воспроизводимыми и не зависеть от состояния production.

После завершения тестов test environment должен быть остановлен.
