# Proyecto III - Book Recommender

## Descripción
Este proyecto desarrolla un sistema de recomendación de libros basado en contenido.

El objetivo es recomendar libros similares a otros libros o a unas preferencias temáticas determinadas, utilizando las etiquetas asociadas a cada libro.

Para ello se utiliza el dataset público Goodbooks-10k, creado por Zygmunt Zając.

- **Fuente**: https://github.com/zygmuntz/goodbooks-10k
- **Licencia indicada por la fuente**: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)
- **Fecha de descarga**: 13/10/26.
- **Ubicación de los archivos originales**: `data/raw`
- **Muestra incluida en el repositorio**: en el repositorio no se ha subido ninguna muestra. Para obtener instrucciones sobre su descarga, consultar `data/raw/README.md`

Para información más detallada ir a los README.md de las carpetas.

El sistema procesa los datos originales, valida su contenido, prepara un conjunto de datos maestro (`books_master.csv`) y construye un modelo (`book_recommender.joblib`) de recomendación utilizando exclusivamente las etiquetas temáticas de los libros.

El modelo utiliza TF-IDF para representar las etiquetas como vectores numéricos y NearestNeighbors con similitud coseno para encontrar libros similares.

El proyecto incluye un pipeline reproducible, una interfaz de línea de comandos (CLI), persistencia del modelo mediante Joblib, evaluación de recomendaciones y tests automatizados.

### Funcionamiento del sistema

El pipeline se organiza en las siguientes fases:

1. **Carga de datos**: lectura de los cinco archivos CSV originales.
2. **Validación**: comprobación de los datos y aplicación de reglas de negocio. Se identifican los registros válidos e inválidos.
3. **Preparación**: limpieza y transformación de los datos, clasificación de etiquetas y construcción del conjunto de datos maestro.
4. **Extracción de características**: selección de las cinco etiquetas temáticas principales de cada libro.
5. **Entrenamiento**: construcción de la representación TF-IDF y entrenamiento del modelo NearestNeighbors.
6. **Persistencia**: almacenamiento del modelo entrenado en formato .joblib.
7. **Evaluación**: generación de consultas de prueba y cálculo de métricas para analizar el comportamiento del recomendador.

### Reglas de validación

Durante la validación de los datos se comprueba, entre otros aspectos, que:
- Los identificadores y books_count sean enteros positivos.
- average_rating esté entre 0 y 5, ambos incluidos.
- ratings_count sea un entero no negativo.
- authors y title no sean nulos ni estén vacíos.
- Estén presentes todas las columnas obligatorias.
- El campo isbn puede ser nulo.
- No hay duplicados.

También se realizan comprobaciones adicionales de integridad y consistencia entre los distintos conjuntos de datos.

### Sistema de recomendación
El recomendador utiliza un enfoque basado en contenido.

Las características empleadas para representar cada libro son sus cinco etiquetas temáticas principales (tag_1 a tag_5).

No se utilizan las valoraciones de los usuarios para entrenar el recomendador ni para calcular las recomendaciones.

#### Representación de los libros

Las etiquetas temáticas se transforman mediante TF-IDF (Term Frequency-Inverse Document Frequency), obteniendo una representación numérica de cada libro.

#### Búsqueda de libros similares

Se utiliza NearestNeighbors de scikit-learn con distancia coseno para localizar los libros más similares a una consulta.

#### Modos de recomendación

El sistema permite realizar tres tipos de consultas:
- **Por libro**: utiliza un identificador de los libros como referencia.
- **Por etiquetas**: utiliza etiquetas temáticas proporcionadas como consulta.
- **Combinada**: combina el identificador del libro con etiquetas temáticas.

El sistema permite seleccionar el número de recomendaciones, entre 1 y 20

### Métricas
El proyecto calcula métricas descriptivas sobre el catálogo y métricas de diagnóstico sobre el recomendador.

Las métricas descriptivas tienen una finalidad descriptiva y no intervienen en el entrenamiento del modelo ni en la generación de recomendaciones.

1. Sobre los libros válidos se calculan:
    - Número total de libros válidos.
    - Valoración media.
    - Libro con mayor número de valoraciones.

2. Sobre el modelo creado:
    
    Se distinguen dos tipos de evaluación:
    - **Evaluación general**

        Se generan consultas reproducibles para las tres modalidades del recomendador:
        - Por libro
        - Por etiquetas
        - Combinada
        
        Para cada modalidad se calculan:
        - Similitud media: analiza la similitud entre las consultas y los libros recomendados
        - Diversidad intra-lista: analiza la variedad de libros dentro de cada lista de recomendaciones
        - Cobertura del catálogo: mide la proporción de libros distintos del catálogo que aparece en el conjunto de recomendaciones evaluado
        
        También se registran las consultas realizadas correctamente, las fallidas y los errores producidos

    - **Evaluación offline**
    
        Esta evaluación se realiza únicamente cuando se proporciona el conjunto de valoraciones de los usuarios (ratings)
        
        Se generan consultas utilizando las valoraciones de los usuarios como referencia de relevancia. Se consideran relevantes los libros que cada usuario ha valorado positivamente, con una puntuación igual o superior a 4
        
        Se evalúan las tres modalidades de recomendación mediante la métrica HitRate@k, que comprueba si aparece al menos un libro relevante entre los primeros k resultados recomendados
        
        Para cada consulta, la métrica devuelve:
        - 1 si aparece al menos un libro relevante entre las primeras k recomendaciones
        - 0 si no aparece ninguno

        El resultado final es la media de los aciertos obtenidos en las consultas evaluadas

        Las valoraciones se utilizan exclusivamente para esta evaluación offline. No intervienen en el entrenamiento del modelo ni en la generación de recomendaciones.

**Justificación de las métricas**

El modelo es no supervisado y su objetivo es encontrar libros similares a partir de sus características textuales, no predecir una variable objetivo ni asignar clases conocidas.

Por este motivo las métricas de _R^2_, _MAE_, _RMSE_, _ConfussionMatrix_ o _Recall_ no las puedo usar.

En su lugar, se utilizan métricas de diagnóstico que permiten analizar la similitud de las recomendaciones, la variedad de los resultados y la cobertura del catálogo. También se incorpora HitRate@k para evaluar la relevancia de las recomendaciones utilizando las valoraciones de los usuarios como referencia.

Estas métricas permiten estudiar el comportamiento del sistema, aunque no demuestran por sí solas que las recomendaciones sean relevantes para los usuarios.

**Proceso de evaluación**

La evaluación genera consultas reproducibles para los tres modos de recomendación:
- 20 consultas por identificadores de libros.
- 20 consultas por etiquetas.
- 20 consultas combinadas.

Se utiliza una semilla fija (random_state=42) para facilitar la reproducibilidad.

En total se evalúan 60 consultas, obteniendo hasta cinco recomendaciones por consulta.

La evaluación offline se ejecuta por separado cuando se proporciona el conjunto ratings. Utiliza hasta 100 usuarios en la configuración predeterminada (n_users=100).

Los resultados se almacenan en archivos JSON dentro de `data/processed/`.

**En la última ejecución**

| Tipo de consulta | Similitud media | Diversidad intra-lista | Cobertura |
|---|---:|---:|---:|
| Por libro | 0,9716 | 0,0260 | 1 % |
| Por etiquetas | 0,7331 | 0,1583 | 1 % |
| Combinada | 0,7374 | 0,1322 | 1 % |

Los resultados muestran diferencias interesantes: las consultas por libro obtienen una similitud muy elevada, pero una diversidad menor. Las consultas por etiquetas ofrecen recomendaciones más variadas.

La cobertura del 1 % indica que, en el conjunto de consultas evaluadas, las recomendaciones obtenidas incluyen aproximadamente el 1 % de los libros del catálogo. Este resultado está relacionado con el número limitado de consultas realizadas y con las cinco recomendaciones generadas para cada una de ellas.

## Estructura del proyecto

```text
dsia-26-27-lucena-marta/
├── proyecto_iii/
    ├── book_recommender/
    │   ├── __init__.py
    │   ├── loader.py
    │   ├── validator.py
    │   ├── dataset_builder.py
    │   ├── tag_filter.py
    │   ├── features.py
    │   ├── recommender.py
    │   ├── model_training.py
    │   ├── metrics.py
    │   ├── evaluation.py
    │   ├── pipeline.py
    │   ├── cli.py
    │   ├── logging_config.py
    │   └── models.py
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── artifacts/
    ├── logs/
    ├── scripts_pruebas/
    ├── api/
    ├── frontend/
    ├── tests/
    │   ├── unit/
    │   └── integration/
    ├── pytest.ini
    ├── .python-version
    ├── AI_USAGE.md
    ├── requirements.txt
    └── README.md
├── .gitignore
└── requirements.txt
```

Los directorios `raw/`, `processed/`, `artifacts/` y `logs/` contienen archivos de entrada o resultados generados. Sus respectivos README explican su contenido y utilización.

## Requisitos

- Python 3.12 o 3.13 (3.13 es la versión fijada en .python-version, Python 3.12 es la versión utilizada en el workflow de GitHub Actions)
- Dependencias especificadas en `dsia-26-27-lucena-marta/requirements.txt`
- `proyecto_iii/requirements.txt` dependencias que Render ha usado para desplegar la app

## Instalación

El entorno virtual se encuentra en la raíz del repositorio (`dsia-26-27-lucena-marta`).

Desde Git Bash, situarse en la raíz `dsia-26-27-lucena-marta` y activar el entorno virtual:

```bash
source .venv/Scripts/activate
```

Después, instalar las dependencias de la aplicación:

```bash
python -m pip install -r requirements.txt
```

## Ejecución de la aplicación
Antes de ejecutar el proyecto es necesario disponer de los cinco archivos originales del dataset en `data/raw/`.

Desde la carpeta `proyecto_iii`:

```bash
python -m book_recommender.cli --data-dir data/raw --output data/processed/books_master.csv --model-output artifacts/book_recommender.joblib
```
Los argumentos permiten especificar:
- `--data-dir`: directorio que contiene los CSV originales.
- `--output`: ruta del conjunto de datos maestro generado.
- `--model-output`: ruta donde se guarda el modelo entrenado.
- `--log-level`: nivel de detalle de los registros de ejecución.

Para más información sobre los comandos se puede ejecutar:

```bash
python -m book_recommender.cli --help
```

El pipeline genera también los resultados de evaluación y los logs de ejecución.

## Aplicación en uso local
Para poder correr la aplicación en local (en tu ordenador), desde la carpeta `proyecto_iii` ejecuta los comandos listados a continuación. Es necesario ejecutar cada uno en una terminal distinta.

### Para la API (FastAPI)

```bash
python -m uvicorn api.app:app --reload
```
La API estará disponible en http://127.0.0.1:8000 de manera predeterminada.

También se puede consultar su documentación interactiva en http://127.0.0.1:8000/docs

### Para el frontend (Streamlit)
En una segunda terminal, con la API en funcionamiento:

```bash
python -m streamlit run frontend/app.py
```
Streamlit mostrará la dirección local desde la que se puede acceder a la aplicación

### Usar otro puerto

Siguiendo el ejemplo de `.env.example`, se debe crear la variable de entorno (`API_URL`) en el archivo `.env`, debe coincidir con el puerto elegido para la API.

En caso de la API, es necesario ejecutar:
```bash
python -m uvicorn api.app:app --host 127.0.0.1 --port 8001 --reload
```
Donde `--port` indica el puerto en el que se quiere ejecutar. En este ejemplo el 8001.

A continuacion se ejecuta el frontend de manera normal:
```bash
python -m streamlit run frontend/app.py
```


## Despliegue
La aplicación está desplegada en Render mediante dos servicios independientes:
- Frontend: aplicación desarrollada con Streamlit. 
    https://book-recommender-frontend.onrender.com/
- Backend: API desarrollada con FastAPI. 
    https://book-recommender-api-cemb.onrender.com/

El frontend se comunica con el backend mediante la variable de entorno API_URL, configurada en Render con la dirección pública de la API

### Configuración de despliegue en Render

Ambos servicios utilizan `proyecto_iii/` como directorio raíz y se despliegan en la rama `main`.

**API (FastAPI)**

- Build Command: `pip install -r requirements.txt`
- Start Command: `python -m uvicorn api.app:app --host 0.0.0.0 --port $PORT`
- Health Check Path: `/health`

**Frontend (Streamlit)**

- Build Command: `pip install -r requirements.txt`
- Start Command: `python -m streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT`

El frontend utiliza la variable de entorno `API_URL`, configurada con la URL pública de la API: `https://book-recommender-api-cemb.onrender.com`

Los dos servicios tienen configurado el despliegue automático después de superar las comprobaciones de CI.

### Versión publicada

La versión estable más reciente publicada del proyecto está etiquetada como **v1.0.1**.

- **Versión:** `v1.0.1`
- **Descripción:** Actualización de la primera versión estable del Book Recommender, con mejoras en el registro de peticiones, trazabilidad mediante request_id y gestión de errores
- **Tag en GitHub:** https://github.com/MartaLV01/dsia-26-27-lucena-marta/tags

Para consultar el código correspondiente a esta versión, se puede acceder directamente a la etiqueta `v1.0.1` del repositorio.

### Rollback (recuperación de una versión anterior)

Render permite recuperar un despliegue anterior si una nueva versión introduce errores o provoca que el servicio deje de funcionar correctamente.

Para realizar un rollback:

1. Acceder al servicio correspondiente en el dashboard de Render.
2. Entrar en la sección **Events** o **Deploys** para consultar el historial de despliegues.
3. Localizar el último despliegue que funcionaba correctamente.
4. Seleccionar la opción **Rollback** asociada a ese despliegue.
5. Confirmar la operación y esperar a que Render complete la recuperación.
6. Verificar que el servicio recuperado funciona correctamente:
   - **API:** comprobar el endpoint `/health` y ejecutar `./scripts_pruebas/smoke_test.sh` desde `proyecto_iii/`.
   - **Frontend:** acceder a la URL pública de Streamlit y comprobar que carga y permite realizar recomendaciones.

Si ambos servicios se han visto afectados, realizar las comprobaciones correspondientes en los dos.

En este proyecto, el rollback permitiría recuperar una versión anterior de la API o del frontend sin necesidad de modificar manualmente el código fuente.

**Nota:** El procedimiento de rollback queda documentado como mecanismo de recuperación. No se ha ejecutado una reversión real del servicio durante el desarrollo, ya que el despliegue actual funciona correctamente.

## Tests

Los tests se encuentran en la carpeta `tests/` y están organizados en pruebas unitarias y de integración.

Ejecutarlos desde `proyecto_iii`

Ejecutar todos los tests:

```bash
python -m pytest -q
```

Ejecutar los tests unitarios, excluyendo los de integración:

```bash
python -m pytest -q -m "not integration"
```

Ejecutar solo los tests de integración:

```bash
python -m pytest -q -m "integration"
```

## Cobertura de código

Para ejecutar los tests y medir la cobertura (desde `proyecto_iii`):

```bash
python -m pytest --cov=book_recommender --cov-report=term-missing --cov-fail-under=60
```

El umbral mínimo exigido es del 60 %.

En la última ejecución completa se obtuvieron 164 tests superados y una cobertura del 93.14 %.

## Scripts de comprobación manual

La carpeta `scripts_pruebas/` contiene herramientas auxiliares utilizadas durante el desarrollo para comprobar el funcionamiento de determinados módulos.

Estos scripts no sustituyen a los tests automatizados de `tests/`.

Consultar `scripts_pruebas/README.md` para obtener instrucciones de ejecución.

### Smoke test de la API

El proyecto incluye un script de smoke test en `scripts_pruebas/smoke_test.sh` para comprobar que la API desplegada responde correctamente.

Este script realiza comprobaciones sobre los siguientes endpoints:

- `GET /health`: verifica el estado de la API.
- `GET /books`: comprueba la recuperación del catálogo de libros.
- `GET /tags`: comprueba la recuperación de las etiquetas.
- `POST /recommend/book`: verifica las recomendaciones por libro.
- `POST /recommend/tags`: verifica las recomendaciones por etiquetas.
- `POST /recommend/combined`: verifica las recomendaciones combinadas.

Para ejecutarlo desde la carpeta `proyecto_iii`:

```bash
bash scripts_pruebas/smoke_test.sh
```

Por defecto, utiliza la URL pública de la API desplegada en Render. También permite especificar otra dirección mediante la variable de entorno `API_URL`.

El script comprueba que los endpoints responden correctamente y que las consultas de recomendación devuelven resultados. No sustituye a los tests unitarios ni a los tests de integración.

Se ha ejecutado satisfactoriamente contra la API desplegada en Render, incluyendo después del cambio de la rama de despliegue a `main`.

## Dependencias

Las dependencias del proyecto están documentadas en `requirements.txt`.

Entre las principales bibliotecas utilizadas se encuentran:
- pandas: carga y manipulación de los datos.
- scikit-learn: extracción de características TF-IDF y búsqueda de vecinos.
- joblib: persistencia y carga del modelo.
- pytest: ejecución de pruebas automatizadas.
- pytest-cov: medición de cobertura de código.

## Integración continua (CI)

El proyecto utiliza GitHub Actions para ejecutar automáticamente los tests y comprobar que la cobertura de código sea de al menos el 60 %.

Workflow: https://github.com/MartaLV01/dsia-26-27-lucena-marta/actions

Evidencia de ejecución correcta: https://github.com/MartaLV01/dsia-26-27-lucena-marta/actions/runs/47894167245

El workflow se ejecuta al subir cambios a las ramas main, proyecto1, proyecto2 y proyecto3, así como al abrir un Pull Request.
