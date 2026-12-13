# Sistema inteligente de gestión de consultas — Centro Horizonte

## 1. Equipo
- **Integrante:** Aldana

## 2. Descripción de la solución
Sistema de triaje que procesa consultas de usuarios utilizando IA, garantizando que las respuestas estén fundamentadas en la documentación institucional (`knowledge_base.md`) o se deriven a revisión humana.

**Recorrido de una consulta:**
1. **Python** lee `inbox/`, verifica `data/estado.json` y envía la consulta a n8n.
2. **n8n** inyecta `knowledge_base.md` como contexto y consulta a Google Gemini.
3. **Gemini** devuelve un JSON estructurado (categoría, estado, respuesta, fuentes).
4. **Python** valida estrictamente el contrato JSON. Si es válido, lo persiste. Si hay fallo técnico, lo registra como `error` para reintentar.

## 3. Configuración y ejecución
1. **Requisitos:** Docker, Python 3.11+, Clave API de Google Gemini.
2. **Configuración:** Copiar `cp config.example.json config.json` y verificar la `webhook_url`.
3. **Entorno:** Ejecutar `docker compose up -d --wait` y verificar con `docker compose ps`.
4. **n8n:** Abrir `http://localhost:5678`, crear cuenta local, agregar credencial "Google Gemini" con tu API Key.
5. **Workflow:** En n8n, importar el archivo `workflow.json` de este repositorio, asignar la credencial al nodo Gemini y activar el flujo (interruptor verde).
6. **Ejecutar:** `python3 processor.py`

## 4. Reproducción de pruebas
- **Desde cero:** `rm data/estado.json` y luego `python3 processor.py`.
- **Verificar:** `cat data/estado.json` o `grep -A 5 "consulta_013" data/estado.json`.
- **Prueba individual:**
  ```bash
  curl -X POST http://127.0.0.1:5678/webhook/consultas \
  -H "Content-Type: application/json" \
  -d '{"id": "p1", "question": "¿Pregunta?"}'
  ```

## 5. Decisiones y Limitaciones
- **Decisiones:** Validación estricta del contrato en Python, escritura atómica del estado (`.tmp`), y "Reglas de Derivación Críticas" en el prompt de Gemini para evitar alucinaciones.
- **Limitaciones:** Dependencia de la API de Gemini y base de conocimiento estática.

## 6. Enlaces a la documentación
- [Diseño y Uso Responsable de IA](docs/diseno.md)
- [Bitácora de trabajo](docs/bitacora.md)
- [Registro de pruebas](docs/pruebas.md)
- [Guía de presentación](presentacion/README.md)