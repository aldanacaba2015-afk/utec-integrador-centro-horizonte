### Sesión 1: Reinicio del proyecto, inicialización de Git y Diseño

- **Fecha:** [11.dic.2026]
- **Participantes:** Aldana Caballero.
- **Propósito:** Inicializar el repositorio Git desde cero tras una pérdida de datos, vincularlo con GitHub y redefinir la arquitectura base del sistema de forma segura y documentada.
- **Cambios realizados:** 
  - Inicialización de Git, configuración de usuario y primer commit del starter kit.
  - Vinculación exitosa con repositorio remoto en GitHub.
  - Creación de `docs/diseno.md` y `docs/bitacora.md` con la arquitectura base y las reglas de negocio.
- **Decisiones y motivos:** Se decidió que Python sea el único responsable de la persistencia y reintentos, mientras que n8n se encarga exclusivamente de la orquestación de datos y la llamada a la API. Esto mantiene el sistema desacoplado, simple y robusto.
- **Dificultades:** Se perdió el avance realizado durante la primera semana de trabajo debido a inconvenientes en la ejecución y gestión del entorno local. Esto obligó a reiniciar el proyecto desde cero. Como medida correctiva inmediata, se implementó un flujo de trabajo estricto con Git y GitHub para garantizar que todo avance quede versionado y respaldado momento a momento, evitando que esta situación se repita.
- **Uso de IA:** Se utilizó IA para estructurar el borrador inicial de los documentos de diseño, verificando manualmente que todas las reglas y contratos coincidan al 100% con la especificación técnica proporcionada por los docentes.
- **Próximos pasos:** Configurar el entorno Docker, verificar la conexión de n8n con la API de Gemini y comenzar la implementación del `processor.py`.

### Sesión 2: Configuración y verificación del entorno (Actividad 1)
- **Fecha:** [12.dic.2026]
- **Participantes:** Aldana Caballero.
- **Propósito:** Iniciar el entorno de Docker, configurar n8n y vincular la credencial de Google Gemini.
- **Cambios realizados:** 
  - Ejecución exitosa de `docker compose up -d --wait`.
  - Creación de cuenta local en n8n y configuración de la credencial "Google Gemini" con la clave API válida.
  - Verificación del montaje del volumen `knowledge_base.md` dentro del contenedor.
- **Decisiones y motivos:** Se utilizó la imagen oficial `docker.n8n.io/n8nio/n8n:2.46.5` especificada en el starter para garantizar la reproducibilidad del entorno. La carpeta `knowledge/` se monta en modo solo lectura (`:ro`) por seguridad.
- **Dificultades:** Ninguna. El entorno levantó correctamente y la credencial fue validada por n8n.
- **Uso de IA:** No se utilizó IA en esta fase de configuración de infraestructura.
- **Próximos pasos:** Comenzar la implementación del `processor.py` (Actividad 2) y la creación del workflow en n8n (Actividad 3).

### Sesión 3: Implementación del procesador Python (Actividad 2)
- **Fecha:** [12.dic.2026]
- **Participantes:** Aldana Caballero.
- **Propósito:** Implementar el procesador Python que orquesta la lectura de consultas, el envío a n8n, la validación del contrato JSON y la persistencia del estado.
- **Cambios realizados:** 
  - Creación de `config.json` a partir de `config.example.json` con la URL local del webhook.
  - Implementación de `processor.py` con las siguientes funciones: carga de configuración, gestión del estado (con protección contra corrupción), lectura del inbox, validación estricta del contrato JSON, envío a n8n con manejo de errores, y orquestación del procesamiento con lógica de reintento.
- **Decisiones y motivos:** 
  - **Separación de configuración (`config.json`):** Se externalizó la URL del webhook para seguir buenas prácticas de ingeniería (seguridad, flexibilidad y no subir datos locales a GitHub).
  - **Validación estricta del contrato:** Se implementó la función `validar_respuesta()` que verifica todos los campos, tipos y reglas cruzadas de la especificación técnica antes de aceptar cualquier respuesta. Esto protege la integridad del archivo de estado.
  - **Escritura atómica del estado:** Se usa un archivo temporal (`estado.tmp`) antes de renombrar al archivo final, evitando la corrupción por interrupciones.
  - **Pausa entre consultas (`time.sleep(2)`):** Para no saturar los límites de la API gratuita de Gemini.
  - **Lógica de reintentos:** Las consultas con estado `error` se reintentan en la siguiente ejecución, mientras que `resolved` y `needs_review` se omiten para evitar reprocesamientos.
- **Dificultades:** Ninguna en esta fase. El código se implementó siguiendo estrictamente la especificación técnica.
- **Uso de IA:** Se utilizó IA como asistente para estructurar el código y verificar que cada función cumpla con los requisitos del contrato. Toda la lógica fue revisada manualmente contra la especificación técnica.
- **Próximos pasos:** Construir el workflow de n8n (Actividad 3) que recibirá las consultas de Python, leerá la base de conocimiento, consultará a Gemini y devolverá el JSON con el formato esperado.