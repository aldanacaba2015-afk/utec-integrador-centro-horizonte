"""
processor.py - Procesador de consultas del Centro Horizonte.
Lee consultas desde inbox/, las envía a n8n para su análisis con Gemini,
valida la respuesta contra el contrato JSON y persiste el estado.
🌟 MEJORA COMERCIAL: Incluye Caché Inteligente para reducir costos de API en preguntas frecuentes.
"""

import json
import os
import sys
import time
import re  # 🌟 MEJORA COMERCIAL: Para normalizar texto
from pathlib import Path

from http_client import call_n8n, WebhookError

# ============================================================
# CONSTANTES Y RUTAS
# ============================================================
RUTA_CONFIG = Path("config.json")
RUTA_INBOX = Path("inbox")
RUTA_ESTADO = Path("data/estado.json")
RUTA_CACHE = Path("data/cache.json")  # 🌟 MEJORA COMERCIAL: Archivo de caché

CATEGORIAS_VALIDAS = {
    "institucion", "cursos", "inscripciones",
    "horarios", "calendario", "certificaciones", "fuera_de_alcance"
}
ESTADOS_VALIDOS = {"resolved", "needs_review", "error"}
FUENTES_VALIDAS = {
    "institucion", "cursos", "inscripciones",
    "calendario", "certificaciones"
}

# ============================================================
# FUNCIONES DE CONFIGURACIÓN
# ============================================================
def cargar_config() -> dict:
    if not RUTA_CONFIG.exists():
        print(f"[ERROR] No se encontró el archivo de configuración: {RUTA_CONFIG}")
        print("Copia config.example.json a config.json y completa la URL del webhook.")
        sys.exit(1)
    
    try:
        with RUTA_CONFIG.open("r", encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[ERROR] El archivo config.json está malformado: {e}")
        sys.exit(1)
    
    if "webhook_url" not in config:
        print("[ERROR] Falta la clave 'webhook_url' en config.json")
        sys.exit(1)
    
    return config

# ============================================================
# FUNCIONES DE ESTADO (persistencia JSON)
# ============================================================
def cargar_estado() -> dict:
    if not RUTA_ESTADO.exists():
        print(f"[INFO] Archivo de estado no existe. Se creará uno nuevo en {RUTA_ESTADO}")
        return {}
    
    try:
        with RUTA_ESTADO.open("r", encoding="utf-8") as f:
            contenido = f.read()
            if not contenido.strip():
                return {}
            estado = json.loads(contenido)
            if not isinstance(estado, dict):
                raise ValueError("El archivo de estado no contiene un objeto JSON válido.")
            return estado
    except (json.JSONDecodeError, ValueError) as e:
        print(f"[ERROR] Archivo de estado corrupto: {e}")
        print(f"[ERROR] El archivo {RUTA_ESTADO} NO será modificado. Revísalo manualmente.")
        sys.exit(1)

def guardar_estado(estado: dict) -> None:
    RUTA_ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ruta_temporal = RUTA_ESTADO.with_suffix(".tmp")
    with ruta_temporal.open("w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)
    ruta_temporal.replace(RUTA_ESTADO)

# ============================================================
# 🌟 MEJORA COMERCIAL: FUNCIONES DE CACHÉ INTELIGENTE
# ============================================================
def normalizar_texto(texto: str) -> str:
    """Elimina puntuación, pasa a minúsculas y quita espacios extra para mejorar el match de caché."""
    texto = texto.lower().strip()
    texto = re.sub(r'[^\w\s]', '', texto)  # Quita signos de puntuación
    texto = re.sub(r'\s+', ' ', texto)     # Normaliza espacios múltiples
    return texto

def cargar_cache() -> dict:
    """Carga el caché de respuestas. Si está corrupto, retorna vacío (es solo caché, no es crítico)."""
    if not RUTA_CACHE.exists():
        return {}
    try:
        with RUTA_CACHE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}

def guardar_cache(cache: dict) -> None:
    """Guarda el caché de forma atómica para evitar corrupción."""
    RUTA_CACHE.parent.mkdir(parents=True, exist_ok=True)
    ruta_temporal = RUTA_CACHE.with_suffix(".tmp")
    with ruta_temporal.open("w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)
    ruta_temporal.replace(RUTA_CACHE)

# ============================================================
# FUNCIONES DE LECTURA DE CONSULTAS
# ============================================================
def leer_consultas() -> list[tuple[str, str]]:
    if not RUTA_INBOX.exists():
        print(f"[ERROR] No existe la carpeta inbox/ en {RUTA_INBOX.absolute()}")
        sys.exit(1)
    
    archivos_txt = sorted(RUTA_INBOX.glob("*.txt"))
    consultas = []
    
    for archivo in archivos_txt:
        consulta_id = archivo.stem
        try:
            with archivo.open("r", encoding="utf-8") as f:
                pregunta = f.read().strip()
            consultas.append((consulta_id, pregunta))
        except OSError as e:
            print(f"[WARN] No se pudo leer {archivo.name}: {e}")
    
    return consultas

# ============================================================
# FUNCIÓN DE VALIDACIÓN DEL CONTRATO JSON
# ============================================================
def validar_respuesta(respuesta: dict, id_esperado: str) -> tuple[bool, str]:
    if not isinstance(respuesta, dict):
        return False, "La respuesta no es un objeto JSON."
    
    campos_obligatorios = {"id", "category", "status", "answer", "reason", "sources"}
    campos_faltantes = campos_obligatorios - set(respuesta.keys())
    if campos_faltantes:
        return False, f"Faltan campos obligatorios: {campos_faltantes}"
    
    if respuesta["id"] != id_esperado:
        return False, f"El id '{respuesta['id']}' no coincide con el esperado '{id_esperado}'."
    
    if respuesta["category"] not in CATEGORIAS_VALIDAS:
        return False, f"Categoría inválida: '{respuesta['category']}'"
    
    if respuesta["status"] not in ESTADOS_VALIDOS:
        return False, f"Estado inválido: '{respuesta['status']}'"
    
    if respuesta["status"] == "resolved":
        if not isinstance(respuesta["answer"], str) or not respuesta["answer"].strip():
            return False, "En estado 'resolved', 'answer' debe ser texto no vacío."
        if respuesta["reason"] is not None:
            return False, "En estado 'resolved', 'reason' debe ser null."
    else:  # needs_review
        if respuesta["answer"] is not None:
            return False, "En estado 'needs_review', 'answer' debe ser null."
        if not isinstance(respuesta["reason"], str) or not respuesta["reason"].strip():
            return False, "En estado 'needs_review', 'reason' debe ser texto no vacío."
    
    sources = respuesta["sources"]
    if not isinstance(sources, list):
        return False, "'sources' debe ser una lista."
    if len(sources) != len(set(sources)):
        return False, "'sources' contiene duplicados."
    fuentes_invalidas = set(sources) - FUENTES_VALIDAS
    if fuentes_invalidas:
        return False, f"Fuentes inválidas en 'sources': {fuentes_invalidas}"
    
    if respuesta["status"] == "resolved" and len(sources) == 0:
        return False, "Una respuesta 'resolved' debe citar al menos una fuente."
    
    return True, ""

# ============================================================
# FUNCIÓN DE ENVÍO A N8N
# ============================================================
def enviar_a_n8n(consulta_id: str, pregunta: str, webhook_url: str) -> dict:
    payload = {"id": consulta_id, "question": pregunta}
    respuesta = call_n8n(webhook_url, payload)
    return respuesta

# ============================================================
# FUNCIÓN PRINCIPAL (orquestadora)
# ============================================================
def procesar_todo() -> None:
    print("=" * 60)
    print("PROCESADOR DE CONSULTAS - CENTRO HORIZONTE")
    print("=" * 60)
    
    config = cargar_config()
    webhook_url = config["webhook_url"]
    print(f"[INFO] Webhook configurado: {webhook_url}")
    
    estado = cargar_estado()
    print(f"[INFO] Estado cargado: {len(estado)} consulta(s) registrada(s).")
    
    # 🌟 MEJORA COMERCIAL: Cargar caché al inicio
    cache = cargar_cache()
    print(f"[INFO] Caché cargada: {len(cache)} pregunta(s) en memoria (Costo API evitado).")
    
    consultas = leer_consultas()
    if not consultas:
        print("[INFO] Inbox vacío. No hay consultas para procesar. Finalizando.")
        return
    print(f"[INFO] Consultas encontradas en inbox: {len(consultas)}")
    
    modifico_estado = False
    
    for consulta_id, pregunta in consultas:
        print(f"\n--- Procesando: {consulta_id} ---")
        
        if not pregunta:
            print(f"[WARN] Consulta vacía. Registrando como error.")
            estado[consulta_id] = {"status": "error", "reason": "La consulta está vacía.", "id": consulta_id}
            modifico_estado = True
            continue
        
        if consulta_id in estado:
            status_previo = estado[consulta_id].get("status")
            if status_previo in ("resolved", "needs_review"):
                print(f"[SKIP] Ya procesada con estado '{status_previo}'. Se omite.")
                continue
            elif status_previo == "error":
                print(f"[RETRY] Estado previo 'error'. Se reintentará.")
        
        # 🌟 MEJORA COMERCIAL: Verificar Caché antes de llamar a la API
        pregunta_norm = normalizar_texto(pregunta)
        if pregunta_norm in cache:
            print(f"[CACHE HIT] ⚡ Respuesta encontrada en caché (Costo API: $0)")
            respuesta_cacheada = cache[pregunta_norm].copy()
            respuesta_cacheada["id"] = consulta_id  # Actualizamos el ID al actual
            estado[consulta_id] = respuesta_cacheada
            modifico_estado = True
            continue
        
        try:
            respuesta = enviar_a_n8n(consulta_id, pregunta, webhook_url)
        except WebhookError as e:
            print(f"[ERROR] Fallo técnico del Webhook: {e}")
            estado[consulta_id] = {"status": "error", "reason": f"Fallo técnico del Webhook: {e}", "id": consulta_id}
            modifico_estado = True
            continue
        
        es_valida, mensaje_error = validar_respuesta(respuesta, consulta_id)
        
        if not es_valida:
            print(f"[ERROR] Respuesta inválida: {mensaje_error}")
            estado[consulta_id] = {"status": "error", "reason": f"Respuesta no cumple el contrato: {mensaje_error}", "id": consulta_id}
            modifico_estado = True
            continue
        
        # 🌟 MEJORA COMERCIAL: Guardar en caché para futuras consultas idénticas
        cache[pregunta_norm] = respuesta.copy()
        guardar_cache(cache)
        
        estado[consulta_id] = respuesta
        modifico_estado = True
        print(f"[OK] Estado '{respuesta['status']}' - Categoría: {respuesta['category']}")
        time.sleep(5) # Pausa breve para no saturar la API gratuita
    
    if modifico_estado:
        guardar_estado(estado)
    else:
        print("\n[INFO] No se realizaron cambios en el estado.")
    
    print("\n" + "=" * 60)
    print("PROCESAMIENTO FINALIZADO")
    print("=" * 60)

if __name__ == "__main__":
    procesar_todo()