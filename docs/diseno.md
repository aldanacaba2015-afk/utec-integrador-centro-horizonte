# Diseño de la solución

## Problema y alcance
El prototipo resuelve el procesamiento automático de consultas de usuarios para el "Centro Horizonte" (organización educativa ficticia). 
- **Alcance:** Responder preguntas sobre institución, cursos, inscripciones, calendario y certificaciones basándose estrictamente en `knowledge/knowledge_base.md`.
- **Límites:** No responde preguntas fuera de este alcance (ej. servicios bancarios, migratorios), no inventa información y deriva a revisión humana cualquier caso ambiguo, parcial o que la documentación reserve para atención humana.

## Recorrido de una consulta
1. **Python (Orquestador):** Lee los archivos `.txt` de la carpeta `inbox/`. Verifica en `data/estado.json` si la consulta ya fue procesada (`resolved` o `needs_review`). Si no, la envía.
2. **n8n (Procesador):** Recibe el JSON `{"id": "...", "question": "..."}`. Lee el archivo `/files/knowledge/knowledge_base.md`. Construye un prompt que incluye la base de conocimiento y la pregunta, y lo envía a Gemini.
3. **Gemini (Cerebro):** Analiza el prompt y genera una respuesta estricta en formato JSON, clasificando la categoría, el estado y citando las fuentes.
4. **n8n (Limpiador):** Recibe la respuesta de Gemini, elimina cualquier formato Markdown sobrante (```json) y la devuelve a Python.
5. **Python (Validador y Persistencia):** Recibe el JSON, valida que cumpla con el contrato (campos obligatorios, tipos de datos, fuentes válidas). Si es válido, lo guarda en `data/estado.json`. Si hay un fallo técnico, lo registra como `error` para reintentar luego.

## Decisiones (Política de Estados)
Basado en la especificación técnica, se aplicará la siguiente lógica:
1. **Consulta respondible con la documentación:** `status`: "resolved", `answer`: texto, `reason`: null, `sources`: lista con al menos una fuente.
2. **Consulta ambigua o sin información suficiente:** `status`: "needs_review", `answer`: null, `reason`: explicación breve, `sources`: lista vacía o con fuentes consultadas.
3. **Consulta con varias preguntas (solo algunas respondibles):** `status`: "needs_review" (se deriva el conjunto si una parte requiere revisión).
4. **Fallo técnico durante el procesamiento:** Python captura la excepción y registra `status`: "error" con una razón descriptiva, para reintentar en la siguiente ejecución.

## Organización del trabajo
- **Integrante:** Aldana.
- **Responsabilidades:** Análisis del problema, diseño de la solución, implementación del procesador Python, configuración del workflow en n8n y documentación de pruebas.
- **Revisión:** Se verificará que cada respuesta de la IA esté fundamentada en `knowledge_base.md` y que el JSON cumpla estrictamente con la especificación técnica.