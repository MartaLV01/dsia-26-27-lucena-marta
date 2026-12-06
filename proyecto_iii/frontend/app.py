"""
Interfaz de usuario del recomendador de libros.
Actualmente la version V4
"""

import logging
import requests
import streamlit as st

from book_recommender.logging_config import setup_logging

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Book Recommender",
    page_icon="📚",
    layout="wide",
)

# --------------------------------------------------
# CONFIGURACIÓN DEL LOGGING
# --------------------------------------------------

# se evita que el logging se inicie muchas veces en una misma
# sesion de la web
if not st.session_state.get("logging_configured", False):
    setup_logging(name="frontend")
    st.session_state["logging_configured"] = True

logger = logging.getLogger(__name__)

if not st.session_state.get("frontend_started", False):
    logger.info("Iniciando Book Recommender Frontend")
    st.session_state["frontend_started"] = True


# --------------------------------------------------
# ESTILO VISUAL
# --------------------------------------------------

st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(
                135deg,
                #faf7f0 0%,
                #f3eee4 100%
            );
        }

        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 3rem;
            max-width: 1150px;
        }

        h1, h2, h3 {
            color: #493b32;
        }

        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e8dfd2;
            padding: 12px;
            border-radius: 12px;
        }

        div[data-testid="stButton"] > button {
            border-radius: 10px;
            font-weight: 600;
            min-height: 45px;
        }

        div[data-testid="stRadio"] label {
            font-weight: 600;
        }

        div[data-testid="stSelectbox"],
        div[data-testid="stMultiSelect"] {
            background-color: transparent;
        }

        .main-description {
            color: #76695f;
            font-size: 1.08rem;
            margin-bottom: 1.5rem;
        }

        .section-label {
            color: #76695f;
            font-size: 0.9rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* Tarjetas de libros recomendados */
        div[class*="st-key-book_card_color_1_"] {
            background-color: #f5e8d8 !important;
            border-radius: 12px;
        }

        div[class*="st-key-book_card_color_2_"] {
            background-color: #f8edcf !important;
            border-radius: 12px;
        }

        div[class*="st-key-book_card_color_3_"] {
            background-color: #f3e3df !important;
            border-radius: 12px;
        }

        div[class*="st-key-book_card_color_4_"] {
            background-color: #ece9e2 !important;
            border-radius: 12px;
        }

    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# CABECERA
# --------------------------------------------------

st.title("📚 Book Recommender")

st.markdown(
    """
    <p class="main-description">
        Descubre tu próxima lectura favorita.
        Encuentra libros similares a los que te gustan
        o explora nuevas historias a través de sus etiquetas.
    </p>
    """,
    unsafe_allow_html=True,
)

st.divider()


# --------------------------------------------------
# FUNCIONES PARA COMUNICARSE CON LA API
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def get_books():
    logger.info("Solicitando catálogo de libros a la API")

    response = requests.get(f"{API_URL}/books", timeout=30)
    response.raise_for_status()
    #return response.json()["books"]
    books = response.json()["books"]

    logger.info("Catálogo de libros recibido: %s libros", len(books))

    return books


@st.cache_data(show_spinner=False)
def get_available_tags():
    logger.info("Solicitando etiquetas disponibles a la API")

    response = requests.get(f"{API_URL}/tags", timeout=30)
    response.raise_for_status()
    #return response.json()["tags"]
    tags = response.json()["tags"]

    logger.info("Etiquetas recibidas: %s", len(tags))

    return tags

def get_recommendations(endpoint, payload):
    logger.info(
        "Enviando solicitud de recomendaciones: endpoint=%s",
        endpoint,
    )

    response = requests.post(
        f"{API_URL}/recommend/{endpoint}",
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    #return response.json()
    recommendations = response.json()

    logger.info(
        "Recomendaciones recibidas correctamente: %s resultados",
        len(recommendations),
    )

    return recommendations

# --------------------------------------------------
# COMPROBAR CONEXIÓN CON LA API
# --------------------------------------------------

try:
    health = requests.get(f"{API_URL}/health", timeout=5)
    health.raise_for_status()

    if not health.json()["model_loaded"]:
        logger.error("La API está disponible, pero el modelo no está cargado")
        st.error("El modelo de recomendaciones no está cargado.")
        st.stop()

    if not st.session_state.get("api_connected_logged", False):
        logger.info("Conexión con la API establecida correctamente")
        st.session_state["api_connected_logged"] = True

    books = get_books()
    available_tags = get_available_tags()

except requests.RequestException:
    logger.exception("No se pudo conectar con la API o recuperar los datos")

    st.error(
        "No se puede conectar con la API. "
        "Comprueba que FastAPI está funcionando."
    )
    st.stop()


# --------------------------------------------------
# SELECCIÓN DEL MÉTODO
# --------------------------------------------------

st.markdown(
    """
    <div style="
        background-color: #f8e1e1;
        border-left: 5px solid #d98b8b;
        border-radius: 10px;
        padding: 12px 18px;
        margin-bottom: 12px;
        color: #854747;
        font-weight: 700;
    ">
        PASO 1 · ELIGE CÓMO BUSCAR
    </div>
    """,
    unsafe_allow_html=True,
)

recommendation_type = st.radio(
    "Método de recomendación",
    options=[
        "Por libro",
        "Por etiquetas",
        "Combinada",
    ],
    horizontal=True,
    label_visibility="collapsed",
)

# Detectar cambios en el método de recomendación.
previous_type = st.session_state.get(
    "previous_recommendation_type"
)

if previous_type != recommendation_type:
    st.session_state.pop("recommendations", None)
    st.session_state["previous_recommendation_type"] = (
        recommendation_type
    )

method_descriptions = {
    "Por libro": {
        "icon": "📖",
        "color": "#e8f0fa",
        "border": "#9bb9dc",
        "title": "Encuentra libros similares",
        "description": (
            "Selecciona un libro que te haya gustado y "
            "el recomendador buscará otras lecturas con "
            "características y contenido similares."
        ),
    },
    "Por etiquetas": {
        "icon": "🏷️",
        "color": "#eaf3e9",
        "border": "#a7c8a2",
        "title": "Explora por tus intereses",
        "description": (
            "Selecciona una o varias etiquetas, como "
            "fantasy, romance o mystery, y descubre "
            "libros relacionados con esos intereses."
        ),
    },
    "Combinada": {
        "icon": "✨",
        "color": "#f4eafa",
        "border": "#c5a5d8",
        "title": "Combina libro y etiquetas",
        "description": (
            "Elige un libro y añade etiquetas para obtener "
            "recomendaciones que tengan en cuenta tanto "
            "tu lectura de referencia como tus intereses."
        ),
    },
}

method = method_descriptions[recommendation_type]

st.markdown(
    f"""
    <div style="
        background-color: {method['color']};
        border-left: 5px solid {method['border']};
        border-radius: 12px;
        padding: 18px 22px;
        margin: 12px 0 22px 0;
    ">
        <div style="
            color: #493b32;
            font-size: 1.15rem;
            font-weight: 700;
            margin-bottom: 6px;
        ">
            {method['icon']} {method['title']}
        </div>
        <div style="color: #62564d; line-height: 1.5;">
            {method['description']}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# CONFIGURACIÓN DE LA BÚSQUEDA
# --------------------------------------------------

st.markdown(
    """
    <div style="
        background-color: #f8e1e1;
        border-left: 5px solid #d98b8b;
        border-radius: 10px;
        padding: 12px 18px;
        margin-bottom: 12px;
        color: #854747;
        font-weight: 700;
    ">
        PASO 2 · PERSONALIZA TU BÚSQUEDA
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):

    selected_book = None
    selected_tags = []

    if recommendation_type in ["Por libro", "Combinada"]:

        book_options = {
            f"{book['title']} (ID: {book['book_id']})": book["book_id"]
            for book in books
        }

        selected_book_label = st.selectbox(
            "📚 Selecciona un libro",
            options=list(book_options.keys()),
        )

        selected_book = book_options[selected_book_label]

    if recommendation_type in ["Por etiquetas", "Combinada"]:

        selected_tags = st.multiselect(
            "🏷️ Selecciona una o varias etiquetas",
            options=available_tags,
            placeholder="Busca y selecciona etiquetas...",
        )

    n_recommendations = st.slider(
        "Número de recomendaciones",
        min_value=1,
        max_value=20,
        value=5,
    )

    st.caption(
        "Puedes elegir entre 1 y 20 recomendaciones."
    )


# Espacio reservado para los resultados.
# Permite limpiarlos antes de comenzar una nueva búsqueda.
button_area = st.container()
results_area = st.empty()


# --------------------------------------------------
# EJECUTAR RECOMENDACIÓN
# --------------------------------------------------

with button_area:
    search_clicked = st.button(
        "🔍 Buscar recomendaciones",
        type="primary",
        use_container_width=True,
    )

if search_clicked:

    # Eliminar los resultados anteriores.
    st.session_state.pop("recommendations", None)
    results_area.empty()

    logger.info(
        "Nueva búsqueda de recomendaciones: método=%s, cantidad=%s",
        recommendation_type,
        n_recommendations,
    )

    if recommendation_type in ["Por etiquetas", "Combinada"] and not selected_tags:
        logger.warning(
            "Búsqueda cancelada: no se han seleccionado etiquetas"
        )
        st.warning("Selecciona al menos una etiqueta.")
        st.stop()

    try:

        if recommendation_type == "Por libro":
            endpoint = "book"
            payload = {
                "book_id": selected_book,
                "n_recommendations": n_recommendations,
            }

        elif recommendation_type == "Por etiquetas":
            endpoint = "tags"
            payload = {
                "tags": selected_tags,
                "n_recommendations": n_recommendations,
            }

        else:
            endpoint = "combined"
            payload = {
                "book_id": selected_book,
                "tags": selected_tags,
                "n_recommendations": n_recommendations,
            }

        with st.spinner(
            "📚 Buscando libros para ti... Estamos preparando tus recomendaciones."
        ):
            recommendations = get_recommendations(endpoint, payload)

        st.session_state["recommendations"] = recommendations

    except requests.HTTPError as error:
        logger.error(
            "Error HTTP al obtener recomendaciones: status=%s, respuesta=%s",
            error.response.status_code,
            error.response.text,
        )
        st.error(
            f"Error al obtener recomendaciones: {error.response.text}"
        )

    except requests.RequestException as error:
        logger.exception("Error de conexión al solicitar recomendaciones")

        st.error(f"Error de conexión con la API: {error}")


# --------------------------------------------------
# MOSTRAR RESULTADOS
# --------------------------------------------------

if "recommendations" in st.session_state:

    recommendations = st.session_state["recommendations"]

    with results_area.container():

        st.divider()

        st.markdown(
            '<p class="section-label">TUS RESULTADOS</p>',
            unsafe_allow_html=True,
        )

        st.subheader("📖 Libros recomendados")

        st.caption(
            f"Hemos encontrado {len(recommendations)} "
            "libros que podrían interesarte."
        )

        if not recommendations:
            st.info("No se han encontrado recomendaciones.")

        for index, book in enumerate(recommendations):

            color_number = (index % 4) + 1

            with st.container(
                border=True,
                key=f"book_card_color_{color_number}_item_{index}",
            ):

                col1, col2 = st.columns([1, 4])

                with col1:

                    if book.get("image_url"):
                        st.image(book["image_url"], width=130)
                    
                with col2:

                    st.markdown(f"### {book['title']}")

                    st.write(
                        f"**Autor:** {book.get('authors') or 'Desconocido'}"
                    )

                    year = book.get("original_publication_year")
                    st.write(
                        f"**Año:** {year if year else 'Desconocido'}"
                    )

                    rating = book.get("average_rating")
                    if rating is not None:
                        st.write(f"**Valoración:** ⭐ {rating}")

                    st.write(
                        f"**Similitud:** {book['similarity']:.2%}"
                    )

                    tags = book.get("tags", [])
                    if tags:
                        st.write(
                            "**Etiquetas:** " + ", ".join(tags)
                        )
