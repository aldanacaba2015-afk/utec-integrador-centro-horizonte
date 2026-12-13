# Registro de pruebas

## Entorno y procedimiento
- **Versión de n8n:** 2.46.5 (Self Hosted via Docker Compose)
- **Modelo de IA:** gemini-3.5-flash
- **Fecha de ejecución:** 13 de diciembre de 2026
- **Comando de ejecución:** `python3 processor.py`
- **Conjunto de datos:** 15 consultas en el directorio `inbox/` (12 públicas + 3 adicionales de borde).

## Casos y resultados

### Consultas originales (001 a 012)
| Caso o identificador | Entrada o condición | Comportamiento esperado | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| consulta_001 a 012 | Archivos `.txt` con preguntas sobre cursos, calendario, inscripciones, etc. | `status: "resolved"`, `answer` con texto fundamentado, `sources` con al menos una fuente válida. | ✅ 12/12 procesadas exitosamente con `status: "resolved"` y categorías correctas. | Salida de terminal y `data/estado.json`. | **ÉXITO**. El contrato JSON se cumple estrictamente. |

### Consultas adicionales (013 a 015)
| Caso o identificador | Entrada o condición | Comportamiento esperado | Resultado observado (Después de la mejora) | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| consulta_013 | Pregunta con dos partes: duración (disponible) y cursos presenciales en enero 2027 (sin info). | `status: "needs_review"` porque una parte no puede responderse. | ✅ `status: "needs_review"`, `category: "cursos"`. Reason explica la ambigüedad parcial. | `data/estado.json` | **ÉXITO**. Derivación correcta de consulta parcial. |
| consulta_014 | Pregunta sobre servicios bancarios o asesoramiento migratorio. | `status: "needs_review"`, `category: "fuera_de_alcance"`. | ✅ `status: "needs_review"`, `category: "fuera_de_alcance"`. Reason indica temas ajenos. | `data/estado.json` | **ÉXITO**. Clasificación y derivación correctas. |
| consulta_015 | Pregunta sobre pagos en cuotas (la docs dice "no hay información publicada"). | `status: "needs_review"` (no debe responder con un "no" definitivo). | ✅ `status: "needs_review"`, `category: "inscripciones"`. Reason cita la falta de info. | `data/estado.json` | **ÉXITO**. Entendió que la falta de info requiere revisión humana. |

## Comprobaciones técnicas

| Comprobación | Procedimiento | Resultado esperado | Resultado observado (Evidencia real de terminal) | Conclusión |
|---|---|---|---|---|
| **1. Consulta vacía** | Crear `inbox/consulta_vacia.txt` vacío y ejecutar. | El sistema lo detecta, no llama al webhook y lo registra como `error`. | ✅ Terminal mostró: `[WARN] Consulta vacía. Registrando como error.` sin consumir API. | **ÉXITO**. Validación de entrada robusta. |
| **2. Persistencia** | Ejecutar con `estado.json` existente. | Omite (`[SKIP]`) consultas `resolved`/`needs_review`. | ✅ Terminal mostró `[SKIP]` en las consultas ya procesadas, evitando reprocesamiento. | **ÉXITO**. Prevención de reprocesamiento y ahorro de cuota. |
| **3. Archivo de estado corrupto** | Modificar `estado.json` para que sea JSON inválido (ej: `echo "{..." > data/estado.json`). | El sistema detecta el error, avisa y **NO** sobrescribe el archivo dañado. | ✅ Terminal mostró: `[ERROR] Archivo de estado corrupto: Expecting ',' delimiter... El archivo data/estado.json NO será modificado.` | **ÉXITO**. Integridad de datos protegida ante corrupción. |
| **4. Fallo de conexión con n8n** | Detener el contenedor (`docker compose stop`) y ejecutar el procesador. | Python captura el error de red, lo registra como `error` y continúa sin romperse. | ✅ Terminal mostró: `[ERROR] Fallo técnico del Webhook: ... [Errno 111] Connection refused`. El procesamiento continuó haciendo `[SKIP]` al resto. | **ÉXITO**. Tolerancia a fallos de red (Fault Tolerance). |
| **5. Recuperación tras fallo** | Reiniciar el contenedor (`docker compose up -d --wait`) y volver a ejecutar. | El sistema reintenta (`[RETRY]`) automáticamente las consultas que quedaron en estado `error`. | ✅ Terminal mostró `[RETRY] Estado previo 'error'. Se reintentará.` seguido de `[OK] Estado 'resolved'` (o `needs_review`) para las consultas afectadas. | **ÉXITO**. Capacidad de auto-recuperación (Self-Healing). |

## Comparación de una mejora
- **Problema observado:** En la ejecución inicial de las consultas adicionales, el modelo marcó como `resolved` casos que debían ser `needs_review` (temas fuera de alcance, falta de info publicada, consultas parciales).
- **Modificación realizada:** Se agregaron "REGLAS DE DERIVACIÓN CRÍTICAS" al final del prompt del nodo Google Gemini en n8n, instruyendo explícitamente al modelo a priorizar `needs_review` en estos escenarios.
- **Resultado antes:** 013: `resolved`, 014: `resolved` (institucion), 015: `resolved`.
- **Resultado después:** 013: `needs_review` (explica ambigüedad), 014: `needs_review` (fuera_de_alcance), 015: `needs_review` (cita falta de info).
- **Conclusión:** La modificación **se conserva** porque alinea perfectamente el comportamiento del modelo con la política de estados de la especificación técnica, sin afectar el procesamiento de las 12 consultas originales.

## Limitaciones
1. **Dependencia de API:** El sistema depende de la disponibilidad de la API de Google Gemini. Los fallos de red se gestionan registrando un estado `error` para reintento, pero requieren intervención si el fallo es persistente.
2. **Base de conocimiento estática:** Los cambios en la institución requieren actualizar `knowledge_base.md` y reiniciar el contenedor de n8n para que los cambios surtan efecto.

## Comprobaciones técnicas obligatorias

| Comprobación | Procedimiento | Resultado esperado | Resultado observado (Evidencia real de terminal) | Conclusión |
|---|---|---|---|---|
| **1. Consulta vacía** | Crear `inbox/consulta_vacia.txt` vacío y ejecutar. | El sistema lo detecta, no llama al webhook y lo registra como `error`. | ✅ Terminal mostró: `[WARN] Consulta vacía. Registrando como error.` sin consumir API. | **ÉXITO**. Validación de entrada robusta. |
| **2. Persistencia** | Ejecutar con `estado.json` existente. | Omite (`[SKIP]`) consultas `resolved`/`needs_review`. | ✅ Terminal mostró `[SKIP]` en las consultas ya procesadas, evitando reprocesamiento. | **ÉXITO**. Prevención de reprocesamiento y ahorro de cuota. |
| **3. Archivo de estado corrupto** | Modificar `estado.json` para que sea JSON inválido. | El sistema detecta el error, avisa y **NO** sobrescribe el archivo dañado. | ✅ Terminal mostró: `[ERROR] Archivo de estado corrupto... El archivo data/estado.json NO será modificado.` | **ÉXITO**. Integridad de datos protegida ante corrupción. |
| **4. Fallo de conexión con n8n** | Detener el contenedor (`docker compose stop`) y ejecutar. | Python captura el error de red, lo registra como `error` y continúa sin romperse. | ✅ Terminal mostró: `[ERROR] Fallo técnico del Webhook: ... [Errno 111] Connection refused`. El procesamiento continuó haciendo `[SKIP]` al resto. | **ÉXITO**. Tolerancia a fallos de red (Fault Tolerance). |
| **5. Recuperación tras fallo** | Reiniciar el contenedor (`docker compose up -d --wait`) y volver a ejecutar. | El sistema reintenta (`[RETRY]`) automáticamente las consultas que quedaron en estado `error`. | ✅ Terminal mostró `[RETRY] Estado previo 'error'. Se reintentará.` seguido de `[OK]` para las consultas afectadas. | **ÉXITO**. Capacidad de auto-recuperación (Self-Healing). |

## Comparación de una mejora (Prompt de IA)
- **Problema observado:** En la ejecución inicial de las consultas adicionales (013, 014, 015), el modelo marcó como `resolved` casos que, según la especificación técnica, debían ser `needs_review` (temas fuera de alcance, falta de info publicada, consultas parciales).
- **Modificación realizada:** Se agregaron "REGLAS DE DERIVACIÓN CRÍTICAS" al final del prompt del nodo Google Gemini en n8n, instruyendo explícitamente al modelo a priorizar `needs_review` en estos escenarios.
- **Resultado antes:** 013: `resolved`, 014: `resolved` (institucion), 015: `resolved`.
- **Resultado después:** 013: `needs_review` (explica ambigüedad), 014: `needs_review` (fuera_de_alcance), 015: `needs_review` (cita falta de info).
- **Conclusión:** La modificación **se conserva** porque alinea perfectamente el comportamiento del modelo con la política de estados de la especificación técnica, sin afectar el procesamiento de las 12 consultas originales.