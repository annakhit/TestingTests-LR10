# TestingTests — лабораторная работа №10

Учебный сервис на FastAPI с автотестами, которые запускаются в **GitHub Actions**
при каждом коммите.

## Состав

| Файл | Назначение |
| --- | --- |
| `app/main.py` | HTTP-слой: маршруты FastAPI |
| `app/stats.py` | бизнес-логика: разбор чисел и описательная статистика |
| `tests/test_api.py` | функциональные тесты HTTP-слоя (`fastapi.testclient`) |
| `tests/test_stats.py` | юнит-тесты бизнес-логики |
| `.github/workflows/tests.yml` | CI: pytest × Python 3.11/3.12/3.13, coverage, артефакты |

## Эндпоинты

| Метод и путь | Ответ |
| --- | --- |
| `GET /` | стартовая HTML-страница |
| `GET /hello` | `{"message": "Hello world!"}` |
| `GET /about` | `{"message": "О сайте", "version": "1.0.0"}` |
| `GET /users/123` | `{"user_id": 123}` |
| `GET /users?name=Bob&age=30` | `{"user_name": "Bob", "user_age": 30}` |
| `GET /stats?values=1,2,2,5` | `count/min/max/sum/mean/median/mode` |
| `GET /notfound` | `404 {"message": "Resource Not Found"}` |
| `GET /docs` | Swagger UI |

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements-dev.txt
uvicorn app.main:app --reload   # http://127.0.0.1:8000
```

## Запуск тестов

```bash
python -m pytest -v --cov=app --cov-report=term-missing
```

Отчёты в формате JUnit XML и Cobertura пишутся в каталог `reports/` и
выгружаются из CI как артефакт `test-report-py<версия>`.

## CI

Workflow `.github/workflows/tests.yml` срабатывает на `push` в любую ветку,
на `pull_request` и вручную (`workflow_dispatch`). Матрица — Python 3.11, 3.12,
3.13; сборка падает, если хотя бы один тест не прошёл.
