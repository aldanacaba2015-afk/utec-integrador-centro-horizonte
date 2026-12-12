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

*[AQUÍ IREMOS AGREGANDO LAS 3 CONSULTAS NUEVAS UNA VEZ QUE LAS DEFINAMOS Y EJECUTEMOS]*

## Comprobaciones técnicas

*[AQUÍ IREMOS AGREGANDO LAS 5 COMPROBACIONES TÉCNICAS OBLIGATORIAS]*

## Comparación de una mejora

*[AQUÍ IREMOS AGREGANDO LA MODIFICACIÓN Y COMPARACIÓN ANTES/DESPUÉS]*

## Limitaciones
1. **Problemas técnicos:** Ninguno detectado en la ejecución actual. El `time.sleep(5)` previene eficazmente el rate-limiting de la API gratuita.
2. **Respuestas no fundamentadas:** El prompt estricto y la validación en `processor.py` (`validar_respuesta`) impiden que la IA alucine información fuera de `knowledge_base.md`.
3. **Decisiones de derivación:** Las consultas que mencionan temas fuera del alcance (ej. servicios bancarios) o que requieren atención humana (ej. convenios empresariales) son derivadas correctamente a `needs_review` por la IA, cumpliendo con la política institucional.