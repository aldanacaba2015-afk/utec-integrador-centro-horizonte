#!/usr/bin/env python3
"""
consulta_interactiva.py - Modo interactivo para probar consultas una por vez.
Permite hacer preguntas al sistema sin escribir el comando curl completo.

Uso: python3 scripts/consulta_interactiva.py
"""

import json
import sys
import time
from pathlib import Path

# Intentar importar requests, si no está instalado usar urllib
try:
    import requests
    USAR_REQUESTS = True
except ImportError:
    import urllib.request
    import urllib.error
    USAR_REQUESTS = False

RUTA_CONFIG = Path("config.json")


def cargar_config():
    """Carga la URL del webhook desde config.json"""
    if not RUTA_CONFIG.exists():
        print("[ERROR] No se encontró config.json en el directorio actual.")
        sys.exit(1)
    
    with RUTA_CONFIG.open("r", encoding="utf-8") as f:
        config = json.load(f)
    
    if "webhook_url" not in config:
        print("[ERROR] Falta 'webhook_url' en config.json")
        sys.exit(1)
    
    return config["webhook_url"]


def enviar_consulta_requests(webhook_url, pregunta, consulta_id):
    """Envía la consulta usando la librería requests"""
    payload = {"id": consulta_id, "question": pregunta}
    try:
        # TIMEOUT AUMENTADO A 120 SEGUNDOS
        response = requests.post(webhook_url, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return {"error": "Timeout: La consulta tardó más de 120 segundos. La API puede estar saturada."}
    except requests.exceptions.ConnectionError:
        return {"error": "Error de conexión: No se pudo conectar con n8n. Verificá que esté corriendo."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Error de red: {e}"}


def enviar_consulta_urllib(webhook_url, pregunta, consulta_id):
    """Envía la consulta usando urllib (sin dependencias externas)"""
    payload = json.dumps({"id": consulta_id, "question": pregunta}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        # TIMEOUT AUMENTADO A 120 SEGUNDOS
        with urllib.request.urlopen(req, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as e:
        return {"error": f"Error de red: {e}"}


def enviar_consulta(webhook_url, pregunta, consulta_id):
    """Envía la consulta con la librería disponible"""
    if USAR_REQUESTS:
        return enviar_consulta_requests(webhook_url, pregunta, consulta_id)
    else:
        return enviar_consulta_urllib(webhook_url, pregunta, consulta_id)


def mostrar_respuesta(respuesta):
    """Muestra la respuesta de forma amigable"""
    if "error" in respuesta:
        print("\n  ❌ Error:")
        print(f"     {respuesta['error']}")
        return
    
    print(f"\n  📋 Resultado:")
    print(f"     Status:    {respuesta.get('status', 'N/A')}")
    print(f"     Categoría: {respuesta.get('category', 'N/A')}")
    
    if respuesta.get('answer'):
        print(f"     Respuesta: {respuesta['answer']}")
    
    if respuesta.get('reason'):
        print(f"     Razón:     {respuesta['reason']}")
    
    if respuesta.get('sources'):
        print(f"     Fuentes:   {', '.join(respuesta['sources'])}")


def main():
    print("=" * 60)
    print("  MODO INTERACTIVO - CENTRO HORIZONTE")
    print("=" * 60)
    print()
    print("  Escribe tu pregunta y presiona Enter.")
    print("  Comandos especiales:")
    print("    - 'salir' / 'exit'  → Terminar")
    print("    - 'ayuda' / 'help'  → Ver ejemplos")
    print("=" * 60)
    
    webhook_url = cargar_config()
    contador = 0
    
    while True:
        try:
            pregunta = input("\n❓ Tu pregunta: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n¡Hasta luego!")
            break
        
        if not pregunta:
            continue
        
        if pregunta.lower() in ["salir", "exit", "quit"]:
            print("\n¡Hasta luego!")
            break
        
        if pregunta.lower() in ["ayuda", "help"]:
            print("\n  Ejemplos de preguntas:")
            print("    - ¿Requisitos para Programación Inicial?")
            print("    - ¿Cuándo inician las clases?")
            print("    - ¿Puedo pagar en cuotas?")
            print("    - ¿Cómo obtengo la constancia de participación?")
            continue
        
        contador += 1
        consulta_id = f"interactiva_{int(time.time())}_{contador}"
        
        print("\n  ⏳ Consultando al sistema...")
        inicio = time.time()
        respuesta = enviar_consulta(webhook_url, pregunta, consulta_id)
        duracion = time.time() - inicio
        
        mostrar_respuesta(respuesta)
        print(f"\n  ⏱️  Tiempo de respuesta: {duracion:.2f} segundos")


if __name__ == "__main__":
    main()