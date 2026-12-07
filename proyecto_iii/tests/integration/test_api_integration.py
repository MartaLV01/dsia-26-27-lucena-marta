"""
Tests de integración de la API de recomendaciones
"""

import importlib
import logging

import pytest
import pandas as pd

from fastapi.testclient import TestClient

# esto es lo mismo que poner: @pytest.mark.integration
# encima de todos los test de este archivo
pytestmark = pytest.mark.integration

@pytest.fixture
def api_client(monkeypatch):
    """Crea un cliente de pruebas con un modelo de prueba"""

    api_module = importlib.import_module("api.app")

    # Creamos el modelo simulado
    fake_model = FakeBookRecommender()

    # Sustituimos load_model() para evitar cargar el modelo real
    monkeypatch.setattr(
        api_module,
        "load_model",
        lambda: fake_model,
    )

    # Iniciamos la aplicación y activamos su lifespan
    with TestClient(
        api_module.app,
        raise_server_exceptions=False,
    ) as client:
        yield client # proporciona el cliente a cada test

class FakeBookRecommender:
    """Modelo simulado para probar los endpoints de la API."""

    def __init__(self):
        self.books_ = pd.DataFrame([
            {
                "book_id": 1,
                "title": "Libro de fantasía",
                "tag_1": "fantasy",
                "tag_2": "magic",
                "tag_3": "adventure",
                "tag_4": None,
                "tag_5": None,
            },
            {
                "book_id": 2,
                "title": "Libro de ciencia ficción",
                "tag_1": "science-fiction",
                "tag_2": "dystopia",
                "tag_3": "fiction",
                "tag_4": None,
                "tag_5": None,
            },
            {
                "book_id": 3,
                "title": "Otro libro de fantasía",
                "tag_1": "fantasy",
                "tag_2": "magic",
                "tag_3": "adventure",
                "tag_4": None,
                "tag_5": None,
            },
        ])

    def recommend(self, book_ids=None, tags=None, n_recommendations=5):
        """Devuelve recomendaciones ficticias"""

        recommendations = self.books_.copy()

        if book_ids:
            recommendations = recommendations[
                ~recommendations["book_id"].isin(book_ids)
            ]

        if tags:
            recommendations = recommendations[
                recommendations[
                    ["tag_1", "tag_2", "tag_3", "tag_4", "tag_5"]
                ].isin(tags).any(axis=1)
            ]

        recommendations = recommendations.head(n_recommendations).copy()
        recommendations["similarity"] = 0.9
        recommendations["authors"] = "Autor de prueba"
        recommendations["original_publication_year"] = 2020
        recommendations["average_rating"] = 4.0
        recommendations["image_url"] = None

        return recommendations


def test_home(api_client):
    """Comprueba que el endpoint principal funciona"""

    response = api_client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Book Recommender API funcionando correctamente",
        "status": "ok",
    }


def test_health(api_client):
    """Comprueba que la API informa de que el modelo está cargado"""

    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "model_loaded": True,
    }

def test_get_books(api_client):
    """Comprueba que la API devuelve el listado de libros"""

    response = api_client.get("/books")

    assert response.status_code == 200 # petición se ha procesado correctamente

    data = response.json()

    assert data["total"] == 3
    assert len(data["books"]) == 3

    titles = [book["title"] for book in data["books"]]

    assert titles == sorted(titles)

def test_recommend_by_tags(api_client):
    """Comprueba que la API recomienda libros a partir de etiquetas"""

    response = api_client.post(
        "/recommend/tags",
        json={
            "tags": ["fantasy"],
            "n_recommendations": 2,
        },
    )

    assert response.status_code == 200

    recommendations = response.json()

    assert len(recommendations) == 2

    # Comprobamos la estructura de las recomendaciones.
    for book in recommendations:
        assert "book_id" in book
        assert "title" in book
        assert "similarity" in book
        assert "tags" in book

        assert 0 <= book["similarity"] <= 1

def test_request_id_header(api_client):
    """Comprueba que cada petición incluye un request_id en la cabecera"""

    response = api_client.get("/")

    assert response.status_code == 200
    assert "X-Request-ID" in response.headers
    assert response.headers["X-Request-ID"]


def test_request_id_is_unique(api_client):
    """Comprueba que cada petición recibe un identificador diferente"""

    response_1 = api_client.get("/")
    response_2 = api_client.get("/")

    request_id_1 = response_1.headers["X-Request-ID"]
    request_id_2 = response_2.headers["X-Request-ID"]

    assert request_id_1 != request_id_2


def test_request_id_in_error_responses(api_client):
    """Comprueba que los errores HTTP y de validación incluyen el request_id"""

    # Error HTTP 404
    response_http = api_client.get("/endpoint-inexistente")

    assert response_http.status_code == 404
    assert response_http.json()["request_id"] == response_http.headers["X-Request-ID"]

    # Error de validación 422
    response_validation = api_client.post(
        "/recommend/tags",
        json={},
    )

    assert response_validation.status_code == 422
    assert response_validation.json()["request_id"] == response_validation.headers["X-Request-ID"]

def test_request_id_in_unexpected_error(api_client, caplog):
    """Comprueba que los errores 500 incluyen request_id y registran la latencia"""

    api_module = importlib.import_module("api.app")
    caplog.set_level(logging.INFO, logger="api.app")

    @api_module.app.get("/test-unexpected-error")
    async def unexpected_error():
        raise RuntimeError("Error interno de prueba")

    response = api_client.get("/test-unexpected-error")

    assert response.status_code == 500

    request_id = response.json()["request_id"]

    assert request_id
    assert response.headers["X-Request-ID"] == request_id

    # Comprobamos que el middleware registra la petición y su latencia
    middleware_logs = [
        record.getMessage()
        for record in caplog.records
        if "Petición completada" in record.getMessage()
    ]

    assert any(
        f"request_id={request_id}" in message
        and "status=500" in message
        and "latency_ms=" in message
        for message in middleware_logs
    )