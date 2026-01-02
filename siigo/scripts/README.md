# Scripts de Utilidad - Siigo API

Colección de scripts útiles para trabajar con la API de Siigo.

## 📋 Índice

- [get_access_token.py](#get_access_tokenpy) - Generador de tokens de acceso
- [verify_date_order.py](#verify_date_orderpy) - Verificador de orden de fechas

---

## 🔐 get_access_token.py

Genera un access token válido para la API de Siigo que dura 24 horas.

### Requisitos

```bash
# Instalar dependencias
pip install requests
# O con uv
uv pip install requests
```

### Variables de Entorno

```bash
export SIIGO_USERNAME="tu-usuario@empresa.com"
export SIIGO_ACCESS_KEY="tu-access-key"
export SIIGO_PARTNER_ID="NombreDeTuApp"  # Opcional, default: TokenGenerator
```

El **Access Key** se obtiene en:
- Siigo Nube → Alianzas → Mi Credencial API

### Uso

```bash
# Usando variables de entorno
export SIIGO_USERNAME="usuario@empresa.com"
export SIIGO_ACCESS_KEY="tu-access-key"
python get_access_token.py

# O pasando las variables inline
SIIGO_USERNAME="usuario@empresa.com" SIIGO_ACCESS_KEY="tu-key" python get_access_token.py

# Con uv run
uv run python get_access_token.py
```

### Salida

El script:
1. ✅ Genera un nuevo access token
2. 💾 Guarda el token en `.siigo_token.json`
3. 📖 Muestra ejemplos de uso del token

```
================================================================================
📋 INFORMACIÓN DEL TOKEN
================================================================================

🔑 Access Token:
   eyJhbGciOiJSUzI1NiIsImtpZCI6...

📅 Generado: 2025-10-23 23:06:17
⏰ Expira:   2025-10-24 23:06:17
⏳ Válido por: 24 horas

💾 Token guardado en: .siigo_token.json
```

### Archivo de Token Generado

El token se guarda en `.siigo_token.json`:

```json
{
  "access_token": "eyJhbGci...",
  "expires_at": "2025-10-24T23:06:17",
  "generated_at": "2025-10-23T23:06:17"
}
```

### Ejemplos de Uso del Token

#### 1. Con curl

```bash
TOKEN=$(cat .siigo_token.json | jq -r .access_token)

curl -X GET "https://api.siigo.com/v1/invoices?page=1&page_size=10" \
  -H "Authorization: $TOKEN" \
  -H "Partner-Id: TokenGenerator"
```

#### 2. Con Python

```python
import json
import requests

# Cargar token desde archivo
with open('.siigo_token.json') as f:
    token_data = json.load(f)

headers = {
    "Authorization": token_data["access_token"],
    "Partner-Id": "TokenGenerator"
}

# Obtener facturas
response = requests.get(
    "https://api.siigo.com/v1/invoices",
    headers=headers,
    params={"page": 1, "page_size": 10}
)

print(response.json())
```

#### 3. Como Variable de Entorno

```bash
export SIIGO_ACCESS_TOKEN=$(cat .siigo_token.json | jq -r .access_token)

# Usar en otros scripts
curl -H "Authorization: $SIIGO_ACCESS_TOKEN" https://api.siigo.com/v1/invoices
```

### Manejo de Errores

El script maneja diferentes escenarios:

- ❌ **401 Unauthorized**: Credenciales inválidas
- ❌ **400 Bad Request**: Formato de credenciales incorrecto
- ❌ **Timeout**: La solicitud tardó más de 30 segundos
- ❌ **Connection Error**: No se pudo conectar a la API

---

## 📊 verify_date_order.py

Verifica el orden de fechas y la correcta aplicación de filtros en la API de Siigo.

### Uso

```bash
export SIIGO_USERNAME="usuario@empresa.com"
export SIIGO_ACCESS_KEY="tu-access-key"
uv run python verify_date_order.py
```

### Funcionalidad

El script:
1. 🔐 Genera un access token
2. 📥 Obtiene facturas filtradas por fecha
3. ✅ Verifica que las fechas estén ordenadas
4. 🔍 Valida que el filtro `updated_start` funcione correctamente
5. 📊 Muestra estadísticas del análisis

### Configuración

Edita estas variables en el script:

```python
UPDATED_START = "2025-09-01"  # Fecha de inicio
MAX_PAGES = 5                  # Número de páginas a analizar
```

### Salida

```
📊 Analizando orden de fechas desde 2025-09-01
   Analizando hasta 5 páginas

================================================================================
📄 Página 1
--------------------------------------------------------------------------------
  📝 Facturas en esta página: 100
  ✅ Orden correcto (ascendente)
  ✅ FILTRO FUNCIONA CORRECTAMENTE:
     Todos los registros tienen metadata.last_updated >= 2025-09-01

  📅 Rango de fechas en esta página:
      Primera: 2025-09-01T10:15:30
      Última:  2025-09-15T18:45:22
```

---

## 🔒 Seguridad

**IMPORTANTE**:
- ⚠️ **Nunca** commits el archivo `.siigo_token.json`
- ⚠️ **Nunca** commits credenciales en el código
- ✅ Usa variables de entorno para las credenciales
- ✅ El archivo `.siigo_token.json` está en `.gitignore`

---

## 📚 Recursos Adicionales

- [Documentación Oficial de Siigo API](https://siigoapi.docs.apiary.io)
- [Siigo API en Postman](https://documenter.getpostman.com/view/3290183/siigo-api/7TNfr62)
- [Obtener Credenciales API](https://siigo.com/nube)

---

## 🤝 Soporte

Para reportar problemas o sugerencias con estos scripts, crea un issue en el repositorio.
