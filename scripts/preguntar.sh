#!/bin/bash
# ============================================================
# preguntar.sh - Script simplificado para enviar consultas al sistema
# Uso: ./scripts/preguntar.sh "Tu pregunta aquí"
# ============================================================

# Verificar que se pasó una pregunta
if [ -z "$1" ]; then
    echo "============================================================"
    echo "  CONSULTA RÁPIDA - CENTRO HORIZONTE"
    echo "============================================================"
    echo ""
    echo "Uso: ./scripts/preguntar.sh \"Tu pregunta aquí\""
    echo ""
    echo "Ejemplos:"
    echo "  ./scripts/preguntar.sh \"¿Requisitos de Programación Inicial?\""
    echo "  ./scripts/preguntar.sh \"¿Puedo pagar en cuotas?\""
    echo "============================================================"
    exit 1
fi

# Cargar la URL del webhook desde config.json
if [ ! -f "config.json" ]; then
    echo "[ERROR] No se encontró config.json en el directorio actual."
    exit 1
fi

WEBHOOK_URL=$(grep -o '"webhook_url"[[:space:]]*:[[:space:]]*"[^"]*"' config.json | cut -d'"' -f4)

if [ -z "$WEBHOOK_URL" ]; then
    echo "[ERROR] No se pudo extraer webhook_url de config.json"
    exit 1
fi

# Generar un ID único basado en timestamp
ID="rapida_$(date +%s)"
PREGUNTA="$1"

echo "============================================================"
echo "  Enviando consulta..."
echo "  ID: $ID"
echo "  Pregunta: $PREGUNTA"
echo "============================================================"
echo ""

# Ejecutar curl con timeout de 120 segundos
RESPUESTA=$(curl -s --max-time 120 -X POST "$WEBHOOK_URL" \
    -H "Content-Type: application/json" \
    -d "{\"id\": \"$ID\", \"question\": \"$PREGUNTA\"}")

# Verificar si curl falló
if [ $? -ne 0 ]; then
    echo "❌ ERROR: La consulta tardó demasiado o falló la conexión."
    echo "   La API puede estar saturada. Intentá nuevamente en unos segundos."
    exit 1
fi

# Mostrar la respuesta formateada (si tiene jq instalado)
if command -v jq &> /dev/null; then
    echo "$RESPUESTA" | jq .
else
    echo "$RESPUESTA"
fi

echo ""
echo "============================================================"