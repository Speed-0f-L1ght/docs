# RabbitMQ Transport Layer

Инфраструктурный слой для работы с RabbitMQ через FastStream.

Используется как единый messaging adapter для сервисов. Application-код не должен зависеть от конкретной реализации RabbitMQ.

## Назначение

* публикация сообщений;
* получение сообщений;
* управление очередями и exchange;
* маршрутизация сообщений;
* обработка DLX/DLQ;
* подключение к RabbitMQ через единый интерфейс.

## Архитектура

```text
Application / Service
        |
        v
Publisher / Consumer
        |
        v
RabbitMQ Transport
        |
        v
FastStream
        |
        v
RabbitMQ
```

Application-код взаимодействует с transport layer.

Конкретная реализация RabbitMQ находится в `transport/rabbitmq/`.

## Структура

```bash
app/transport/rabbitmq/

├── app.py
├── broker.py
├── publisher.py
├── topology.py
│
├── config/
│   └── rmq_config.py
│
└── consumers/
    ├── __init__.py
    ├── max_message_consumer.py
    └── media_link_consumer.py
```

### `broker.py`

Создаёт и конфигурирует RabbitMQ broker.

### `topology.py`

Содержит RabbitMQ topology:

* routing keys;
* exchanges;
* queues;
* routes;
* DLX/DLQ.

### `publisher.py`

Единая точка публикации сообщений.

Publisher принимает сообщение и routing key, не требуя от application-кода передавать `RabbitQueue` или `RabbitExchange`.

### `consumers/`

Содержит RabbitMQ consumers.

Consumer отвечает только за получение сообщения и передачу его в application/service layer.

### `config/`

Содержит конфигурацию подключения к RabbitMQ.

## Контракт

Application должен использовать:

```python
await publish(
    message,
    RoutingKeys.SOME_ROUTE,
)
```

а не:

```text
RabbitBroker
RabbitQueue
RabbitExchange
FastStream
aio-pika
```

Конкретная topology и реализация подключения находятся в transport layer.

## Принципы

* RabbitMQ является infrastructure detail.
* Application не зависит от FastStream и RabbitMQ SDK.
* Topology определяется централизованно.
* Publisher является единой точкой отправки сообщений.
* Consumer не содержит бизнес-логику.
* Queue и exchange не передаются из application-кода.
* Изменение RabbitMQ transport не должно требовать изменения application logic.
* Все новые сервисы должны использовать единый RabbitMQ transport pattern.
