# Лабораторная работа «Три бизнеса, один релиз»

## Вариант 2. «Переговорная на двоих»

REST API для бронирования двух переговорных комнат — A и B.

Приложение позволяет:
- создавать бронирования;
- отменять активные бронирования;
- просматривать список активных бронирований;
- проверять доступность комнат и корректность временных интервалов;
- предотвращать пересечение бронирований в одной комнате.

## Требования

Для работы проекта требуется Python 3.12.

Начальная конфигурация находится в файле `examples/config.json`:

```json
{
  "rooms": ["A", "B"]
}
```

## Установка и запуск

### Windows (CMD)

1. Клонировать репозиторий:

```cmd
git clone https://github.com/kseniabunina20-cell/python_project.git
cd python_project
```

2. Создать виртуальное окружение:

```cmd
python -m venv .venv
```

3. Активировать виртуальное окружение:

```cmd
.venv\Scripts\activate.bat
```

4. Установить зависимости:

```cmd
pip install -r requirements-dev.txt
```

5. Запустить приложение:

```cmd
python -m uvicorn app:app
```

### Linux / macOS

1. Клонировать репозиторий:

```bash
git clone https://github.com/kseniabunina20-cell/python_project.git
cd python_project
```

2. Создать виртуальное окружение:

```bash
python3 -m venv .venv
```

3. Активировать виртуальное окружение:

```bash
source .venv/bin/activate
```

4. Установить зависимости:

```bash
pip install -r requirements-dev.txt
```

5. Запустить приложение:

```bash
python -m uvicorn app:app
```

После запуска API доступно по адресу:

http://127.0.0.1:8000

Интерактивная документация Swagger:

http://127.0.0.1:8000/docs

## Альтернативный файл конфигурации

По умолчанию приложение читает `examples/config.json`.

Для использования другого файла можно задать переменную окружения `APP_CONFIG`.

Windows CMD:

```cmd
set APP_CONFIG=examples\custom_config.json
python -m uvicorn app:app
```

Linux / macOS:

```bash
APP_CONFIG=examples/custom_config.json python -m uvicorn app:app
```

В альтернативном файле должен находиться JSON с начальным списком комнат.

## HTTP API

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

**Ответ:**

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

ID активных бронирований возвращаются в отсортированном порядке.

### 3. Отмена бронирования

**Запрос:**

```http
DELETE /bookings/b1
```

**Ответ:**

Статус: `204 No Content`

Тело ответа отсутствует.

### 4. Пример ошибки

Если новое бронирование пересекается с уже существующим бронированием в той же комнате, сервис возвращает:

Статус: 409 Conflict

```json
{
  "detail": "overlap"
}
```

## Полный контрольный сценарий

Сценарий проверяет пересечения, возможность бронирования соседних интервалов, независимость комнат и освобождение интервала после отмены.

Все запросы выполняются последовательно на одном запущенном сервере.

**Шаг 1. Забронировать комнату A с 10 до 12.**

```http
POST /bookings

{
  "id": "b1",
  "room": "A",
  "start": 10,
  "end": 12
}
```

Ожидается: `201 Created`, ответ `{"id":"b1"}`.

**Шаг 2. Попробовать забронировать пересекающийся интервал A с 11 до 12.**

```http
POST /bookings

{
  "id": "b2",
  "room": "A",
  "start": 11,
  "end": 12
}
```

Ожидается: `409 Conflict`.

```json
{
  "detail": "overlap"
}
```

Состояние после отказа:

```json
{
  "active_ids": ["b1"]
}
```

**Шаг 3. Забронировать A с 12 до 13.**

```http
POST /bookings

{
  "id": "b3",
  "room": "A",
  "start": 12,
  "end": 13
}
```

Ожидается: `201 Created`.

**Шаг 4. Забронировать B с 10 до 12.**

```http
POST /bookings

{
  "id": "b4",
  "room": "B",
  "start": 10,
  "end": 12
}
```

Ожидается: `201 Created`.

**Шаг 5. Отменить первую бронь b1.**

```http
DELETE /bookings/b1
```

Ожидается: `204 No Content`, пустое тело ответа.

**Шаг 6. Повторно забронировать A с 10 до 12 под новым ID.**

```http
POST /bookings

{
  "id": "b5",
  "room": "A",
  "start": 10,
  "end": 12
}
```

Ожидается: `201 Created`.

**Шаг 7. Проверить итоговое состояние.**

```http
GET /state
```

Ожидаемый ответ:

```json
{
  "active_ids": ["b3", "b4", "b5"]
}
```

## Запуск тестов

Из корня репозитория:

```bash
python -m pytest -q
```

Проверка кода линтером Ruff:

```bash
ruff check .
```

## GitHub Actions

GitHub Actions автоматически запускает тесты и проверку Ruff при `push` и `pull_request`.

В истории проверок представлены неудачный запуск и успешный запуск после исправления:

- [Неудачный запуск](https://github.com/kseniabunina20-cell/python_project/actions/runs/49527127454)
- [Успешный запуск после исправления](https://github.com/kseniabunina20-cell/python_project/actions/runs/49529017877)

## Репозиторий

[python_project — GitHub](https://github.com/kseniabunina20-cell/python_project)