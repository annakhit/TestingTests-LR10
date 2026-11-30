"""Функциональные тесты HTTP-слоя через fastapi.testclient."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestRoot:
    def test_index_returns_html(self) -> None:
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"].lower()
        assert "TestingTests" in response.text


class TestHello:
    def test_returns_message(self) -> None:
        response = client.get("/hello")
        assert response.status_code == 200
        assert response.json() == {"message": "Hello world!"}


class TestAbout:
    def test_returns_version(self) -> None:
        response = client.get("/about")
        assert response.status_code == 200
        body = response.json()
        assert body["message"] == "О сайте"
        assert body["version"] == "1.0.0"


class TestUsers:
    def test_user_by_id(self) -> None:
        response = client.get("/users/123")
        assert response.status_code == 200
        assert response.json() == {"user_id": 123}

    def test_user_by_id_not_integer(self) -> None:
        assert client.get("/users/abc").status_code == 422

    def test_user_by_query(self) -> None:
        response = client.get("/users", params={"name": "Bob", "age": 30})
        assert response.status_code == 200
        assert response.json() == {"user_name": "Bob", "user_age": 30}

    @pytest.mark.parametrize("age", [-1, 151])
    def test_user_age_out_of_range(self, age: int) -> None:
        response = client.get("/users", params={"name": "Bob", "age": age})
        assert response.status_code == 422

    def test_user_without_params(self) -> None:
        assert client.get("/users").status_code == 422


class TestStats:
    def test_valid_values(self) -> None:
        response = client.get("/stats", params={"values": "1,2,2,5"})
        assert response.status_code == 200
        assert response.json()["median"] == 2.0
        assert response.json()["mode"] == 2.0

    def test_empty_values_returns_400(self) -> None:
        response = client.get("/stats", params={"values": ""})
        assert response.status_code == 400
        assert "пустой" in response.json()["detail"]

    def test_garbage_values_returns_400(self) -> None:
        response = client.get("/stats", params={"values": "1,abc"})
        assert response.status_code == 400
        assert "не число" in response.json()["detail"]

    def test_missing_values_returns_422(self) -> None:
        assert client.get("/stats").status_code == 422


class TestNotFound:
    def test_notfound_endpoint(self) -> None:
        response = client.get("/notfound")
        assert response.status_code == 404
        assert response.json() == {"message": "Resource Not Found"}
