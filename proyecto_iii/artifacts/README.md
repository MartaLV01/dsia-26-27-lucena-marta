# Modelos entrenados

Esta carpeta almacena los modelos de recomendación entrenados y serializados durante la ejecución del pipeline.

El modelo se guarda en formato `.joblib` para permitir su posterior carga y utilización sin necesidad de volver a entrenarlo.

El artefacto generado es:
- `book_recommender.joblib`: modelo de recomendación basado en TF-IDF y NearestNeighbors, entrenado utilizando las etiquetas temáticas de los libros.

## Generación del modelo

Desde el directorio `proyecto_iii/`, ejecutar:

```bash
python -m book_recommender.cli \
    --data-dir data/raw \
    --output data/processed/books_master.csv \
    --model-output artifacts/book_recommender.joblib
```

El pipeline realiza las fases de carga, validación y preparación de los datos, entrena el recomendador y guarda el modelo en esta carpeta.

## Consideraciones
- Es necesario disponer previamente de los archivos originales del dataset en `data/raw/`.
- El modelo puede generarse nuevamente ejecutando el pipeline.
- La API utiliza el modelo serializado para generar recomendaciones sin necesidad de volver a entrenarlo en cada ejecución.