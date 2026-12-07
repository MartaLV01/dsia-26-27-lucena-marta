# Frontend - Book Recommender

Esta carpeta contiene la interfaz de usuario del sistema de recomendación de libros.

El frontend está desarrollado con **Streamlit** y permite utilizar el recomendador de forma interactiva, sin necesidad de realizar directamente solicitudes a la API.

## Funcionalidades

La aplicación permite:

- Consultar el catálogo de libros disponible.
- Consultar las etiquetas temáticas utilizadas por el recomendador.
- Obtener recomendaciones a partir de un libro seleccionado.
- Obtener recomendaciones a partir de una o varias etiquetas temáticas.
- Obtener recomendaciones combinando un libro y etiquetas.
- Consultar la información de los libros recomendados y sus puntuaciones de similitud.

## Ejecución local

Para ejecutar el frontend, es necesario que la API esté previamente en funcionamiento.

Desde el directorio `proyecto_iii/`, con el entorno virtual activado y las dependencias instaladas, ejecutar:

```bash
python -m streamlit run frontend/app.py
```

Por defecto, la aplicación estará disponible en: http://localhost:8501

## Conexión con la API

El frontend se comunica con la API mediante solicitudes HTTP. Para ello, utiliza el módulo `api_client.py`, que centraliza las operaciones de consulta del catálogo, obtención de etiquetas y generación de recomendaciones.

La dirección de la API se configura mediante la variable de entorno `API_URL`.

En local, si la API se ejecuta en el puerto predeterminado, se utiliza:

```bash
API_URL=http://127.0.0.1:8000
```

En el despliegue de producción, esta variable apunta a la URL pública de la API.

Si no se define la variable de entorno, la aplicación utiliza por defecto `http://127.0.0.1:8000`.

Para más información sobre el sistema de recomendación, consultar el [README principal](../README.md).

## Despliegue

La aplicación frontend está desplegada en **Render** como un servicio web independiente.

- **URL pública:** https://book-recommender-frontend.onrender.com

Durante el despliegue se configura la variable de entorno `API_URL` con la dirección pública de la API: https://book-recommender-api-cemb.onrender.com

De esta forma, el frontend puede comunicarse con la API desplegada y ofrecer las funcionalidades del recomendador.