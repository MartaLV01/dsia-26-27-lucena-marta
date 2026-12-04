
"""Pruebas unitarias de los esquemas de la API."""

import pytest
from pydantic import ValidationError

from api.schemas import TagsRequest, BookRequest, CombinedRequest, BookRecommendation


def test_tags_request_valid():
    request = TagsRequest(tags=[" fantasy ", "adventure"])

    assert request.tags == ["fantasy", "adventure"]
    assert request.n_recommendations == 5


def test_book_request_valid():
    request = BookRequest(book_id=1)

    assert request.book_id == 1
    assert request.n_recommendations == 5


def test_combined_request_valid():
    request = CombinedRequest(
        book_id=1,
        tags=[" fantasy "],
        n_recommendations=10,
    )

    assert request.book_id == 1
    assert request.tags == ["fantasy"]
    assert request.n_recommendations == 10


@pytest.mark.parametrize("n", [1, 5, 10, 20])
def test_valid_number_of_recommendations(n):
    request = TagsRequest(tags=["fantasy"], n_recommendations=n)

    assert request.n_recommendations == n


@pytest.mark.parametrize("n", [0, -1, 21, 100])
def test_invalid_number_of_recommendations(n):
    with pytest.raises(ValidationError):
        TagsRequest(tags=["fantasy"], n_recommendations=n)


@pytest.mark.parametrize("book_id", [0, -1])
def test_invalid_book_id(book_id):
    with pytest.raises(ValidationError):
        BookRequest(book_id=book_id)


def test_empty_tags_are_rejected():
    with pytest.raises(ValidationError):
        TagsRequest(tags=[])


def test_blank_tags_are_rejected():
    with pytest.raises(ValidationError):
        TagsRequest(tags=["   "])


def test_combined_request_rejects_empty_tags():
    with pytest.raises(ValidationError):
        CombinedRequest(book_id=1, tags=[])

#PAra comprobar las recomendaciones (lo que ve el user)
def test_book_recommendation_valid():
    book = BookRecommendation(
        book_id=1,
        title="The Hunger Games",
        authors="Suzanne Collins",
        original_publication_year=2008,
        average_rating=4.3,
        image_url="https://example.com/book.jpg",
        similarity=0.92,
        tags=["dystopia", "fantasy"],
    )

    assert book.book_id == 1
    assert book.title == "The Hunger Games"
    assert book.original_publication_year == 2008
    assert book.tags == ["dystopia", "fantasy"]


def test_book_recommendation_optional_fields():
    book = BookRecommendation(
        book_id=1,
        title="The Hunger Games",
        similarity=0.92,
    )

    assert book.authors is None
    assert book.original_publication_year is None
    assert book.average_rating is None
    assert book.image_url is None
    assert book.tags == []


@pytest.mark.parametrize("similarity", [-0.1, 1.1])
def test_invalid_similarity(similarity):
    with pytest.raises(ValidationError):
        BookRecommendation(
            book_id=1,
            title="The Hunger Games",
            similarity=similarity,
        )