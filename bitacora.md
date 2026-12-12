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