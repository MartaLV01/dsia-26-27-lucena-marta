"""
Tests de integración de la API de recomendaciones
"""

import importlib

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
    with TestClient(api_module.app) as client:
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