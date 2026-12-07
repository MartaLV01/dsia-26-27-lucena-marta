

#!/usr/bin/env bash

# Comprueba que la API del Book Recommender funciona correctamente.

set -e

API_URL="${API_URL:-https://book-recommender-api-cemb.onrender.com}"
API_URL="${API_URL%/}"

echo "Comprobando API: $API_URL"

# Comprueba que un endpoint responde correctamente.
check_endpoint() {
    local endpoint="$1"

    echo "Comprobando $endpoint..."

    curl --fail --silent --show-error \
        --max-time 120 \
        "$API_URL$endpoint" > /dev/null

    echo "OK: $endpoint"
}

# Comprueba que un endpoint de recomendaciones devuelve resultados.
check_recommendation() {
    local endpoint="$1"
    local data="$2"

    echo "Comprobando $endpoint..."

    response=$(curl --fail --silent --show-error \
        --max-time 120 \
        -X POST \
        -H "Content-Type: application/json" \
        -d "$data" \
        "$API_URL$endpoint")

    if [ "$response" = "[]" ] || [ -z "$response" ]; then
        echo "ERROR: No se han recibido recomendaciones"
        exit 1
    fi

    echo "OK: $endpoint"
}

# Comprobaciones generales.
check_endpoint "/health"
check_endpoint "/books"
check_endpoint "/tags"

# Comprobaciones de los tres modos de recomendación.
check_recommendation "/recommend/book" \
    '{"book_id": 1, "n_recommendations": 5}'

check_recommendation "/recommend/tags" \
    '{"tags": ["dark-romance"], "n_recommendations": 5}'

check_recommendation "/recommend/combined" \
    '{"book_id": 1, "tags": ["dark-romance"], "n_recommendations": 5}'

echo ""
echo "Todas las comprobaciones han terminado correctamente."
