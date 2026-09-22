# VK — входы и выходы

## 1. RabbitMQ → VK: Media Feedback

### Ingress

Queue:

```text
vk_feedback_plane
```

```json
{
  "media_id": "123456789",
  "chat_id": "987654321",
  "status": "linked",
  "message": "Аккаунт успешно привязан"
}
```

### Egress

VK API:

```json
{
  "peer_id": 987654321,
  "message": "Аккаунт успешно привязан",
  "random_id": 0
}
```

Result:

```text
external_message_id = <VK message ID>
```

---

## 2. RabbitMQ → VK: Message Send

### Ingress

Queue:

```text
vk_message_send
```

```json
{
  "id": "01JTEST000000000000000001",
  "kind": "command",
  "type": "message.send",
  "routing_key": "vk_message_send",
  "schema_version": 1,
  "tenant_id": "11111111-1111-1111-1111-111111111111",
  "company_id": "22222222-2222-2222-2222-222222222222",
  "source": "gideone",
  "correlation_id": "01JTEST000000000000000002",
  "causation_id": null,
  "occurred_at": "2026-09-22T10:00:00Z",
  "payload": {
    "channel_kind": "vk",
    "recipient": {
      "employee_id": "33333333-3333-3333-3333-333333333333",
      "role": "employee"
    },
    "target": {
      "external_chat_id": "987654321",
      "external_user_id": "987654321"
    },
    "message": {
      "text": "Текст сообщения",
      "parse_mode": null,
      "format": "plain"
    },
    "meta": {}
  }
}
```

### Egress

VK API:

```json
{
  "peer_id": 987654321,
  "message": "Текст сообщения",
  "random_id": 0
}
```

Delivery feedback:

```json
{
  "status": "sent",
  "message_id": "01JTEST000000000000000001",
  "external_message_id": "456789",
  "channel_kind": "vk",
  "recipient": {
    "employee_id": "33333333-3333-3333-3333-333333333333",
    "role": "employee"
  },
  "target": {
    "external_chat_id": "987654321",
    "external_user_id": "987654321"
  },
  "meta": {}
}
```

---

## 3. VK → Bot: Callback

### Ingress

```json
{
  "event_id": "123456",
  "object": {
    "user_id": 10001,
    "peer_id": 20001,
    "conversation_message_id": 345,
    "payload": {
      "cmd": "faq"
    }
  },
  "ctx_api": "<VK API context>"
}
```

Supported commands:

```text
faq
about
back
```

### Egress

VK API message update:

```text
peer_id = 20001
conversation_message_id = 345
message = <menu text>
keyboard = CommonKeyboard.main()
```

VK API callback answer:

```json
{
  "event_id": "123456",
  "user_id": 10001,
  "peer_id": 20001,
  "event_data": {
    "type": "show_snackbar",
    "text": "Обновлено"
  }
}
```

Unsupported command:

```text
Ingress:
cmd = "unknown"

Egress:
No VK API message update.
No callback answer.
```

---

## 4. VK → Bot: Incoming Message

### Ingress

```text
user_id = 10001
peer_id = 20001
text = "Здравствуйте"
```

### Egress

VK API:

```text
message = <welcome text>
keyboard = CommonKeyboard.main()
```

Command message:

```text
Ingress:
text = "/command"

Egress:
No VK API call.
```

---

## 5. VK → Bot: Registration Code

### Ingress

```text
user_id = 10001
peer_id = 20001
text = "123456"
```

Valid code:

```text
Exactly 6 digits.
```

### Egress

```text
DeepLinkService.handle_vk_code(
    code="123456",
    user_id=10001,
    peer_id=20001,
    send_message=message.answer,
)
```

Invalid code:

```text
12345
1234567
12345a
```

Egress:

```text
Regular welcome message flow.
```

## 6. Error Egresss

VK API error during message send:

```json
{
  "status": "failed",
  "message_id": "01JTEST000000000000000001",
  "channel_kind": "vk",
  "error_code": "VK_API_ERROR",
  "error_text": "<VK API error>"
}
```

VK API error during callback processing:

```text
No successful Egress.
Exception is logged.
Handler terminates according to its current error-handling logic.
```
