# Carpeta de apoyo / Scripts de comprobación manual

Esta carpeta contiene scripts auxiliares utilizados durante el desarrollo para comprobar el funcionamiento de distintos módulos del proyecto.

Estos scripts permiten realizar comprobaciones manuales y no sustituyen a los tests automatizados de la carpeta `tests/`.

## `check_loader.py`
Comprueba que los archivos CSV originales se cargan correctamente mediante la función `load_data()` del módulo `book_recommender.loader`.

Requiere disponer de los archivos originales en `data/raw/`.

## `check_recommender.py`
Permite comprobar los tres modos de recomendación utilizando un modelo ya entrenado.

Antes de ejecutarlo, es necesario generar un modelo mediante el pipeline. Por ejemplo:

`python -m book_recommender.cli --model-output artifacts/book_recommender_tags_test.joblib`

La ruta del modelo debe coincidir con la indicada en la variable `model_path` del script.

## `inspect_tags.py`
Permite inspeccionar las etiquetas del dataset y analizar su clasificación temática.

El archivo `inspect_tags.py` se ha usado para ver que tags son los mas usados y las categorias mas frecuentes presentes en `tags.csv` teniendo en cuenta a que libro/s pertenece definido en `book_tags.csv`.

Se ha utilizado durante el desarrollo para revisar y ajustar las constantes del módulo `book_recommender/tag_filter.py`:
- THEMATIC_TAGS
- NON_THEMATIC_PATTERNS
- TAG_ALIASES

El script genera un informe CSV en: `data/processed/tag_report.csv`

Cada vez que se ejecuta se sobreescribe el archivo.

## `leer_ratings_csv.py`

Permite inspeccionar y analizar el archivo `ratings.csv` del dataset Goodbooks-10k mediante Pandas.

El script realiza las siguientes comprobaciones:
- Consulta las dimensiones del dataset, sus columnas y las primeras filas
- Muestra los tipos de datos de cada columna.
- Analiza el número de valoraciones realizadas por usuario mediante estadísticas descriptivas.
- Cuenta cuántos usuarios han realizado al menos 10 y 20 valoraciones.
- Comprueba la correspondencia entre los identificadores de libros presentes en `ratings.csv` y los del catálogo `books_master.csv`.
- Analiza la distribución de las valoraciones (de 1 a 5), tanto en frecuencias absolutas como en porcentajes.

Requiere disponer de los siguientes archivos:
- `data/raw/ratings.csv`
- `data/processed/books_master.csv`

Durante el desarrollo, este script permitió comprobar que:
- El archivo contiene 5.976.479 valoraciones.
- Participan 53.424 usuarios.
- Los 10.000 libros valorados están presentes en el catálogo.
- No existen identificadores de libros en `ratings.csv` ausentes del catálogo.

Es un script de análisis exploratorio utilizado para conocer y validar los datos de valoraciones, que también sirven como referencia para la evaluación offline del recomendador.

## `smoke_test.sh`
Este script se usa para comprobar que que la API desplegada en Render funciona correctamente. Para ello comprobamos los seis npoints de la aplicacion.
- GET /health: verifica que la API está activa y responde.
- GET /books: comprueba el acceso al catálogo de libros.
- GET /tags: comprueba el acceso a las etiquetas temáticas.
- POST /recommend/book: comprueba las recomendaciones a partir de un libro.
- POST /recommend/tags: comprueba las recomendaciones a partir de etiquetas.
- POST /recommend/combined: comprueba las recomendaciones combinando un libro y etiquetas.

Si alguna petición falla o no se reciben recomendaciones, el script informa del error.

## Ejecución de los scripts

Desde el directorio `proyecto_iii` ejecutar:

* `python -m scripts_pruebas.check_loader`
* `python -m scripts_pruebas.check_recommender`
* `python -m scripts_pruebas.inspect_tags`
* `python -m scripts_pruebas.leer_ratings_csv`
* `./scripts_pruebas/smoke_test.sh`

El último script realiza las comprobaciones sobre la API desplegada en Render.
