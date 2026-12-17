#!/usr/bin/env python3
"""
procesar_rapido.py - Procesa múltiples consultas desde un archivo JSON.
Útil para pruebas masivas o demostraciones en lote.

Uso: python3 scripts/procesar_rapido.py [archivo.json]
     Si no se especifica archivo, usa scripts/consultas_rapidas.json por defecto.
"""

import json
import sys
import time
from pathlib import Path

try:
    import requests
    USAR_REQUESTS = True
except ImportError:
    import urllib.request
    import urllib.error
    USAR_REQUESTS = False

RUTA_CONFIG = Path("config.json")
RUTA_DEFAULT = Path("scripts/consultas_rapidas.json")


def cargar_config():
    if not RUTA_CONFIG.exists():
        print("[ERROR] No se encontró config.json")
        sys.exit(1)
    with RUTA_CONFIG.open("r", encoding="utf-8") as f:
        return json.load(f)["webhook_url"]


def cargar_consultas(ruta_archivo):
    ruta = Path(ruta_archivo)
    if not ruta.exists():
        print(f"[ERROR] No se encontró el archivo: {ruta}")
        sys.exit(1)
    with ruta.open("r", encoding="utf-8") as f:
        return json.load(f)


def enviar_consulta_requests(webhook_url, payload):
    try:
        # TIMEOUT AUMENTADO A 120 SEGUNDOS
        response = requests.post(webhook_url, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        raise Exception("Timeout: La API tardó más de 120s en responder.")
    except requests.exceptions.ConnectionError:
        raise Exception("Error de conexión: No se pudo conectar con n8n.")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Error de red: {e}")


def enviar_consulta_urllib(webhook_url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        # TIMEOUT AUMENTADO A 120 SEGUNDOS
        with urllib.request.urlopen(req, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise Exception(f"Error de red: {e}")


def enviar_consulta(webhook_url, payload):
    if USAR_REQUESTS:
        return enviar_consulta_requests(webhook_url, payload)
    else:
        return enviar_consulta_urllib(webhook_url, payload)


def main():
    # Determinar qué archivo usar
    if len(sys.argv) > 1:
        ruta_consultas = sys.argv[1]
    else:
        ruta_consultas = str(RUTA_DEFAULT)
    
    webhook_url = cargar_config()
    consultas = cargar_consultas(ruta_consultas)
    
    print("=" * 60)
    print("  PROCESAMIENTO EN LOTE - CENTRO HORIZONTE")
    print("=" * 60)
    print(f"  Archivo: {ruta_consultas}")
    print(f"  Total de consultas: {len(consultas)}")
    print("=" * 60)
    print()
    
    resultados = {"resolved": 0, "needs_review": 0, "error": 0}
    inicio_total = time.time()
    
    for i, pregunta in enumerate(consultas, 1):
        consulta_id = f"lote_{i:03d}"
        
        print(f"[{i}/{len(consultas)}] {pregunta}")
        
        payload = {"id": consulta_id, "question": pregunta}
        
        try:
            inicio = time.time()
            respuesta = enviar_consulta(webhook_url, payload)
            duracion = time.time() - inicio
            
            status = respuesta.get("status", "error")
            resultados[status] = resultados.get(status, 0) + 1
            
            print(f"  → Status:    {status}")
            print(f"  → Categoría: {respuesta.get('category', 'N/A')}")
            
            if respuesta.get('answer'):
                texto = respuesta['answer']
                if len(texto) > 120:
                    texto = texto[:120] + "..."
                print(f"  → Respuesta: {texto}")
            elif respuesta.get('reason'):
                texto = respuesta['reason']
                if len(texto) > 120:
                    texto = texto[:120] + "..."
                print(f"  → Razón:     {texto}")
            
            print(f"  ⏱️  {duracion:.2f}s")
            
        except Exception as e:
            resultados["error"] += 1
            # MANEJO LIMPIO DE ERRORES (sin traceback gigante)
            print(f"  → ❌ ERROR: {e}")
        
        print()
        
        # Pausa entre consultas para no saturar la API
        if i < len(consultas):
            time.sleep(3)
    
    duracion_total = time.time() - inicio_total
    
    print("=" * 60)
    print("  RESUMEN FINAL")
    print("=" * 60)
    print(f"  Total procesadas: {len(consultas)}")
    print(f"  ✅ Resueltas:     {resultados.get('resolved', 0)}")
    print(f"  ⚠️  Derivadas:     {resultados.get('needs_review', 0)}")
    print(f"  ❌ Errores:       {resultados.get('error', 0)}")
    print(f"  ⏱️  Tiempo total:  {duracion_total:.2f}s")
    print("=" * 60)


if __name__ == "__main__":
    main()