#!/usr/bin/env python3
"""
Script para generar un access token de la API de Siigo.

El token generado es válido por 24 horas y se puede usar para hacer
llamadas directas a la API de Siigo.

Uso:
    python get_access_token.py

Variables de entorno requeridas:
    SIIGO_USERNAME: Usuario de acceso a Siigo API
    SIIGO_ACCESS_KEY: Access Key de Siigo API

Ejemplo:
    export SIIGO_USERNAME="usuario@empresa.com"
    export SIIGO_ACCESS_KEY="tu-access-key"
    python get_access_token.py
"""

import os
import sys
import json
from datetime import datetime, timedelta
import requests


class SiigoTokenGenerator:
    """Generador de tokens de acceso para Siigo API"""

    BASE_URL = "https://api.siigo.com"
    AUTH_URL = f"{BASE_URL}/auth"

    def __init__(self, username: str, access_key: str, partner_id: str = "TokenGenerator"):
        """
        Inicializa el generador de tokens.

        Args:
            username: Usuario de Siigo API
            access_key: Access Key de Siigo API
            partner_id: Identificador de la aplicación (opcional)
        """
        self.username = username
        self.access_key = access_key
        self.partner_id = partner_id

    def generate_token(self) -> dict:
        """
        Genera un nuevo access token.

        Returns:
            dict: Diccionario con el token y metadatos
                {
                    "access_token": "...",
                    "expires_at": "2025-10-24T12:00:00",
                    "generated_at": "2025-10-23T12:00:00"
                }

        Raises:
            Exception: Si hay un error en la autenticación
        """
        headers = {
            "Content-Type": "application/json",
            "Partner-Id": self.partner_id
        }

        payload = {
            "username": self.username,
            "access_key": self.access_key
        }

        print("🔐 Generando access token para Siigo API...")
        print(f"   Usuario: {self.username}")
        print(f"   Partner-Id: {self.partner_id}\n")

        try:
            response = requests.post(
                self.AUTH_URL,
                json=payload,
                headers=headers,
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                access_token = data.get("access_token")

                if not access_token:
                    raise Exception("No se recibió access_token en la respuesta")

                # Calcular fecha de expiración (24 horas desde ahora)
                now = datetime.now()
                expires_at = now + timedelta(hours=24)

                result = {
                    "access_token": access_token,
                    "expires_at": expires_at.isoformat(),
                    "generated_at": now.isoformat()
                }

                print("✅ Token generado exitosamente\n")
                print("=" * 80)
                print("📋 INFORMACIÓN DEL TOKEN")
                print("=" * 80)
                print(f"\n🔑 Access Token:")
                print(f"   {access_token}\n")
                print(f"📅 Generado: {now.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"⏰ Expira:   {expires_at.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"⏳ Válido por: 24 horas\n")

                return result

            elif response.status_code == 401:
                error_detail = response.json() if response.text else {}
                raise Exception(
                    f"Credenciales inválidas (401)\n"
                    f"Verifica que SIIGO_USERNAME y SIIGO_ACCESS_KEY sean correctos.\n"
                    f"Detalle: {json.dumps(error_detail, indent=2)}"
                )
            elif response.status_code == 400:
                error_detail = response.json() if response.text else {}
                raise Exception(
                    f"Solicitud inválida (400)\n"
                    f"Verifica el formato de las credenciales.\n"
                    f"Detalle: {json.dumps(error_detail, indent=2)}"
                )
            else:
                raise Exception(
                    f"Error inesperado: {response.status_code}\n"
                    f"Respuesta: {response.text}"
                )

        except requests.exceptions.Timeout:
            raise Exception("Timeout: La solicitud tardó más de 30 segundos")
        except requests.exceptions.ConnectionError:
            raise Exception("Error de conexión: No se pudo conectar a la API de Siigo")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error en la solicitud HTTP: {str(e)}")

    def save_token_to_file(self, token_data: dict, filename: str = ".siigo_token.json"):
        """
        Guarda el token en un archivo JSON.

        Args:
            token_data: Diccionario con los datos del token
            filename: Nombre del archivo donde guardar el token
        """
        filepath = os.path.join(os.path.dirname(__file__), filename)

        with open(filepath, 'w') as f:
            json.dump(token_data, f, indent=2)

        print(f"💾 Token guardado en: {filepath}\n")

    def print_usage_example(self, access_token: str):
        """
        Imprime ejemplos de uso del token.

        Args:
            access_token: El token de acceso generado
        """
        print("=" * 80)
        print("📖 EJEMPLOS DE USO")
        print("=" * 80)
        print("\n1️⃣  Usando curl para obtener facturas:\n")
        print(f'curl -X GET "https://api.siigo.com/v1/invoices?page=1&page_size=10" \\')
        print(f'  -H "Authorization: {access_token}" \\')
        print(f'  -H "Partner-Id: {self.partner_id}"\n')

        print("2️⃣  Usando Python requests:\n")
        print("import requests\n")
        print("headers = {")
        print(f'    "Authorization": "{access_token}",')
        print(f'    "Partner-Id": "{self.partner_id}"')
        print("}")
        print('response = requests.get(')
        print('    "https://api.siigo.com/v1/invoices",')
        print('    headers=headers,')
        print('    params={"page": 1, "page_size": 10}')
        print(")\n")

        print("3️⃣  Variable de entorno para scripts:\n")
        print(f'export SIIGO_ACCESS_TOKEN="{access_token}"\n')


def main():
    """Función principal"""

    print("\n" + "=" * 80)
    print("🔐 GENERADOR DE ACCESS TOKEN - SIIGO API")
    print("=" * 80 + "\n")

    # Obtener credenciales de variables de entorno
    username = os.getenv("SIIGO_USERNAME")
    access_key = os.getenv("SIIGO_ACCESS_KEY")
    partner_id = os.getenv("SIIGO_PARTNER_ID", "TokenGenerator")

    # Validar que las credenciales estén configuradas
    if not username or not access_key:
        print("❌ Error: Credenciales no configuradas\n")
        print("Configura las siguientes variables de entorno:\n")
        print("  export SIIGO_USERNAME='tu-usuario@empresa.com'")
        print("  export SIIGO_ACCESS_KEY='tu-access-key'\n")
        print("Opcional:")
        print("  export SIIGO_PARTNER_ID='NombreDeTuApp'\n")
        print("El Access Key se obtiene en:")
        print("  Siigo Nube > Alianzas > Mi Credencial API\n")
        sys.exit(1)

    try:
        # Generar token
        generator = SiigoTokenGenerator(username, access_key, partner_id)
        token_data = generator.generate_token()

        # Guardar token en archivo
        generator.save_token_to_file(token_data)

        # Mostrar ejemplos de uso
        generator.print_usage_example(token_data["access_token"])

        print("=" * 80)
        print("✅ PROCESO COMPLETADO")
        print("=" * 80 + "\n")

        # Retornar el token para uso en scripts
        return token_data["access_token"]

    except Exception as e:
        print("\n" + "=" * 80)
        print("❌ ERROR")
        print("=" * 80)
        print(f"\n{str(e)}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
