# API - Book Recommender

Esta carpeta contiene la implementación de la API REST del sistema de recomendación de libros.

La API está desarrollada con **FastAPI** y permite acceder a las funcionalidades del recomendador mediante solicitudes HTTP. Se encarga de cargar el modelo entrenado y gestionar las peticiones de recomendación realizadas por el frontend.

## Funcionalidades

La API proporciona los siguientes endpoints:

- `GET /`: comprueba que la API está funcionando.
- `GET /health`: comprueba el estado del servicio y si el modelo está cargado.
- `GET /books`: devuelve información del catálogo de libros.
- `GET /tags`: devuelve las etiquetas temáticas disponibles.
- `POST /recommend/book`: genera recomendaciones a partir de un libro.
- `POST /recommend/tags`: genera recomendaciones a partir de etiquetas temáticas.
- `POST /recommend/combined`: genera recomendaciones combinando un libro y etiquetas.

## Ejecución local

Desde el directorio `proyecto_iii/`, con el entorno virtual activado y las dependencias instaladas, ejecutar:

```bash
python -m uvicorn api.app:app --reload
```

Por defecto, la API estará disponible en:

- API: http://127.0.0.1:8000
- Documentación interactiva: http://127.0.0.1:8000/docs
- Comprobación del estado: http://127.0.0.1:8000/health

La documentación interactiva de FastAPI permite consultar los endpoints y probar las solicitudes directamente desde el navegador.

## Modelo de recomendación

La API utiliza el modelo serializado ubicado en `artifacts/book_recommender.joblib`.

El modelo se carga al iniciar el servicio, evitando tener que entrenarlo en cada solicitud.

## Configuración

La API utiliza las rutas y la configuración definidas en el proyecto para localizar el modelo y los datos necesarios.

Para más información sobre el sistema de recomendación, consultar el [README principal](../README.md).

## Despliegue

La API está desplegada en **Render** como un servicio web independiente.

- **URL:** https://book-recommender-api-cemb.onrender.com
- **Documentación interactiva:** https://book-recommender-api-cemb.onrender.com/docs
- **Health check:** https://book-recommender-api-cemb.onrender.com/health

El servicio utiliza el modelo serializado incluido en `artifacts/`.