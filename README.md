
# Meeting Room Booking API

REST API для бронирования двух переговорных комнат — A и B.

Приложение позволяет:
- создавать бронирования;
- отменять активные бронирования;
- просматривать список активных бронирований;
- проверять доступность комнат и корректность временных интервалов.

## Установка и запуск

Для работы проекта требуется Python 3.12.

1. Клонировать репозиторий:

```bash
git clone https://github.com/kseniabunina20-cell/python_project.git
cd python_project
```

2. Создать виртуальное окружение:

```bash
python -m venv .venv
```

3. Активировать виртуальное окружение:

```bash
.venv\Scripts\activate
```

4. Установить зависимости:

```bash
pip install -r requirements-dev.txt
```

5. Запустить приложение:

```bash
python -m uvicorn app:app
```

После запуска API будет доступно по адресу:

http://127.0.0.1:8000


## Примеры HTTP-запросов

### 1. Создание бронирования

**Запрос:**

```http
POST /bookings
Content-Type: application/json

{
  "id": "b1",
  "room": "A",
  "start": 10,
  "end": 12
}
```

**Успешный ответ:**

Статус: `201 Created`

```json
{
  "id": "b1"
}
```

### 2. Просмотр активных бронирований

**Запрос:**

```http
GET /state
```

**Ответ:**

Статус: `200 OK`

```json
{
  "active_ids": ["b1"]
}
```

### 3. Отмена бронирования

**Запрос:**

```http
DELETE /bookings/b1
```

**Ответ:**

Статус: `204 No Content`

Тело ответа отсутствует.

### 4. Пример ошибки

Если бронирование пересекается с уже существующим в той же комнате:

**Ответ:**

Статус: `409 Conflict`

```json
{
  "detail": "overlap"
}
```

## Проверки GitHub Actions

- [Неудачный запуск](https://github.com/kseniabunina20-cell/python_project/actions/runs/49527127454)
- [Успешный запуск после исправления](https://github.com/kseniabunina20-cell/python_project/actions/runs/49529017877)
