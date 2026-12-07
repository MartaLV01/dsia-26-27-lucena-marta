"""
Aplicación principal de la API de recomendaciones.
"""
import logging
import time
import uuid
import pandas as pd

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from starlette.exceptions import HTTPException as StarletteHTTPException

# 404 cuando no encontramos el libro o la etiqueta
# 422 cuando los datos incumplen las restricciones del esquema, como un book_id negativo

from book_recommender.logging_config import setup_logging
from book_recommender.model_training import load_model

from api.schemas import (
    BooksResponse,
    TagsRequest,
    BookRequest,
    CombinedRequest,
    BookRecommendation,
)

# Configuración del logging de la API
setup_logging(name="api")

logger = logging.getLogger(__name__)


# Modelo disponible para los endpoints.
#model = None


#asynccontextmanager es una herramienta de Python que nos permite definir una operación que tiene:
#1. Una fase de inicio
#2. Una fase durante la cual la aplicación está funcionando
#3. Una fase de cierre
#En nuestro caso:
#- Inicio: cargar el modelo
#- Funcionamiento: atender las peticiones
#- Cierre: liberar la referencia al modelo


# FastAPI dispone de un mecanismo llamado lifespan precisamente 
# para gestionar recursos que necesitamos durante toda la vida del servidor
# Es decri, controla su ciclo de vida
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Carga el modelo al iniciar la API.
    Gestiona el inicio y cierre de la app
    """

    logger.info("Iniciando Book Recommender API")

    #global model 
    # mantiene el recomendador disponible para todos los endpoints
    # mejor usar app.state.model que una variable global
    # ya que asi podemos acceder a el desde el estado de la app
    # con una variable global no s epueden tener varias instancias de FastAPI
    # si usamos la de app.state se podria escalar y tener varias instancias cada
    # una de ellas tendria un modelo independiente
    # con global todas tendrian el mismo modelo

    try:
        # Inicio: cargamos el modelo una sola vez
        app.state.model = load_model() # carga el modelo completo

        logger.info(
            "Modelo cargado correctamente: %s libros",
            len(app.state.model.books_),
        )
    except Exception:
        logger.exception("Error al cargar el modelo")
        raise

    yield
    # yield separa el antes y el despues de la aplicacion
    # Es decir lo que esta antes de yield se ejecuta primero al iniciar la app
    # lo que esta despues se ejecuta al cerrar la app
    # Con @asynccontextmanager se le indica a Python que esta función asíncrona 
    # debe comportarse como un gestor de contexto, 
    # utilizando yield para separar la fase de inicio de la de cierre.

    # Cierre: liberamos la referencia al modelo
    app.state.model = None
    logger.info("Book Recommender API detenida")

# crea la aplicación y configura su documentación.
app = FastAPI(
    title="Book Recommender API",
    description="API para recomendar libros mediante TF-IDF y similitud coseno",
    version="1.0.0",
    lifespan=lifespan,
)


# SEGUIMIENTO DE PETICIONES (REQUEST ID)
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """
    Asigna un identificador único a cada petición
    Registra el endpoint, el resultado y el tiempo de respuesta
    """

    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    start_time = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id

        return response
    
    finally:
        latency_ms = (time.perf_counter() - start_time) * 1000

        logger.info(
            "Petición completada | request_id=%s | method=%s | "
            "path=%s | status=%s | latency_ms=%.2f | model=TF-IDF+NearestNeighbors",
            request_id,
            request.method,
            request.url.path,
            status_code,
            latency_ms,
        )

        #return response

# Manejadores globales de errores
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
):
    """Registra los errores HTTP asociados a su request_id."""

    request_id = request.state.request_id

    if exc.status_code >= 500:
        logger.error(
            "Error HTTP | request_id=%s | status=%s | %s %s | %s",
            request_id,
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )
    else:
        logger.warning(
            "Error HTTP | request_id=%s | status=%s | %s %s | %s",
            request_id,
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "request_id": request_id,
        },
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    """Registra los errores de validación asociados a su request_id"""

    request_id = request.state.request_id

    errors = [
        {
            "location": error["loc"],
            "type": error["type"],
            "message": error["msg"],
        }
        for error in exc.errors()
    ]

    logger.warning(
        "Error de validación | request_id=%s | %s %s | Errores: %s",
        request_id,
        request.method,
        request.url.path,
        errors,
    )

    return JSONResponse(
        status_code=422,
        content={
            "detail": jsonable_encoder(exc.errors()),
            "request_id": request_id,
        },
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
):
    """Registra los errores internos asociados a su request_id"""

    request_id = request.state.request_id

    logger.exception(
        "Error interno inesperado | request_id=%s | %s %s",
        request_id,
        request.method,
        request.url.path,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "request_id": request_id,
        },
        headers={"X-Request-ID": request_id},
    )


def format_recommendations(recommendations: pd.DataFrame) -> list[dict]:
    """Convierte las recomendaciones al formato de respuesta de la API."""

    # el recomendador devuelve un DF de pandas por ello lo pasamos
    # a diccionario para que se pueda traducir a JSON
    records = recommendations.to_dict(orient="records")

    tag_columns = ["tag_1", "tag_2", "tag_3", "tag_4", "tag_5"]

    # recorro las tags de cada libro recomendado y las paso 
    # a una sola lista
    for book in records:
        book["tags"] = [
            str(book[column])
            for column in tag_columns
            if pd.notna(book.get(column))
            and str(book[column]).strip()
        ]

        # Eliminamos las columnas originales
        for column in tag_columns:
            book.pop(column, None)

        book.pop("content", None)

    return records


# informa de que nuestra API está funcionando.
@app.get("/")
def home():
    return {
        "message": "Book Recommender API funcionando correctamente",
        "status": "ok",
    }

# está destinado a comprobar el estado operativo del servicio
@app.get("/health")
def health():
    model = app.state.model

    return {
        "status": "ok" if model is not None else "unavailable",
        "model_loaded": model is not None,
    }

@app.get("/books", response_model=BooksResponse)
def get_books():
    """Devuelve los identificadores y títulos de todos los libros"""

    model = app.state.model

    books = (
        model.books_[["book_id", "title"]] # accede al cataogo completo
        .sort_values("title") # se ordenan en orden alfabetico para facilitar su busqueda
    )

    return {
        "total": len(books),
        "books": [
            {
                "book_id": int(row.book_id),
                "title": str(row.title),
            }
            for row in books.itertuples(index=False)
        ],
    }


@app.get("/tags")
def get_tags():
    """Devuelve todas las etiquetas disponibles en el catálogo."""

    model = app.state.model

    tag_columns = ["tag_1", "tag_2", "tag_3", "tag_4", "tag_5"]

    available_tags = sorted({
        str(tag).strip().lower()
        for column in tag_columns
        for tag in model.books_[column].dropna().unique()
        if str(tag).strip()
    })

    return {
        "total": len(available_tags),
        "tags": available_tags,
    }


# definicion npoint
# Las recomendaciones (response_model) deben cumplir el esquema de BookRecommendation
@app.post("/recommend/tags", response_model=list[BookRecommendation])
def recommend_by_tags(request: TagsRequest, http_request: Request):
    # la entrada tambien se valida (TagsRequest)
    """Genera recomendaciones a partir de una o varias etiquetas"""

    # accedemos al modelo cargado al iniciar la API
    model = app.state.model 
    request_id = http_request.state.request_id

    logger.info(
        "Solicitud de recomendaciones por etiquetas | request_id=%s | tags=%s",
        request_id,
        request.tags,
    )

    # Comprobamos que todas las etiquetas existen en el vocabulario
    # model.vectorizer_.vocabulary_ --> cuyas claves son las 
    # etiquetas conocidas por el modelo
    # devuelve true si existe y false si no
    #unknown_tags = [
    #    tag for tag in request.tags
    #    if tag not in model.vectorizer.vocabulary_
    #]
    tag_columns = ["tag_1", "tag_2", "tag_3", "tag_4", "tag_5"]

    available_tags = {
        str(tag).lower()
        for column in tag_columns
        for tag in model.books_[column].dropna().unique()
    }

    unknown_tags = [
        tag for tag in request.tags
        if tag.lower() not in available_tags
    ]

    if unknown_tags:
        logger.warning(
            "Etiquetas no encontradas | request_id=%s | tags=%s",
            request_id,
            unknown_tags,
        )
        raise HTTPException(
            status_code=404,
            detail=f"No se encuentran estas etiquetas: {unknown_tags}",
        )

    # hacemos la recomendacion
    recommendations = model.recommend(
        tags=request.tags,
        n_recommendations=request.n_recommendations,
    )

    #return format_recommendations(recommendations)
    result = format_recommendations(recommendations)

    logger.info(
        "Recomendaciones por etiquetas generadas correctamente | request_id=%s | resultados=%s",
        request_id,
        len(result),
    )

    return result

# definicion npoint
# Las recomendaciones (response_model) deben cumplir el esquema de BookRecommendation
@app.post("/recommend/book", response_model=list[BookRecommendation])
def recommend_by_book(request: BookRequest, http_request: Request):
    # la entrada tambien se valida (BookRequest)
    """Genera recomendaciones a partir de un libro"""

    # accedemos al modelo cargado al iniciar la API
    model = app.state.model 

    request_id = http_request.state.request_id

    logger.info(
        "Solicitud de recomendaciones por libro | request_id=%s | book_id=%s",
        request_id,
        request.book_id,
    )

    # Comprobamos que el libro existe en el catálogo
    if request.book_id not in model.books_["book_id"].values:
        logger.warning(
            "Libro no encontrado | request_id=%s | book_id=%s",
            request_id,
            request.book_id,
        )
        raise HTTPException(
            status_code=404, # el recurso que se está buscando no existe
            detail=f"No existe ningún libro con el identificador {request.book_id}",
        )

    # hacemos la recomendacion
    recommendations = model.recommend(
        book_ids = [request.book_id], 
        # usamos un array porque aunque solo hay un libro de entrada
        # en el recomendador se admiten varios y esta como una lista
        n_recommendations=request.n_recommendations,
    )

    #return format_recommendations(recommendations)
    result = format_recommendations(recommendations)

    logger.info(
        "Recomendaciones por libro generadas correctamente | request_id=%s | resultados=%s",
        request_id,
        len(result),
    )

    return result

# definicion npoint
# Las recomendaciones (response_model) deben cumplir el esquema de BookRecommendation
@app.post("/recommend/combined", response_model=list[BookRecommendation])
def recommend_combined(request: CombinedRequest, http_request: Request):
    # la entrada tambien se valida (CombinedRequest)
    """Genera recomendaciones a partir de un libro y varias etiquetas."""

    model = app.state.model

    request_id = http_request.state.request_id

    logger.info(
        "Solicitud de recomendaciones combinadas | request_id=%s | book_id=%s | tags=%s",
        request_id,
        request.book_id,
        request.tags,
    )

    # Comprobamos que el libro existe en el catálogo
    if request.book_id not in model.books_["book_id"].values:
        logger.warning(
            "Libro no encontrado | request_id=%s | book_id=%s",
            request_id,
            request.book_id,
        )
        raise HTTPException(
            status_code=404, # el recurso que se está buscando no existe
            detail=f"No existe ningún libro con el identificador {request.book_id}",
        )

    # Comprobamos que todas las etiquetas existen en el vocabulario
    # model.vectorizer_.vocabulary_ --> cuyas claves son las 
    # etiquetas conocidas por el modelo
    # devuelve true si existe y false si no
    #unknown_tags = [
    #    tag for tag in request.tags
    #    if tag not in model.vectorizer.vocabulary_
    #]
    tag_columns = ["tag_1", "tag_2", "tag_3", "tag_4", "tag_5"]

    available_tags = {
        str(tag).lower()
        for column in tag_columns
        for tag in model.books_[column].dropna().unique()
    }

    unknown_tags = [
        tag for tag in request.tags
        if tag.lower() not in available_tags
    ]

    if unknown_tags:
        logger.warning(
            "Etiquetas no encontradas | request_id=%s | tags=%s",
            request_id,
            unknown_tags,
        )
        raise HTTPException(
            status_code=404,
            detail=f"No se encuentran estas etiquetas: {unknown_tags}",
        )

    recommendations = model.recommend(
        book_ids=[request.book_id],
        tags=request.tags,
        n_recommendations=request.n_recommendations,
    )

    #return format_recommendations(recommendations)
    result = format_recommendations(recommendations)

    logger.info(
        "Recomendaciones combinadas generadas correctamente | request_id=%s | resultados=%s",
        request_id,
        len(result),
    )

    return result