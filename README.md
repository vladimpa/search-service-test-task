# Search Service

Простой поисковик по текстам документов. Хранит данные в PostgreSQL, поисковый индекс в Elasticsearch.

## Технологии

- **Python 3.11** + **FastAPI** — асинхронный веб-фреймворк
- **PostgreSQL 15** — база данных
- **Elasticsearch 8.11** — поисковый движок
- **SQLAlchemy** (async) — ORM
- **Docker** + **Docker Compose** — контейнеризация

## Структура проекта

```
search-service/
├── app/
│   ├── main.py              # Точка входа FastAPI
│   ├── config.py            # Настройки (БД, ES)
│   ├── database.py          # Подключение к БД (async SQLAlchemy)
│   ├── models.py            # SQLAlchemy модель Document
│   ├── schemas.py           # Pydantic схемы
│   ├── elastic.py           # Работа с Elasticsearch
│   ├── crud.py              # CRUD операции
│   ├── seed.py              # Загрузка данных из CSV
│   └── routers/
│       └── documents.py     # Эндпоинты API
├── tests/
│   ├── conftest.py          # Фикстуры pytest
│   └── test_api.py          # Функциональные тесты
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── docs.json                # OpenAPI спецификация
```

## Требования

- Docker
- Docker Compose

## Запуск

```bash
# Клонировать репозиторий
cd search-service

# Запустить все сервисы
docker-compose up --build
```

При первом запуске данные из `posts.csv` автоматически загрузятся в PostgreSQL и Elasticsearch.

После запуска сервис будет доступен по адресу: http://localhost:8000

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## API

### Поиск документов

```
GET /api/search?q={текст}
```

Параметры:
- `q` (обязательный) — поисковый запрос

Ответ:
```json
{
  "results": [
    {
      "id": 1,
      "rubrics": ["VK-111", "VK-222"],
      "text": "Текст документа...",
      "created_date": "2019-01-01T12:00:00"
    }
  ],
  "total": 1
}
```

### Удаление документа

```
DELETE /api/documents/{id}
```

Ответ:
- `204 No Content` — успешное удаление
- `404 Not Found` — документ не найден

## Тестирование

```bash
# Установить зависимости
pip install -r requirements.txt

# Запустить тесты
python -m pytest tests/ -v
```

## Примечания

- Данные из `posts.csv` загружаются только при первом запуске (если БД пуста)
- Поиск возвращает первые 20 результатов, отсортированных по дате создания
- При удалении документа он удаляется как из PostgreSQL, так и из Elasticsearch