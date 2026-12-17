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

## Detalles de implementación

### Escritura atómica del estado
Para evitar la corrupción del archivo `data/estado.json` en caso de interrupciones (corte de luz, cierre forzoso del programa), el procesador escribe primero en un archivo temporal (`estado.tmp`) y luego lo renombra al archivo final. Esto garantiza que el estado siempre esté completo o no exista.

### Scripts Auxiliares de Prueba y Demostración
Para facilitar las pruebas, la validación y las demostraciones en vivo, se desarrollaron tres scripts auxiliares en la carpeta `scripts/`:
- **`preguntar.sh`**: Permite enviar una consulta rápida desde la terminal sin escribir comandos `curl` extensos.
- **`consulta_interactiva.py`**: Ofrece un modo conversacional para probar múltiples preguntas de forma secuencial.
- **`procesar_rapido.py`**: Procesa en lote un archivo JSON con múltiples consultas (por defecto, las 15 consultas reales del `inbox/`), mostrando un resumen final de estados.

Estos scripts incorporan un **timeout de 120 segundos** y un **manejo limpio de errores** (captura específica de `Timeout` y `ConnectionError`), lo que evita que un fallo momentáneo de la API gratuita interrumpa una demostración o un procesamiento en lote.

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

## Decisiones Técnicas de Implementación

### 1. Gestión de Límites de la API (Rate Limiting)
Dado que la capa gratuita de Google AI tiene límites de solicitudes por minuto/día, se decidió generar y configurar **3 credenciales de API distintas** (provenientes de proyectos diferentes en Google Cloud). Esto garantiza que el procesamiento de las 12+ consultas no se interrumpa por bloqueos temporales, asegurando la reproducibilidad de las pruebas.

### 2. Selección del Modelo de IA
Aunque la guía de inicio sugería un modelo específico, debido a la disponibilidad regional y las restricciones de la capa gratuita, se implementó el modelo **`gemini-3.5-flash`** (o la variante "Flash" de texto disponible). Esta desviación fue **consultada y validada con el profesor**, asegurando que cumple con los requisitos técnicos de rendimiento y formato JSON.

### 3. Robustez en la Respuesta del Webhook (Nodo Code)
Se tomó la decisión técnica de no confiar en que la IA devuelva un JSON perfecto. El nodo **Code** actúa como un "amortiguador" (buffer):
- Intercepta errores de la API (gracias a la configuración "On Error: Continue" del nodo Gemini).
- Limpia caracteres de formato markdown (` ```json `).
- Utiliza `JSON.parse()` para convertir la respuesta en un **objeto nativo**, evitando el error de n8n "Invalid JSON in Response Body".
- Provee un fallback (plan B) con `status: "needs_review"` si la respuesta está vacía o corrupta, protegiendo al procesador Python de fallos técnicos.

### 4. Estandarización de Nombres de Archivos
Se estableció la convención de que el workflow exportado debe llamarse estrictamente `workflow.json`. Se evita el uso de nombres con espacios o caracteres especiales (como los que genera n8n por defecto al exportar) para prevenir errores de sintaxis en scripts de terminal y asegurar una integración limpia con Git.

## Organización del trabajo
- **Integrante:** Aldana Caballero.
- **Responsabilidades:** Análisis del problema, diseño de la solución, implementación del procesador Python, configuración del workflow en n8n y documentación de pruebas.
- **Revisión:** Se verificará que cada respuesta de la IA esté fundamentada en `knowledge_base.md` y que el JSON cumpla estrictamente con la especificación técnica.

## Uso responsable de IA

### Datos
- **Documentación utilizada:** El sistema utiliza exclusivamente `knowledge/knowledge_base.md` como fuente de verdad. No se entrena ningún modelo; se usa RAG (Retrieval-Augmented Generation) básico inyectando el texto en el prompt.
- **Limitaciones y sesgos:** La IA solo puede responder lo que está explícitamente en el documento. Si la documentación es ambigua o no menciona un tema (ej. "pagos en cuotas"), el sistema está diseñado para derivar a revisión humana (`needs_review`), evitando alucinaciones.

### Herramientas y procesos
- **Tecnologías:** Python 3, n8n 2.46.5, Google Gemini (gemini-3.5-flash).
- **Verificación:** Cada respuesta generada por la IA pasa por la función `validar_respuesta()` en Python, que verifica estrictamente el contrato JSON (campos, tipos, reglas cruzadas y fuentes válidas) antes de aceptar el dato.

### Seguridad y privacidad
- **Protección de credenciales:** La API Key de Gemini se gestúa mediante el sistema de "Credentials" de n8n, encriptada y nunca expuesta en el código fuente ni en el archivo `workflow.json` exportado.
- **Datos locales:** El archivo `config.json` y `data/*.json` están excluidos de Git mediante `.gitignore`, protegiendo la configuración local y los datos de ejecución.

### Funcionalidades y limitaciones
- **Alcance definido:** El sistema responde solo sobre institución, cursos, inscripciones, horarios, calendario y certificaciones. Todo lo demás se clasifica como `fuera_de_alcance`.
- **Comunicación de limitaciones:** Cuando el sistema no puede responder, lo comunica explícitamente en el campo `reason` del JSON con el estado `needs_review`, indicando que se requiere revisión manual, tal como lo exige la política del Centro Horizonte.

### Ingeniería de Prompt para el Control de Estados
Durante la fase de pruebas, se detectó que el modelo podía marcar erróneamente como `resolved` consultas con información parcial, fuera de alcance o con falta de datos publicados. Para mitigar este riesgo sin agregar complejidad lógica al código, se implementaron **"Reglas de Derivación Críticas"** directamente en el prompt del nodo Gemini.

Esta decisión de diseño garantiza que el modelo priorice el estado `needs_review` ante ambigüedades o temas ajenos a la institución, alineando el comportamiento de la IA con la especificación técnica y previniendo alucinaciones o respuestas definitivas incorrectas.

## Validación del diseño mediante pruebas
El diseño propuesto no solo se mantuvo en el plano teórico, fue sometido a pruebas que validaron sus decisiones arquitectónicas:
1. **Validación de la escritura atómica:** La prueba de "Archivo de estado corrupto" demostró que el sistema detecta la corrupción y se niega a sobrescribir el archivo, protegiendo la integridad de los datos tal como se diseñó.
2. **Validación del desacoplamiento:** La prueba de "Fallo de conexión con n8n" demostró que Python puede operar de forma resiliente, registrando el error y continuando, sin que el fallo del servicio externo colapse el orquestador.
3. **Validación de la ingeniería de prompt:** Las pruebas de las consultas 013, 014 y 015 confirmaron que agregar "Reglas de Derivación Críticas" al prompt es la solución más efectiva para alinear el comportamiento de la IA con la política de estados, sin necesidad de agregar complejidad lógica al código Python.