
"""
Esquemas de validación para las peticiones y respuestas de la API

Pydantic comprueba que los datos recibidos y enviados
tengan el formato y los valores esperados
"""

from pydantic import BaseModel, Field, field_validator


def clean_tags(tags: list[str]) -> list[str]:
    """Elimina espacios y comprueba que ninguna etiqueta esté vacía"""
    cleaned_tags = [tag.strip() for tag in tags]

    if any(not tag for tag in cleaned_tags):
        raise ValueError("Las etiquetas no pueden estar vacías")

    return cleaned_tags


class TagsRequest(BaseModel):
    """Petición basada únicamente en etiquetas"""

    tags: list[str] = Field(min_length=1)
    n_recommendations: int = Field(default=5, ge=1, le=20)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, tags: list[str]) -> list[str]:
        return clean_tags(tags)


class BookRequest(BaseModel):
    """Petición basada en un libro"""

    # La aplicacion recibe un identificador 
    # y sera streamlit quien traduzca el nombre
    # del libro en un id de nuestros datos
    # En esta version solo se permite la entrada de 
    # un solo libro. Seria cambiar esta linea para permitir 
    # varios libros
    book_id: int = Field(gt=0)
    n_recommendations: int = Field(default=5, ge=1, le=20)


class CombinedRequest(BaseModel):
    """Petición basada en un libro y una o varias etiquetas"""

    book_id: int = Field(gt=0)
    tags: list[str] = Field(min_length=1)
    n_recommendations: int = Field(default=5, ge=1, le=20)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, tags: list[str]) -> list[str]:
        return clean_tags(tags)


class BookOption(BaseModel):
    """Información mínima de un libro para el selector"""

    book_id: int
    title: str


class BooksResponse(BaseModel):
    """Respuesta con el catálogo de libros"""

    total: int
    books: list[BookOption]


class BookRecommendation(BaseModel):
    """Información de un libro recomendado"""

    book_id: int
    title: str
    authors: str | None = None
    original_publication_year: int | None = None
    average_rating: float | None = None
    image_url: str | None = None
    similarity: float = Field(ge=0, le=1)
    tags: list[str] = Field(default_factory=list)