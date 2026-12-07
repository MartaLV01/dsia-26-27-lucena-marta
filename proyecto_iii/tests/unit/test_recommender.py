
import pandas as pd
import pytest

from book_recommender.recommender import BookRecommender


@pytest.fixture
def sample_books():
    """Catálogo pequeño para probar el recomendador."""
    return pd.DataFrame({
        "book_id": [1, 2, 3, 4, 5, 6],
        "title": [
            "Libro de magia",
            "Libro de dragones",
            "Historia de fantasía",
            "Historia romántica",
            "Novela de amor",
            "Aventura fantástica",
        ],
        #"content": [
        #    "magia fantasía aventura hechizos",
        #    "dragones magia fantasía aventura",
        #    "fantasía magia reino aventura",
        #    "romance amor historia sociedad",
        #    "amor romance novela sentimientos",
        #],
        "content": [
            "fantasy magic adventure",
            "fantasy magic dragons",
            "fantasy magic kingdom",
            "romance love story",
            "romance love novel",
            "fantasy adventure dragons",
        ],
        "tag_1": [
            "fantasy", "fantasy", "fantasy",
            "romance", "romance", "fantasy",
        ],
        "tag_2": [
            "magic", "magic", "magic",
            "love", "love", "adventure",
        ],
        "tag_3": [
            "adventure", "dragons", "kingdom",
            None, None, "dragons",
        ],
    })


@pytest.fixture
def fitted_recommender(sample_books):
    """Recomendador entrenado con el catálogo de prueba."""
    recommender = BookRecommender()
    recommender.fit(sample_books)
    return recommender

"""
Que el modelo se entrena correctamente
Que recomienda libros parecidos al libro seleccionado
Que admite varios libros y etiquetas
Que excluye los libros que el usuario ya ha seleccionado
Que controla los errores cuando recibe datos incorrectos
"""
def test_fit_trains_recommender(sample_books):
    recommender = BookRecommender()

    result = recommender.fit(sample_books)

    assert result is recommender
    assert recommender.is_fitted_
    #assert recommender.tfidf_matrix_.shape[0] == 5
    assert recommender.tfidf_matrix_.shape[0] == 6


def test_recommend_returns_similar_books(fitted_recommender):
    recommendations = fitted_recommender.recommend(
        book_ids=[1],
        n_recommendations=2,
    )

    assert len(recommendations) == 2
    assert 1 not in recommendations["book_id"].values
    assert "similarity" in recommendations.columns
    #assert recommendations.iloc[0]["book_id"] in [2, 3]
    assert recommendations.iloc[0]["book_id"] in [2, 3, 6]


def test_recommend_accepts_multiple_books_and_tags(fitted_recommender):
    recommendations = fitted_recommender.recommend(
        book_ids=[1, 2],
        #tags=["fantasía", "magia"],
        tags=["fantasy", "magic"],
        n_recommendations=3,
    )

    assert len(recommendations) == 3
    assert not {1, 2}.intersection(recommendations["book_id"])


def test_recommend_requires_preferences(fitted_recommender):
    with pytest.raises(ValueError):
        fitted_recommender.recommend()


def test_recommend_requires_fitted_model():
    recommender = BookRecommender()

    with pytest.raises(RuntimeError):
        recommender.recommend(book_ids=[1])


def test_fit_rejects_duplicate_book_ids(sample_books):
    sample_books = pd.concat(
        [sample_books, sample_books.iloc[[0]]],
        ignore_index=True,
    )

    recommender = BookRecommender()

    with pytest.raises(ValueError, match="duplicados"):
        recommender.fit(sample_books)


def test_recommend_rejects_unknown_book_ids(fitted_recommender):
    with pytest.raises(ValueError, match="identificadores"):
        fitted_recommender.recommend(book_ids=[999])


def test_recommend_rejects_invalid_number(fitted_recommender):
    with pytest.raises(ValueError):
        fitted_recommender.recommend(
            book_ids=[1],
            n_recommendations=0,
        )


def test_recommend_prioritizes_books_with_all_requested_tags(
    fitted_recommender,
):
    recommendations = fitted_recommender.recommend(
        tags=["fantasy", "magic"],
        n_recommendations=4,
    )

    recommended_ids = recommendations["book_id"].tolist()

    # Los libros que contienen ambas etiquetas deben aparecer primero.
    assert set(recommended_ids[:3]) == {1, 2, 3}

    # El cuarto libro completa las recomendaciones con una sola coincidencia.
    assert recommended_ids[3] == 6


def test_recommend_fills_requested_number_of_results(
    fitted_recommender,
):
    recommendations = fitted_recommender.recommend(
        tags=["fantasy", "magic"],
        n_recommendations=4,
    )

    assert len(recommendations) == 4


def test_recommend_combined_prioritizes_matching_tags(
    fitted_recommender,
):
    recommendations = fitted_recommender.recommend(
        book_ids=[1],
        tags=["fantasy", "magic"],
        n_recommendations=3,
    )

    recommended_ids = recommendations["book_id"].tolist()

    # El libro de entrada queda excluido.
    assert 1 not in recommended_ids

    # Los libros que contienen ambas etiquetas tienen prioridad.
    assert set(recommended_ids[:2]) == {2, 3}



def test_recommend_prioritizes_tag_matches_over_similarity():
    books = pd.DataFrame({
        "book_id": [2, 3],
        "title": ["Libro A", "Libro B"],
        "content": [
            "fantasy magic",
            "fantasy",
        ],
        "tag_1": ["fantasy", "fantasy"],
        "tag_2": ["adventure", "magic"],
        "tag_3": [None, None],
        "tag_4": [None, None],
        "tag_5": [None, None],
    })

    recommender = BookRecommender()
    recommender.fit(books)

    recommendations = recommender.recommend(
        tags=["fantasy", "magic"],
        n_recommendations=2,
    )

    recommended_ids = recommendations["book_id"].tolist()

    # El libro 2 tiene mayor similitud textual.
    # El libro 3 tiene más etiquetas coincidentes.
    # Por tanto, debe aparecer primero el libro 3.
    assert recommended_ids == [3, 2]
