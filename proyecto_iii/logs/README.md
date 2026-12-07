# Logs

Esta carpeta almacena los registros de ejecución del pipeline.

Los logs permiten consultar:

- Las etapas ejecutadas.
- El estado de cada operación.
- Los errores y advertencias detectados.
- El tiempo de ejecución y otra información de diagnóstico.

Los archivos se generan automáticamente durante la ejecución de los distintos componentes del proyecto (pipeline, API y frontend) y se organizan por fecha.

Los archivos incluidos en el repositorio corresponden a ejecuciones anteriores y se conservan como ejemplos de registro. No necesariamente reflejan el estado más reciente del proyecto.

La configuración del sistema de logging se encuentra en `book_recommender/logging_config.py`.

No se deben incluir credenciales, tokens ni información sensible en los registros. Antes de compartirlos, se deben revisar para evitar publicar rutas locales u otros datos del entorno de desarrollo.