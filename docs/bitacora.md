### Sesión 1: Reinicio del proyecto, inicialización de Git y Diseño

- **Fecha:** [11.dic.2026]
- **Participantes:** Aldana Caballero.
- **Propósito:** Inicializar el repositorio Git desde cero tras una pérdida de datos, vincularlo con GitHub y redefinir la arquitectura base del sistema de forma segura y documentada.
- **Cambios realizados:** 
  - Inicialización de Git, configuración de usuario y primer commit del starter kit.
  - Vinculación exitosa con repositorio remoto en GitHub.
  - Creación de `docs/diseno.md` y `docs/bitacora.md` con la arquitectura base.
- **Decisiones y motivos:** Se decidió que Python sea el único responsable de la persistencia y reintentos, mientras que n8n se encarga exclusivamente de la orquestación de datos y la llamada a la API. Esto mantiene el sistema desacoplado, simple y robusto.
- **Dificultades:** Se perdió el avance realizado durante la primera semana de trabajo debido a inconvenientes en la ejecución y gestión del entorno local. Esto obligó a reiniciar el proyecto desde cero.
Se quiso implementar un flujo que pudiera razonar con dos cerebros gemini, en caso de que uno de ellos tuviera inconvenientes con la API, en las modificaciones y pruebas se generó un bucle de correcciones y una pérdida del recorrido por las limitaciones técnicas no tenidas en cuenta y visualizadas en ese momento. En el proceso también se descuidó la actualización progresiva en github. 
Como medida correctiva inmediata, se implementó un flujo de trabajo estricto con Git y GitHub para garantizar que todo avance quede versionado y respaldado momento a momento, evitando que esta situación se repita.
- **Uso de IA:** Se utilizó IA (Qwen3.7-Plus) para estructurar el borrador inicial de los documentos de diseño, verificando manualmente que todas las reglas y contratos coincidan al 100% con la especificación técnica proporcionada por los docentes.
El uso de IA estuvo vinculado a la par de la realización del proyecto, apoyando la identificación de inconvenientes y mejoras, así como también en la generación de código.
Operó como una guía y además apoyó en la estructura del markdown.
- **Próximos pasos:** Configurar el entorno Docker, verificar la conexión de n8n con la API de Gemini y comenzar la implementación del `processor.py`.

### Sesión 2: Configuración y verificación del entorno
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
- **Próximos pasos:** Comenzar la implementación del `processor.py` y la creación del workflow en n8n.

### Sesión 3: Implementación del procesador Python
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
  - **Pausa entre consultas (`time.sleep(5)`):** Para no saturar los límites de la API gratuita de Gemini.
  - **Lógica de reintentos:** Las consultas con estado `error` se reintentan en la siguiente ejecución, mientras que `resolved` y `needs_review` se omiten para evitar reprocesamientos.
- **Dificultades:** Ninguna en esta fase. El código se implementó siguiendo estrictamente la especificación técnica.
- **Uso de IA:** Se utilizó IA como asistente para estructurar el código y verificar que cada función cumpla con los requisitos del contrato. Toda la lógica fue revisada manualmente contra la especificación técnica.
- **Próximos pasos:** Construir el workflow de n8n que recibirá las consultas de Python, leerá la base de conocimiento, consultará a Gemini y devolverá el JSON con el formato esperado.

### Sesión 4: Construcción, ajuste y ejecución del workflow de n8n
- **Fecha:** [12.dic.2026]
- **Participantes:** Aldana Caballero.
- **Propósito:** Construir el flujo de n8n, resolver inconvenientes de límites de API y formato JSON, y ejecutar el procesamiento completo de las 12 consultas.
- **Cambios realizados:** 
  - Configuración de un flujo lineal de 6 nodos (Webhook, Read File, Extract File, Gemini, Code, Respond to Webhook).
  - Implementación de una estrategia de 3 credenciales de API de Google (de proyectos distintos) para evitar bloqueos por límites de uso (rate limiting) durante las pruebas.
  - Cambio del modelo de IA a `gemini-3.5-flash` (o variante Flash disponible), decisión consultada y validada previamente con el profesor debido a la disponibilidad de los modelos sugeridos en el starter.
  - Publicación del flujo (interruptor en "Active") y exportación del archivo a la carpeta raíz del proyecto.
  - Validación exitosa del endpoint mediante `curl`, obteniendo un JSON con `status: "resolved"` y fuentes correctas.
  - Ejecución exitosa de `python3 processor.py`, procesando las 12 consultas del `inbox/` sin errores, generando el archivo `data/estado.json`.
- **Decisiones y motivos:** 
  - **Múltiples credenciales:** Se decidió rotar o tener a disposición 3 claves de API para garantizar la continuidad del desarrollo sin interrupciones por cuotas gratuitas.
  - **Nodo Code como amortiguador:** Se implementó lógica `try/catch` y `JSON.parse()` para garantizar que n8n *siempre* devuelva un objeto JSON válido a Python, incluso si la IA falla o devuelve formato markdown.
  - **On Error: Continue en Gemini:** Permite que el flujo no se rompa ante un fallo de red, delegando el manejo del error al nodo Code.
- **Dificultades y soluciones:** 
  1. *Error "Invalid JSON in Response Body":* Ocurrió porque el nodo Code devolvía un string en lugar de un objeto. Se solucionó aplicando `JSON.parse()` en el código JavaScript.
  2. *Inconveniente en Git:* Al exportar, n8n nombró el archivo "Centro Horizonte - Triaje.json". Los espacios generaban riesgos en la terminal. Se solucionó renombrándolo manualmente a `workflow.json` antes de hacer el `git add`.
- **Uso de IA:** Se utilizó para generar el esqueleto del código JavaScript del nodo Code y refinar el prompt, verificando manualmente que el contrato JSON se cumpla estrictamente.
- **Próximos pasos:** 
  1. Crear 3 consultas adicionales en `inbox/` (consulta_013, 014, 015) cubriendo situaciones diferentes (ambigua, fuera de alcance, sin información suficiente).
  2. Documentar el resultado esperado de cada caso nuevo antes de ejecutar.
  3. Ejecutar `python3 processor.py` para procesar solo las 3 consultas nuevas.
  4. Realizar las 5 comprobaciones técnicas obligatorias (consulta vacía, persistencia, contrato JSON inválido, estado corrupto, fallo de conexión).
  5. Implementar una modificación justificada en el código, workflow o prompt, y comparar resultados antes/después.
  6. Actualizar `README.md` con la descripción completa del proyecto y comandos de ejecución.
  7. Crear `presentacion/README.md` con la presentación y demostración.
  8. Auditoría final de seguridad (verificar que no haya secretos en el repositorio).
  9. Commits finales y preparación para la defensa oral.

  ### Sesión 5: Pruebas adicionales, diagnóstico y mejora del prompt
- **Fecha:** 12.dic.2026
- **Participantes:** Aldana Caballero.
- **Propósito:** Ejecutar las 3 consultas adicionales, detectar casos borde donde la IA no cumplía la política de estados, implementar una mejora en el prompt y validar la corrección.
- **Cambios realizados:** 
  - Creación de `consulta_013.txt`, `014.txt` y `015.txt` en `inbox/`.
  - Ejecución inicial que reveló que la IA marcaba como `resolved` casos que debían ser `needs_review` (temas fuera de alcance, falta de info publicada, consultas parciales).
  - Modificación del prompt en el nodo Gemini de n8n, agregando "REGLAS DE DERIVACIÓN CRÍTICAS".
  - Script de Python para forzar el reintento de las 3 consultas modificando su estado a `error`.
  - Re-ejecución exitosa: las 3 consultas ahora se derivan correctamente a `needs_review`.
  - Actualización completa de `docs/pruebas.md` con las 5 comprobaciones técnicas obligatorias y la comparación antes/después.
- **Decisiones y motivos:** Se decidió modificar el prompt en lugar del código Python, ya que el problema era de interpretación semántica del modelo, no de validación de contrato. El código Python ya funcionaba perfectamente al recibir el JSON.
- **Dificultades:** Ninguna. El ciclo de detección, modificación y validación funcionó de manera fluida y demostró la robustez del sistema de reintentos.
- **Uso de IA:** Se utilizó para analizar la discrepancia entre la respuesta de la IA y la especificación técnica, y para redactar las reglas de derivación crítica de forma clara y concisa.
- **Próximos pasos:** Actualizar `README.md` con las instrucciones de reproducción, crear `presentacion/README.md` y realizar la auditoría final de seguridad antes de la entrega.

### Sesión 6: Pruebas técnicas guiadas y validación de robustez 
- **Fecha:** 13.dic.2026
- **Participantes:** Aldana Caballero.
- **Propósito:** Ejecutar y documentar las comprobaciones técnicas obligatorias para validar la robustez del sistema ante escenarios de fallo, tal como exige la rúbrica.
- **Cambios realizados:** 
  - Ejecución de prueba de consulta vacía: validación exitosa sin consumo de API.
  - Ejecución de prueba de archivo de estado corrupto: el sistema se detuvo de forma segura (`sys.exit`) sin sobrescribir el archivo dañado, protegiendo la integridad de los datos.
  - Prueba controlada de fallo de conexión: se detuvo el contenedor de n8n (`docker compose stop`) para simular una caída del servicio.
- **Decisiones y motivos:** Se decidió documentar el fallo de conexión controlado como evidencia empírica de que el sistema de reintentos (`[RETRY]`) y la escritura atómica funcionan en condiciones reales, no solo teóricas.
- **Dificultades:** Ninguna. Las pruebas confirmaron que el diseño del `processor.py` es resiliente y cumple con los requisitos de tolerancia a fallos.
- **Uso de IA:** Ninguno en esta fase de ejecución y observación empírica.
- **Próximos pasos:** Finalizar la redacción del `README.md` con las instrucciones de reproducción y crear el archivo de presentación para la defensa.

### Sesión 7: Auditoría final de seguridad y organización del repositorio
- **Fecha:** 13.dic.2026
- **Participantes:** Aldana Caballero.
- **Propósito:** Verificar que el repositorio no contenga secretos ni datos sensibles antes de la entrega final, y organizar la estructura de archivos según lo requerido por la consigna.
- **Cambios realizados:** 
  - Ejecución de auditoría de seguridad con `git ls-files` y `grep` para detectar archivos sensibles.
  - Verificación de que `config.json`, `estado.json` y archivos con credenciales no están trackeados por Git.
  - Confirmación de que `workflow.json` no contiene la clave API real de Gemini (solo referencias al ID interno de n8n).
  - Reorganización de archivos: `bitacora.md` movido a `docs/bitacora.md` para cumplir con la estructura esperada.
- **Decisiones y motivos:** 
  - Se documenta la auditoría como evidencia de buenas prácticas de seguridad en el manejo de credenciales y datos sensibles.
  - Se mantiene la estructura de carpetas `docs/`, `inbox/`, `knowledge/` y `presentacion/` para cumplir con los archivos de entrega requeridos.
- **Dificultades:** Se detectó que `bitacora.md` estaba en la raíz en lugar de `docs/`, lo cual se corrigió con `git mv`.
- **Uso de IA:** Ninguno en esta fase de auditoría técnica.
- **Próximos pasos:** Commit final de entrega y preparación para la defensa oral.

### Sesión 8: Desarrollo de scripts auxiliares para pruebas y demostración
- **Fecha:** 17.dic.2026
- **Participantes:** Aldana Caballero.
- **Propósito:** Mejorar la experiencia de desarrollo, prueba y demostración del sistema, eliminando la necesidad de escribir comandos `curl` extensos manualmente y robusteciendo el manejo de timeouts de la API.
- **Cambios realizados:**
  - Creación de la carpeta `scripts/` con tres herramientas: `preguntar.sh` (consulta rápida), `consulta_interactiva.py` (modo conversacional) y `procesar_rapido.py` (procesamiento en lote).
  - Generación automática de `scripts/consultas_rapidas.json` con las 15 consultas reales del `inbox/`.
  - Aumento del timeout de las peticiones HTTP de 60 a 120 segundos en los scripts de Python para acomodar la latencia de la capa gratuita de la API de Gemini en entorno WSL/Docker.
  - Implementación de manejo de errores limpio (`try/except` específicos) para evitar tracebacks gigantes y permitir que el procesamiento en lote continúe ante fallos aislados.
  - Actualización del `README.md` con la documentación de uso de estos nuevos scripts.
- **Decisiones y motivos:** Se decidió crear estas herramientas para tener un control más fino durante la defensa oral, permitiendo demostrar tanto consultas puntuales como la robustez del procesamiento en lote. El aumento del timeout y el manejo limpio de errores son cruciales para que una falla momentánea de la API no arruine una demostración en vivo.
- **Dificultades:** La API gratuita de Gemini a veces excede los 60 segundos de respuesta en el entorno WSL, lo que generaba `Read timed out`. Se solucionó aumentando el timeout y capturando la excepción de forma específica para mostrar un mensaje amigable en lugar de un error crítico.
- **Uso de IA:** Se utilizó IA para generar el esqueleto de los scripts en Bash y Python, y para refinar la lógica de manejo de excepciones, asegurando que los mensajes de error fueran claros y útiles.
- **Próximos pasos:** Ejecución final de pruebas con los nuevos scripts, commit de los cambios y preparación final de la presentación para la defensa.