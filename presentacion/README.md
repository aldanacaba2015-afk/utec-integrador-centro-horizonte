# Guía de Presentación y Demostración

Este documento contiene el guion y los comandos para la defensa oral del proyecto.

## Estructura de la presentación
1. **Introducción:** Problema (evitar alucinaciones de IA) y solución (triaje fundamentado o derivado).
2. **Arquitectura:** Flujo Python → n8n → Gemini → Validación → Persistencia.
3. **Demostración 1:** Consulta resuelta con fuentes vs. consulta derivada a revisión humana.
4. **Demostración 2:** Fallo técnico (detener n8n) y recuperación automática (reintento).
5. **Decisiones y Conclusiones:** Validación de contrato, escritura atómica y mejora del prompt.

## Comandos para la demostración en vivo

### 1. Consulta resuelta con información respaldada
```bash
curl -X POST http://127.0.0.1:5678/webhook/consultas \
-H "Content-Type: application/json" \
-d '{"id": "demo1", "question": "¿Cuáles son los requisitos para Programación Inicial?"}'
```

### 2. Consulta derivada a revisión humana
```bash
curl -X POST http://127.0.0.1:5678/webhook/consultas \
-H "Content-Type: application/json" \
-d '{"id": "demo2", "question": "¿Puedo pagar los cursos en cuotas?"}'
```

### 3. Fallo técnico y recuperación
```bash
# Detener n8n
docker compose stop

# Ejecutar Python (registra error sin romperse)
python3 processor.py

# Reiniciar n8n
docker compose up -d --wait

# Volver a ejecutar (reintento automático)
python3 processor.py
```

## Enlaces a evidencias
- [Diseño](../docs/diseno.md)
- [Bitácora](../docs/bitacora.md)
- [Pruebas](../docs/pruebas.md)

## 🛠️ Scripts Auxiliares

Para facilitar las pruebas, demostraciones y el uso diario del sistema, se incluyen tres scripts que permiten enviar consultas al sistema **sin necesidad de escribir comandos `curl` extensos**.

### Requisitos previos

Antes de usar cualquiera de los scripts, asegurate de que:

1. **n8n esté corriendo:**
   ```bash
   docker compose up -d --wait
   ```
2. **El workflow esté activo** en `http://localhost:5678` (interruptor en verde).
3. **El archivo `config.json`** exista en la raíz del proyecto con la URL del webhook configurada.

### 1. Consulta rápida (Bash)

Envía **una sola consulta** al sistema y muestra la respuesta en formato JSON. Ideal para pruebas puntuales o preguntas espontáneas durante una demostración.

**Sintaxis:**
```bash
./scripts/preguntar.sh "Tu pregunta aquí"
```

**Ejemplos:**
```bash
./scripts/preguntar.sh "¿Cuáles son los requisitos para Programación Inicial?"
./scripts/preguntar.sh "¿Puedo pagar los cursos en cuotas?"
./scripts/preguntar.sh "¿Qué es el Centro Horizonte?"
```

**Salida esperada:**
```json
{
  "id": "rapida_1797540583",
  "category": "institucion",
  "status": "resolved",
  "answer": "Centro Horizonte es una organización educativa...",
  "reason": null,
  "sources": ["institucion"]
}
```

### 2. Modo interactivo (Python)

Permite hacer **múltiples preguntas de forma conversacional**, una tras otra, sin tener que volver a escribir el comando cada vez. Ideal para explorar el sistema en vivo.

**Sintaxis:**
```bash
python3 scripts/consulta_interactiva.py
```

**Uso:**
1. Ejecutá el comando.
2. Escribí tu pregunta cuando aparezca el prompt `❓ Tu pregunta:`.
3. Presioná `Enter` y esperá la respuesta.
4. Repetí el proceso con otra pregunta, o escribí `salir` para terminar.

**Comandos especiales dentro del modo interactivo:**
- `salir`, `exit` o `quit` → Termina la sesión.
- `ayuda` o `help` → Muestra ejemplos de preguntas.

### 3. Procesamiento en lote (Python)

Procesa **múltiples consultas de forma automática** desde un archivo JSON. Ideal para pruebas masivas, validación del sistema o demostraciones de robustez.

**Sintaxis:**
```bash
# Usando el archivo por defecto (scripts/consultas_rapidas.json)
python3 scripts/procesar_rapido.py

# Usando un archivo personalizado
python3 scripts/procesar_rapido.py mi_archivo.json
```

**Formato del archivo JSON de entrada:**
```json
[
  "¿Pregunta 1?",
  "¿Pregunta 2?",
  "¿Pregunta 3?"
]
```

**Salida esperada:**
El script muestra el progreso de cada consulta y al final presenta un **resumen** con:
- Total de consultas procesadas.
- Cantidad de respuestas `resolved` (resueltas).
- Cantidad de respuestas `needs_review` (derivadas a revisión humana).
- Cantidad de errores técnicos.
- Tiempo total de ejecución.

### Manejo de errores

Los tres scripts están diseñados para manejar de forma elegante los errores comunes:

- **Timeout (API lenta):** Esperan hasta 120 segundos antes de reportar un error.
- **Error de conexión:** Informan claramente si n8n no está corriendo.
- **API saturada:** Sugieren reintentar en unos segundos.

Ningún script interrumpe el procesamiento de las consultas restantes si una falla.