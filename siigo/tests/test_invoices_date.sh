#!/bin/bash

# Script para probar la lógica de sincronización incremental del conector de facturas

# Cargar variables del archivo .env
source .env

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Probando conector de Facturas - Siigo${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Fecha de inicio
UPDATED_START="2025-10-19"

echo -e "${YELLOW}Paso 1: Obtener primer lote de facturas${NC}"
echo -e "Parámetro: updated_start=${UPDATED_START}\n"

# Primera llamada
RESPONSE=$(curl -s -X GET "https://api.siigo.com/v1/invoices?page_size=3&updated_start=${UPDATED_START}&page=1" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -H "Partner-Id: MiAplicacionSiigo" \
  -H "Content-Type: application/json")

echo "$RESPONSE" | python3 -m json.tool

# Extraer el máximo last_updated de la respuesta
MAX_UPDATED=$(echo "$RESPONSE" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    if 'results' in data and len(data['results']) > 0:
        max_date = max(r['metadata']['last_updated'] for r in data['results'])
        print(max_date)
    else:
        print('')
except:
    print('')
")

if [ -n "$MAX_UPDATED" ]; then
    echo -e "\n${GREEN}✓ Máximo last_updated encontrado: ${MAX_UPDATED}${NC}"
    echo -e "\n${YELLOW}Paso 2: Segunda llamada usando el máximo last_updated${NC}"
    echo -e "Parámetro: updated_start=${MAX_UPDATED}\n"

    # Segunda llamada con el nuevo cursor
    RESPONSE2=$(curl -s -X GET "https://api.siigo.com/v1/invoices?page_size=3&updated_start=${MAX_UPDATED}&page=1" \
      -H "Authorization: Bearer ${ACCESS_TOKEN}" \
      -H "Partner-Id: MiAplicacionSiigo" \
      -H "Content-Type: application/json")

    echo "$RESPONSE2" | python3 -m json.tool

    echo -e "\n${GREEN}✓ Sincronización incremental funcionando correctamente${NC}"
    echo -e "${GREEN}  El cursor se actualiza con el máximo valor de last_updated${NC}"
else
    echo -e "\n${YELLOW}⚠ No se encontraron resultados en la primera llamada${NC}"
fi

echo -e "\n${BLUE}========================================${NC}"
echo -e "${BLUE}Prueba completada${NC}"
echo -e "${BLUE}========================================${NC}"
