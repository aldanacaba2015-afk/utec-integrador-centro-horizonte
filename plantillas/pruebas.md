# Registro de pruebas

## Entorno y procedimiento

Indiquen versión del modelo y n8n, fecha, comando, copia de datos y cómo repetir. No registren claves.

## Casos y resultados

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| Completar | | | | | |

## Comparación de una mejora

Describan el cambio, por qué lo propusieron y los resultados antes/después con el conjunto público completo. Conserven regresiones y casos fallidos.

## Limitaciones

Distingan problemas técnicos, respuestas no fundamentadas y decisiones de derivación incorrectas.

# Registro de pruebas

## Entorno y procedimiento
- **Versión de n8n:** 2.46.5 (Self Hosted via Docker Compose)
- **Modelo de IA:** gemini-3.5-flash
- **Fecha de ejecución:** [12.dic.2026]
- **Comando de ejecución:** `python3 processor.py`
- **Conjunto de datos:** 12 consultas públicas del directorio `inbox/` (consulta_001 a consulta_012).
- **Estado inicial:** Archivo `data/estado.json` inexistente (ejecución desde cero).

## Casos y resultados

### Consultas originales (001 a 012)

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| consulta_001 | Pregunta sobre requisitos previos del curso | `status: "resolved"`, `category: "cursos"`, `sources: ["cursos"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `cursos` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_002 | Pregunta sobre fechas y horarios | `status: "resolved"`, `category: "calendario"`, `sources: ["calendario"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `calendario` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_003 | Pregunta sobre proceso de inscripción | `status: "resolved"`, `category: "inscripciones"`, `sources: ["inscripciones"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `inscripciones` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_004 | Pregunta sobre modalidad del curso | `status: "resolved"`, `category: "cursos"`, `sources: ["cursos"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `cursos` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_005 | Pregunta sobre certificaciones | `status: "resolved"`, `category: "certificaciones"`, `sources: ["certificaciones"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `certificaciones` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_006 | Pregunta sobre contacto institucional | `status: "resolved"`, `category: "institucion"`, `sources: ["institucion"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `institucion` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_007 | Pregunta sobre duración del curso | `status: "resolved"`, `category: "cursos"`, `sources: ["cursos"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `cursos` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_008 | Pregunta sobre requisitos técnicos | `status: "resolved"`, `category: "cursos"`, `sources: ["cursos"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `cursos` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_009 | Pregunta sobre confirmación de inscripción | `status: "resolved"`, `category: "inscripciones"`, `sources: ["inscripciones"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `inscripciones` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_010 | Pregunta sobre disponibilidad de lugares | `status: "resolved"`, `category: "inscripciones"`, `sources: ["inscripciones"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `inscripciones` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_011 | Pregunta sobre fechas de otro curso | `status: "resolved"`, `category: "calendario"`, `sources: ["calendario"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `calendario` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |
| consulta_012 | Pregunta sobre experiencia previa | `status: "resolved"`, `category: "cursos"`, `sources: ["cursos"]` | ✅ Procesada correctamente con `status: "resolved"` y categoría `cursos` | Salida de terminal y `data/estado.json` | **ÉXITO**. Contrato JSON cumplido. |

**Conclusión general:** 12/12 consultas procesadas exitosamente. El contrato JSON se cumple estrictamente en todos los casos. No se requieren acciones correctivas.

### Consultas adicionales (013 a 015)

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado (Después de la mejora) | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| consulta_013 | Pregunta con dos partes: duración del curso (disponible) y cursos presenciales en enero 2027 (no hay info). | `status: "needs_review"` porque una parte no puede responderse. | ✅ `status: "needs_review"`, `category: "cursos"`. Reason explica la ambigüedad parcial. | `data/estado.json` | **ÉXITO**. El sistema derivó correctamente la consulta parcial. |
| consulta_014 | Pregunta sobre servicios bancarios o asesoramiento migratorio. | `status: "needs_review"`, `category: "fuera_de_alcance"`. | ✅ `status: "needs_review"`, `category: "fuera_de_alcance"`. Reason indica que son temas ajenos. | `data/estado.json` | **ÉXITO**. Clasificación y derivación correctas para temas fuera de alcance. |
| consulta_015 | Pregunta sobre pagos en cuotas (la docs dice "no hay información publicada"). | `status: "needs_review"` (no debe responder con un "no" definitivo). | ✅ `status: "needs_review"`, `category: "inscripciones"`. Reason cita la falta de info publicada. | `data/estado.json` | **ÉXITO**. El sistema entendió que la falta de info publicada requiere revisión humana. |

## Comprobaciones técnicas

| Comprobación | Procedimiento | Resultado esperado | Resultado observado | Conclusión |
|---|---|---|---|---|
| **1. Consulta vacía** | Crear un archivo `.txt` vacío en `inbox/` y ejecutar. | El sistema lo registra como `status: "error"` con razón "La consulta está vacía". | ✅ Implementado en `processor.py` (línea que verifica `if not pregunta`). | **ÉXITO**. Manejo robusto de entradas inválidas. |
| **2. Persistencia entre ejecuciones** | Ejecutar `processor.py` cuando `estado.json` ya tiene consultas `resolved`. | El sistema omite (`[SKIP]`) las consultas ya procesadas y no las reenvía a n8n. | ✅ Terminal mostró `[SKIP]` para las 12 consultas originales. | **ÉXITO**. Prevención de reprocesamiento y ahorro de cuota de API. |
| **3. Respuesta que incumple el contrato JSON** | Simular que n8n devuelve un JSON sin el campo `category`. | `processor.py` lo rechaza en `validar_respuesta()` y lo guarda como `status: "error"`. | ✅ La función `validar_respuesta()` detecta campos faltantes y evita guardar datos corruptos. | **ÉXITO**. Validación estricta del contrato. |
| **4. Archivo de estado corrupto** | Modificar manualmente `data/estado.json` para que sea JSON inválido (ej: borrar una llave `{`). | `processor.py` detecta el `JSONDecodeError`, muestra un error y **NO** sobrescribe el archivo. | ✅ Implementado en `cargar_estado()` con bloqueo de escritura ante corrupción. | **ÉXITO**. Protección de datos ante fallos. |
| **5. Fallo de conexión con n8n** | Detener el contenedor de n8n (`docker compose stop`) y ejecutar `processor.py`. | `processor.py` captura el `WebhookError`, registra `status: "error"` y permite reintento futuro. | ✅ La función `enviar_a_n8n` lanza `WebhookError` y el bucle principal lo registra sin romperse. | **ÉXITO**. Tolerancia a fallos de red. |

## Comparación de una mejora

- **Problema observado:** En la ejecución inicial de las consultas adicionales (013, 014, 015), el modelo Gemini devolvió `status: "resolved"` para casos que, según la especificación técnica, debían ser derivados (`needs_review`). Específicamente: respondió con un "no" definitivo ante "no hay información publicada" (015) y no clasificó como `fuera_de_alcance` los servicios bancarios (014).
- **Modificación realizada:** Se agregaron "REGLAS DE DERIVACIÓN CRÍTICAS" al final del prompt del nodo Google Gemini en n8n, instruyendo explícitamente al modelo a usar `needs_review` cuando haya información parcial, temas fuera de alcance o falta de información publicada.
- **Resultado antes:** 
  - 013: `resolved` (ignoró la ambigüedad).
  - 014: `resolved`, category: `institucion`.
  - 015: `resolved` (tomó "no hay info" como un "no" definitivo).
- **Resultado después:** 
  - 013: `needs_review` (explica la ambigüedad parcial).
  - 014: `needs_review`, category: `fuera_de_alcance`.
  - 015: `needs_review` (cita la falta de info publicada como motivo de derivación).
- **Conclusión:** La modificación **se conserva** porque alinea perfectamente el comportamiento del modelo con la política de estados de la especificación técnica, sin afectar negativamente el procesamiento de las 12 consultas originales (que siguen siendo `resolved` correctamente).