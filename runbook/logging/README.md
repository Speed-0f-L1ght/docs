# Gideone Logging Policy

Единый стандарт логирования и observability.

## Назначение

Стандартизировать:

* формат и обязательные поля логов;
* типы сервисов;
* типы транспортов;
* имена событий;
* правила корреляции и агрегации.

---

## Документы

### 1. General

Общие требования к формату логов, обязательным полям, correlation, errors и security.

[1. General.md](1.General.md)

### 2. Service Types

Определяет `service.type` и правила классификации сервисов.

[2. Service.md](2.Service.md)

### 3. Transport Types

Определяет `transport.type` для HTTP, RabbitMQ, MQTT, Redis, PostgreSQL, S3 и других транспортов.

[3. Transport.md](3.Transport.md)

### 4. Event Catalog

Единый каталог допустимых `event.name`.

[4. Event catalog.md](4.Event-catalog.md)

---

## Порядок использования

При добавлении или изменении сервиса:

```bash
1. Определить service.type
2. Определить transport.type
3. Выбрать event.name
4. Добавить обязательные поля General
5. Проверить correlation и security requirements
```

Новые типы сервисов, транспортов и событий не должны создаваться произвольно.

При отсутствии подходящего значения оно должно быть добавлено в соответствующий стандарт.
