"""FastAPI-приложение TestingTests: учебный сервис для ЛР по тестированию."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse

from app import __version__
from app.stats import StatsError, describe

BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_DIR = BASE_DIR / "public"

app = FastAPI(
    title="TestingTests",
    description="Учебное приложение для лабораторной работы по CI",
    version=__version__,
)


@app.get("/", include_in_schema=False)
def root() -> FileResponse:
    """Отдать стартовую HTML-страницу."""
    return FileResponse(PUBLIC_DIR / "index.html")


@app.get("/hello")
def hello() -> dict[str, str]:
    """Проверка живости сервиса."""
    return {"message": "Hello world!"}


@app.get("/about")
def about() -> dict[str, str]:
    """Сведения о сервисе."""
    return {"message": "О сайте", "version": __version__}


@app.get("/users/{user_id}")
def user_by_id(user_id: int) -> dict[str, int]:
    """Пользователь по идентификатору."""
    return {"user_id": user_id}


@app.get("/users")
def users(
    name: str = Query(..., min_length=1),
    age: int = Query(..., ge=0, le=150),
) -> dict[str, str | int]:
    """Пользователь по имени и возрасту (параметры строки запроса)."""
    return {"user_name": name, "user_age": age}


@app.get("/stats")
def stats(values: str = Query(..., description="Числа через запятую")) -> dict[str, float | int]:
    """Описательная статистика по переданному ряду чисел."""
    try:
        return describe(values)
    except StatsError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/notfound", include_in_schema=False)
def notfound() -> JSONResponse:
    """Эндпоинт, который всегда отвечает 404 (для проверки обработки ошибок)."""
    return JSONResponse(status_code=404, content={"message": "Resource Not Found"})
