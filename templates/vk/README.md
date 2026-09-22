# VK Bot Service

Сервис интеграции Gideone с платформой VK.

## Назначение

- взаимодействие с VK API;
- обработка пользовательских сообщений;
- обработка callback events;
- обработка VK registration code;
- передача media connection через RabbitMQ;
- формирование и отправка пользовательских уведомлений.

Результаты обработки передаются через RabbitMQ.

---

## Архитектура

```bash
VK
 |
 v
vk_bot
 |
 +--> Handlers
 +--> Services
 +--> RabbitMQ
          |
          v
     Backend / Consumers
```

---

## Components

### `vk_bot`

Основной процесс интеграции с VK.

Отвечает за:

* обработку `Message`;
* обработку callback events;
* обработку VK registration code;
* пользовательское меню;
* отправку сообщений через VK API.

### `vk_consumer`

RabbitMQ consumer для backend-событий.

Отвечает за:

* получение RabbitMQ сообщений;
* обработку backend events;
* формирование пользовательских уведомлений.

---

## RabbitMQ

RabbitMQ используется как основной транспорт межсервисного взаимодействия.

### Exchanges

| Exchange | Назначение              |
| -------- | ----------------------- |
| `BOT`    | интеграция bot services |
| `BACK`   | backend events          |

### Queues

Основные очереди:

| Queue              | Назначение           |
| ------------------ | -------------------- |
| `MEDIA_LINK_PLANE` | подключение VK media |
| `VK_FEEDBACK`      | feedback для VK      |

Фактические декларации:

```bash
app/rabbitmq/rmq_objects.py
```

---

## Message Flow

### VK registration code

```bash
VK
 |
 v
vk_bot
 |
 v
DeepLinkService
 |
 v
MEDIA_LINK_PLANE
 |
 v
Backend / Consumer
```

Формат сообщения:

```bash
MediaConnectDTO
```

Основные поля:

```bash
token
media_type
media_id
chat_id
```

Для VK:

```bash
media_type = vk
```

### Callback

```bash
VK
 |
 v
vk_bot
 |
 v
callback handler
 |
 v
VK API
```

### Backend feedback

```bash
RabbitMQ
 |
 v
vk_consumer
 |
 v
VK API
```

---

## VK работа с кодом

Для регистрации используется цифровой код:

```bash
6 digits
```

Пример:

```bash
123456
```

Распознавание выполняется в:

```bash
app/handlers/start.py
```

После валидации код передаётся в:

```bash
DeepLinkService.handle_vk_code()
```

---

## Structure

```bash
├── app
│   ├── config
│   │   ├── rabbitmq.py      # конфигурация и env-настройки RabbitMQ
│   │   └── settings.py      # конфигурация и env-настройки приложения
│   │
│   ├── core
│   │   ├── app.py           # инициализация приложения, lifecycle логика
│   │   └── bot.py           # инициализация VK Bot / фабрика клиента
│   │
│   ├── echo_id.py           # технический debug endpoint/user echo проверка
│   │
│   ├── handlers
│   │   ├── common.py        # базовые обработчики пользовательских событий
│   │   ├── start.py         # обработка стартовых команд, меню
│   │   └── __init__.py
│   │
│   ├── health.py            # healthcheck и проверка доступности сервисов
│   │
│   ├── keyboards
│   │   └── common.py        # пользовательские клавиатуры VK API
│   │
│   ├── rabbitmq             # слой асинхронного межсервисного взаимодействия
│   │   ├── app.py           # инициализация FastStream RabbitMQ приложения
│   │   ├── backend_consumer.py
│   │   │                    # consumer обработки backend сообщений
│   │   ├── producer.py      # publisher логика отправки событий и команд
│   │   └── rmq_objects.py   # exchange, queue, routing_key декларации
│   │
│   ├── redis
│   │   └── client.py        # клиент и абстракция Redis/NoSQL взаимодействия
│   │
│   ├── services
│   │   ├── deep_link_service.py
│   │   │                    # сервис обработки deep-link и регистрации
│   │   └── menu_service.py
│   │                        # сервис пользовательского взаимодействия и меню
│   │
│   ├── shared
│   │   └── schemas.py       # общие DTO, BaseModel, схемы сообщений
│   │
│   ├── utils
│   │   ├── deep_link_parser.py
│   │   │                    # парсинг и декодирование deep-link payload
│   │   └── logger.py        # централизованная логика логирования
│   │
│   └── main.py              # основная точка входа приложения
│
├── docker-compose.vk.yaml
│                                # локальная среда разработки и тестирования
│
├── Dockerfile                   # production image сборка сервиса
│
├── general_media_link.drawio
│                                # схема сервисного и функционального взаимодействия
│
├── general_media_link.drawio.png
│                                # экспорт архитектурной схемы
│
├── notes.md                     # техническая документация и заметки проекта
│
├── README.md                    # краткая документация запуска и окружения
│
└── requirements.txt             # production зависимости Python сервиса

11 directories, 28 files
```

### Слои

* `handlers/` — обработка событий VK.
* `services/` — application/business logic.
* `rabbitmq/` — transport layer.
* `shared/` — DTO и message schemas.
* `config/` — конфигурация.
* `core/` — lifecycle и создание VK application.
* `keyboards/` — VK UI elements.
* `utils/` — вспомогательная логика.
* `health.py` — runtime healthcheck.
* `echo_id.py` — технический debug-инструмент.

---

## Observability

Используется:

```bash
structlog
```

Основные события:

```bash
VK bot starting
VK bot started
VK message received
VK code detected
VK code received
VK media connect published
Failed to publish VK media connect
```

---

## Principles

* `vk_bot` отвечает за взаимодействие с VK API.
* `vk_consumer` отвечает за RabbitMQ-события.
* RabbitMQ используется как основной транспорт.
* Business logic отделена от transport layer.
* VK registration flow реализован через `MEDIA_LINK_PLANE`.
* Backend feedback доставляется через RabbitMQ.
* `health.py` используется для Docker healthcheck.
* `echo_id.py` является техническим инструментом и не относится к основному runtime flow.
