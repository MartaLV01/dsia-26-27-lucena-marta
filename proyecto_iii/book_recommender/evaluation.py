
"""
Generación y evaluación de consultas para el recomendador de libros.
"""

import numpy as np
import pandas as pd

from book_recommender.recommender import BookRecommender
from book_recommender.metrics import RecommenderMetrics

def generate_evaluation_queries(
    recommender: BookRecommender,
    n_queries: int = 20,
    random_state: int = 42,
) -> dict[str, list[dict]]:
    """
    Genera consultas de evaluación a partir del catálogo del recomendador

    Se generan tres grupos:
    - Consultas basadas en libros
    - Consultas basadas en etiquetas
    - Consultas combinadas

    Args:
        recommender: Recomendador previamente entrenado
        n_queries: Número de consultas por grupo
        random_state: Semilla para garantizar reproducibilidad

    Returns:
        Diccionario con los tres grupos de consultas
    """

    if not recommender.is_fitted_:
        raise RuntimeError("El recomendador todavía no está entrenado")

    if n_queries < 1:
        raise ValueError("El número de consultas debe ser positivo")

    rng = np.random.default_rng(random_state)

    books = recommender.books_

    # Seleccionamos libros que tengan contenido temático
    books_with_content = books[
        books["content"].fillna("").str.strip() != ""
    ]

    if len(books_with_content) < n_queries:
        raise ValueError("No hay suficientes libros con contenido para generar las consultas de evaluación")

    # Recuperamos las etiquetas originales del catálogo
    tag_columns = [
        column for column in books.columns
        if column.startswith("tag_")
    ]

    available_tags = sorted({
        str(tag).strip()
        for column in tag_columns
        for tag in books[column].dropna()
        if str(tag).strip()
    })

    if not available_tags:
        raise ValueError("El catálogo no contiene etiquetas disponibles")

    # Comprobamos qué etiquetas reconoce realmente TF-IDF
    usable_tags = [
        tag for tag in available_tags
        if recommender.vectorizer.transform([tag]).nnz > 0
    ]

    if not usable_tags:
        raise ValueError("Ninguna etiqueta del catálogo está presente en el vocabulario del recomendador")

    # Seleccionamos libros diferentes de forma reproducible
    selected_books = rng.choice(
        books_with_content["book_id"].to_numpy(),
        size=n_queries,
        replace=False,
    )

    # Seleccionamos etiquetas de forma reproducible
    selected_tags = rng.choice(
        usable_tags,
        size=n_queries,
        replace=len(usable_tags) < n_queries,
    )

    book_queries = [
        {"book_ids": [int(book_id)]}
        for book_id in selected_books
    ]

    tag_queries = [
        {"tags": [str(tag)]}
        for tag in selected_tags
    ]

    combined_queries = [
        {
            "book_ids": [int(book_id)],
            "tags": [str(tag)],
        }
        for book_id, tag in zip(selected_books, selected_tags)
    ]

    return {
        "book_queries": book_queries,
        "tag_queries": tag_queries,
        "combined_queries": combined_queries,
    }


def generate_offline_evaluation_queries(
    recommender: BookRecommender,
    ratings: pd.DataFrame,
    n_users: int = 100,
    random_state: int = 42,
) -> dict[str, list[dict]]:
    """
    Genera consultas de evaluación offline a partir de las valoraciones
    históricas de los usuarios

    Solo se consideran positivas las valoraciones iguales o superiores a 4

    Para cada usuario se generan tres tipos de consultas:
    - Por libro
    - Por etiquetas
    - Combinada (libro y etiquetas)

    Los libros relevantes son aquellos que el usuario valoró positivamente
    y que cumplen los criterios temáticos de cada consulta
    """
    if not recommender.is_fitted_:
        raise RuntimeError("El recomendador todavía no está entrenado")

    if n_users < 1:
        raise ValueError("El número de usuarios debe ser positivo")

    required_columns = {"user_id", "book_id", "rating"}
    missing_columns = required_columns - set(ratings.columns)

    if missing_columns:
        raise ValueError(
            f"Faltan columnas en ratings: {sorted(missing_columns)}"
        )

    books = recommender.books_
    tag_columns = [
        column for column in books.columns
        if column.startswith("tag_")
    ]

    if not tag_columns:
        raise ValueError("El catálogo no contiene columnas de etiquetas")

    # Construimos un diccionario: book_id -> etiquetas del libro
    book_tags = {}

    for row in books[["book_id"] + tag_columns].itertuples(
        index=False, name=None
    ):
        book_id = int(row[0])

        tags = {
            str(tag).strip().lower()
            for tag in row[1:]
            if pd.notna(tag) and str(tag).strip()
        }

        book_tags[book_id] = tags

    # Solo utilizamos valoraciones positivas (4 o 5 estrellas)
    positive_ratings = ratings[ratings["rating"] >= 4]

    # Excluimos libros que no estén en el catálogo del recomendador
    positive_ratings = positive_ratings[
        positive_ratings["book_id"].isin(book_tags)
    ]

    queries = {
        "book_queries": [],
        "tag_queries": [],
        "combined_queries": [],
    }

    rng = np.random.default_rng(random_state)

    users = positive_ratings["user_id"].unique()
    users = rng.permutation(users)

    users_processed = 0

    for user_id in users:
        if users_processed >= n_users:
            break

        user_books = set(
            positive_ratings.loc[
                positive_ratings["user_id"] == user_id,
                "book_id",
            ].astype(int)
        )

        if len(user_books) < 2:
            continue

        # Agrupamos los libros positivos del usuario por etiqueta
        # Así podemos localizar libros relacionados sin comparar
        # todos los libros entre sí
        books_by_tag = {}

        for book_id in user_books:
            for tag in book_tags[book_id]:
                books_by_tag.setdefault(tag, set()).add(book_id)

        if not books_by_tag:
            continue

        # Consulta por etiquetas.
        available_tags = list(books_by_tag)

        selected_tag = str(
            rng.choice(available_tags)
        )

        relevant_tag_books = books_by_tag[selected_tag]

        # Buscamos libros de entrada que tengan otros libros positivos
        # del mismo usuario con al menos una etiqueta compartida
        valid_seeds = []

        for seed_book_id in user_books:
            related_books = set()

            for tag in book_tags[seed_book_id]:
                related_books.update(books_by_tag.get(tag, set()))

            related_books.discard(seed_book_id)

            if related_books:
                valid_seeds.append(
                    (seed_book_id, related_books)
                )

        if not valid_seeds:
            continue

        # Elegimos un libro de entrada y sus libros relevantes
        seed_book_id, relevant_book_ids = valid_seeds[
            int(rng.integers(len(valid_seeds)))
        ]

        # Consulta combinada: libro + etiqueta
        # Preferimos una etiqueta adicional que no esté en el libro
        # de entrada, para que ambas señales aporten información
        combined_tags = set()

        for related_book_id in relevant_book_ids:
            combined_tags.update(book_tags[related_book_id])

        additional_tags = combined_tags - book_tags[seed_book_id]

        if additional_tags:
            combined_tag = str(rng.choice(sorted(additional_tags)))
        else:
            combined_tag = str(
                rng.choice(sorted(book_tags[seed_book_id]))
            )

        relevant_combined_books = {
            book_id
            for book_id in relevant_book_ids
            if combined_tag in book_tags[book_id]
        }

        if not relevant_combined_books:
            continue

        # Guardamos las tres consultas del usuario
        queries["book_queries"].append({
            "user_id": int(user_id),
            "book_ids": [int(seed_book_id)],
            "relevant_book_ids": sorted(
                int(book_id) for book_id in relevant_book_ids
            ),
        })

        queries["tag_queries"].append({
            "user_id": int(user_id),
            "tags": [selected_tag],
            "relevant_book_ids": sorted(
                int(book_id) for book_id in relevant_tag_books
            ),
        })

        queries["combined_queries"].append({
            "user_id": int(user_id),
            "book_ids": [int(seed_book_id)],
            "tags": [combined_tag],
            "relevant_book_ids": sorted(
                int(book_id) for book_id in relevant_combined_books
            ),
        })

        users_processed += 1

    if users_processed == 0:
        raise ValueError(
            "No se han encontrado usuarios con suficientes libros "
            "valorados positivamente y relacionados temáticamente"
        )

    return queries


def evaluate_recommender(
    recommender: BookRecommender,
    n_queries: int = 20,
    n_recommendations: int = 5,
    random_state: int = 42,
    ratings: pd.DataFrame | None = None,
    n_users: int = 100,
) -> dict:
    """
    Evalúa el recomendador utilizando consultas generadas
    dinámicamente a partir de su propio catálogo

    Evalúa tres modalidades:
    - Consultas basadas en libros
    - Consultas basadas en etiquetas
    - Consultas combinadas

    1. Evaluación general:
       - Similitud media
       - Diversidad intra-lista
       - Cobertura del catálogo

    2. Evaluación offline (si se proporcionan ratings):
       - Hit Rate@K para consultas por libro
       - Hit Rate@K para consultas por etiquetas
       - Hit Rate@K para consultas combinadas

    Args:
        recommender: Recomendador previamente entrenado
        n_queries: Número de consultas por grupo
        n_recommendations: Numero de recomendaciones
        random_state: Semilla para garantizar reproducibilidad

    Returns:
        Devuelve las métricas y un registro de los errores

    """

    if not recommender.is_fitted_:
        raise RuntimeError("El recomendador todavía no está entrenado")

    metrics_calculator = RecommenderMetrics()

    # 1- EVALUCION GENERAL
    queries_by_type = generate_evaluation_queries(
        recommender=recommender,
        n_queries=n_queries,
        random_state=random_state,
    )

    #metrics_calculator = RecommenderMetrics()
    #evaluation_results = {}
    general_results = {}

    for query_type, queries in queries_by_type.items():
        recommendations_list = []
        similarities = []
        diversities = []
        errors = []

        for index, query in enumerate(queries, start=1):
            try:
                recommendations = recommender.recommend(
                    **query,
                    n_recommendations=n_recommendations,
                )

                recommendations_list.append(recommendations)

                similarities.append(
                    metrics_calculator.average_similarity(
                        recommendations
                    )
                )

                diversities.append(
                    metrics_calculator.intra_list_diversity(
                        recommendations,
                        recommender,
                    )
                )

            except (ValueError, RuntimeError, KeyError) as error:
                errors.append({
                    "query_number": index,
                    "message": str(error),
                })

        successful_queries = len(recommendations_list)
        failed_queries = len(errors)

        if successful_queries > 0:
            average_similarity = float(np.mean(similarities))
            intra_list_diversity = float(np.mean(diversities))

            catalog_coverage = metrics_calculator.catalog_coverage(
                recommendations_list,
                catalog_size=len(recommender.books_),
            )
        else:
            average_similarity = None
            intra_list_diversity = None
            catalog_coverage = None

        general_results[query_type] = {
            "queries_requested": len(queries),
            "queries_succeeded": successful_queries,
            "queries_failed": failed_queries,
            "average_similarity": average_similarity,
            "intra_list_diversity": intra_list_diversity,
            "catalog_coverage": catalog_coverage,
            "errors": errors,
        }

    #return evaluation_results

    # 2- EVALUACIÓN OFFLINE
    offline_results = None

    if ratings is not None:
        offline_queries = generate_offline_evaluation_queries(
            recommender=recommender,
            ratings=ratings,
            n_users=n_users,
            random_state=random_state,
        )

        offline_results = {}

        for query_type, queries in offline_queries.items():
            hit_rates = []
            errors = []

            for index, query in enumerate(queries, start=1):
                try:
                    # Solo pasamos al recomendador los parámetros
                    # que necesita para generar recomendaciones
                    recommendation_query = {
                        key: query[key]
                        for key in ("book_ids", "tags")
                        if key in query
                    }

                    recommendations = recommender.recommend(
                        **recommendation_query,
                        n_recommendations=n_recommendations,
                    )

                    hit_rate = metrics_calculator.hit_rate_at_k(
                        recommendations=recommendations,
                        relevant_book_ids=query["relevant_book_ids"],
                        k=n_recommendations,
                    )

                    hit_rates.append(hit_rate)

                except (ValueError, RuntimeError, KeyError) as error:
                    errors.append({
                        "query_number": index,
                        "user_id": query["user_id"],
                        "message": str(error),
                    })

            successful_queries = len(hit_rates)
            failed_queries = len(errors)

            if successful_queries > 0:
                average_hit_rate = float(np.mean(hit_rates))
            else:
                average_hit_rate = None

            offline_results[query_type] = {
                "k": n_recommendations,
                "queries_requested": len(queries),
                "queries_succeeded": successful_queries,
                "queries_failed": failed_queries,
                "hit_rate_at_k": average_hit_rate,
                "errors": errors,
            }

    # 3- RESULTADO CONJUNTO
    return {
        "general_evaluation": general_results,
        "offline_evaluation": offline_results,
    }
