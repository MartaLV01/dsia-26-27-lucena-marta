
"""
Tests unitarios del cliente API del frontend.
"""

from unittest.mock import Mock, patch

import pytest
import requests

from frontend.api_client import (
    get_books,
    get_available_tags,
    get_recommendations,
)


API_URL = "http://127.0.0.1:8000"


def test_get_books():
    """Comprueba que se obtiene correctamente el catálogo."""

    expected_books = [
        {"book_id": 1, "title": "The Hunger Games"},
        {"book_id": 2, "title": "Harry Potter"},
    ]

    response = Mock()
    response.json.return_value = {"books": expected_books}

    with patch("frontend.api_client.requests.get", return_value=response) as mock_get:
        result = get_books(API_URL)

    mock_get.assert_called_once_with(
        f"{API_URL}/books",
        timeout=30,
    )
    response.raise_for_status.assert_called_once()
    assert result == expected_books


def test_get_available_tags():
    """Comprueba que se obtienen correctamente las etiquetas."""

    expected_tags = ["fantasy", "romance", "mystery"]

    response = Mock()
    response.json.return_value = {"tags": expected_tags}

    with patch("frontend.api_client.requests.get", return_value=response) as mock_get:
        result = get_available_tags(API_URL)

    mock_get.assert_called_once_with(
        f"{API_URL}/tags",
        timeout=30,
    )
    response.raise_for_status.assert_called_once()
    assert result == expected_tags


def test_get_recommendations():
    """Comprueba que se envía correctamente la petición de recomendaciones."""

    expected_recommendations = [
        {"book_id": 10, "title": "Example Book", "similarity": 0.95}
    ]

    endpoint = "book"
    payload = {
        "book_id": 1,
        "n_recommendations": 5,
    }

    response = Mock()
    response.json.return_value = expected_recommendations

    with patch("frontend.api_client.requests.post", return_value=response) as mock_post:
        result = get_recommendations(API_URL, endpoint, payload)

    mock_post.assert_called_once_with(
        f"{API_URL}/recommend/{endpoint}",
        json=payload,
        timeout=60,
    )
    response.raise_for_status.assert_called_once()
    assert result == expected_recommendations


def test_get_recommendations_http_error():
    """Comprueba que se propaga un error HTTP."""

    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError(
        "404 Not Found"
    )

    with patch("frontend.api_client.requests.post", return_value=response):
        with pytest.raises(requests.HTTPError):
            get_recommendations(
                API_URL,
                "book",
                {"book_id": 999999, "n_recommendations": 5},
            )


def test_get_recommendations_connection_error():
    """Comprueba que se propaga un error de conexión."""

    with patch(
        "frontend.api_client.requests.post",
        side_effect=requests.ConnectionError("API no disponible"),
    ):
        with pytest.raises(requests.ConnectionError):
            get_recommendations(
                API_URL,
                "book",
                {"book_id": 1, "n_recommendations": 5},
            )
