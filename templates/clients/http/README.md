# Gideone HTTP Client

Универсальный асинхронный HTTP-клиент для внутренних сервисов Gideone.

## Назначение

Предоставляет единый слой для исходящих HTTP-запросов с поддержкой:

* HTTP transport;
* middleware chain;
* headers;
* logging;
* retry;
* timeout;
* HTTP status handling.

Бизнес-логика и интеграции конкретных сервисов находятся вне HTTP-слоя.

## Архитектура

```text
Service Client
    ↓
HttpClient
    ↓
Middleware Chain
    ↓
HttpTransport
    ↓
AioHttpTransport
    ↓
aiohttp
```

## Компоненты

```bash
api/http/
├── client.py
├── exceptions.py
├── middleware/
├── models/
├── retry.py
├── timeout.py
├── transport/
└── utils/
```

### `client.py`

Основной интерфейс клиента.

Отвечает за:

* формирование запросов;
* `base_url`;
* общие headers;
* lifecycle transport;
* HTTP methods.

### `middleware/`

Cross-cutting обработка запросов:

* `headers.py` — default headers;
* `logging.py` — request/response logging;
* `retry.py` — повторные попытки;
* `raise_for_status.py` — HTTP errors;
* `chain.py` — последовательное выполнение middleware.

### `transport/`

Абстракция сетевого транспорта.

Текущая реализация:

```text
AioHttpTransport
```

### `models/`

Внутренние модели:

```text
HttpRequest
HttpResponse
```

### `retry.py`

Политика retry и backoff.

### `timeout.py`

Настройки:

* total;
* connect;
* read;
* pool.

## Использование

```python
transport = AioHttpTransport(
    timeout=HttpTimeout(
        total=120.0,
        connect=10.0,
        read=120.0,
        pool=10.0,
    ),
)

middleware = (
    HeadersMiddleware(headers={"Accept": "application/json"}),
    LoggingMiddleware(),
    RetryMiddleware(
        policy=RetryPolicy(
            attempts=3,
            initial_delay=0.5,
            max_delay=10.0,
            multiplier=2.0,
        ),
    ),
    RaiseForStatusMiddleware(),
)

client = HttpClient(
    transport=transport,
    base_url="https://example.com",
    headers={"Content-Type": "application/json"},
    middleware=middleware,
)

await client.open()

response = await client.post("/api/v1/resource", content=payload)

await client.close()
```

---

## Принципы

* HTTP-клиент не содержит бизнес-логики;
* transport отделён от `HttpClient`;
* middleware реализуют отдельные инфраструктурные функции;
* service clients используют dependency injection;
* конкретная HTTP-библиотека скрыта за transport abstraction;
* lifecycle соединения контролируется приложением.
