
"""
Funciones para comunicarse con la API de recomendaciones.
"""

import logging
import requests

logger = logging.getLogger(__name__)


def get_books(api_url):
    """Obtiene el catálogo de libros."""
    logger.info("Solicitando catálogo de libros a la API")

    response = requests.get(f"{api_url}/books", timeout=30)
    response.raise_for_status()

    books = response.json()["books"]

    logger.info("Catálogo de libros recibido: %s libros", len(books))

    return books


def get_available_tags(api_url):
    """Obtiene las etiquetas disponibles."""
    logger.info("Solicitando etiquetas disponibles a la API")

    response = requests.get(f"{api_url}/tags", timeout=30)
    response.raise_for_status()

    tags = response.json()["tags"]

    logger.info("Etiquetas recibidas: %s", len(tags))

    return tags


def get_recommendations(api_url, endpoint, payload):
    """Solicita recomendaciones a la API."""
    logger.info(
        "Enviando solicitud de recomendaciones: endpoint=%s",
        endpoint,
    )

    response = requests.post(
        f"{api_url}/recommend/{endpoint}",
        json=payload,
        timeout=60,
    )
    response.raise_for_status()

    recommendations = response.json()

    logger.info(
        "Recomendaciones recibidas correctamente: %s resultados",
        len(recommendations),
    )

    return recommendations
