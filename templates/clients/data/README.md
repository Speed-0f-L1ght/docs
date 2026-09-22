# S3 Storage Layer

Инфраструктурный слой для работы с объектным хранилищем S3-совместимого типа.

Используется как единый storage adapter для backend-сервисов. Бизнес-логика не должна зависеть от конкретного S3/MinIO клиента.

## Назначение

* загрузка объектов;
* чтение объектов;
* удаление объектов;
* получение списка объектов;
* работа с S3-совместимым storage через единый интерфейс.

## Архитектура

```text
Application / Service
        |
        v
Storage Interface
        |
        v
S3 Repository
        |
        v
S3 Client
        |
        v
S3 / MinIO
```

Application-код зависит только от интерфейса storage.

Конкретная реализация S3 находится в `infra/s3/`.

## Структура

```bash
core/data/
├── domain/
│   └── storage/
│       ├── interfaces.py
│       └── models.py
│
└── infra/
    └── s3/
        ├── client.py
        ├── config.py
        └── repository.py
```

### `domain/storage`

Содержит абстракции storage:

* интерфейс объектного хранилища;
* модели storage-объектов.

Не содержит SDK и конкретной реализации S3.

### `infra/s3`

Содержит реализацию storage:

* S3 client;
* конфигурацию;
* repository.

## Контракт

Application должен использовать:

```python
StorageObject
ObjectStorage
```

а не:

```text
boto3
aioboto3
MinIO client
S3 client
```

Конкретная реализация подключается через infrastructure layer.

## Storage Object

Базовый объект:

```text
key
content_type
size
```

`key` является основным идентификатором объекта в storage.

## Принципы

* S3/MinIO является infrastructure detail.
* Application не зависит от S3 SDK.
* `domain/storage` содержит только контракты и модели.
* `infra/s3` содержит конкретную реализацию.
* Замена MinIO/S3 клиента не должна требовать изменения application logic.
* Все новые backend-сервисы должны использовать существующий storage interface вместо прямого обращения к SDK.
