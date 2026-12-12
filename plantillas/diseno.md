# Diseño de la solución

## Problema y alcance

Describan qué resuelve el prototipo y sus límites.

## Recorrido de una consulta

Incluyan un diagrama o descripción y las responsabilidades de Python, n8n y Gemini.

## Decisiones

Justifiquen estado, clasificación, fundamentación, persistencia y errores. Registren alternativas consideradas.

## Detalles de implementación

### Escritura atómica del estado
Para evitar la corrupción del archivo `data/estado.json` en caso de interrupciones (corte de luz, cierre forzoso del programa), el procesador escribe primero en un archivo temporal (`estado.tmp`) y luego lo renombra al archivo final. Esto garantiza que el estado siempre esté completo o no exista.

### Validación estricta del contrato
La función `validar_respuesta()` verifica que cada respuesta de n8n cumpla con:
- Todos los campos obligatorios presentes (`id`, `category`, `status`, `answer`, `reason`, `sources`).
- Tipos de datos correctos (strings, null, listas).
- Reglas cruzadas: si `status` es `resolved`, `answer` debe tener texto y `reason` debe ser `null`; si es `needs_review`, es al revés.
- Fuentes válidas y sin duplicados.
- Al menos una fuente citada si el estado es `resolved`.

Si alguna validación falla, la respuesta se registra como `error` y no contamina el estado.

### Pausa entre consultas
Se implementó una pausa de 5 segundos (`time.sleep(5)`) entre cada consulta para no saturar los límites de la API gratuita de Gemini. Esto previene errores de "rate limiting" y asegura que todas las consultas puedan procesarse correctamente.

### Lógica de reintentos
- Consultas con estado `resolved` o `needs_review`: se omiten en ejecuciones posteriores (no se reprocesan).
- Consultas con estado `error`: se reintentan automáticamente en la siguiente ejecución, permitiendo la recuperación ante fallos técnicos temporales.

## Organización del trabajo

Relacionen actividades, responsabilidades y revisión entre integrantes.
