# Guía de Presentación y Demostración

Este documento contiene el guion y los comandos para la defensa oral del proyecto.

## Estructura de la presentación
1. **Introducción:** Problema (evitar alucinaciones de IA) y solución (triaje fundamentado o derivado).
2. **Arquitectura:** Flujo Python → n8n → Gemini → Validación → Persistencia.
3. **Demostración 1:** Consulta resuelta con fuentes vs. consulta derivada a revisión humana.
4. **Demostración 2:** Fallo técnico (detener n8n) y recuperación automática (reintento).
5. **Decisiones y Conclusiones:** Validación de contrato, escritura atómica y mejora del prompt.

## Comandos para la demostración en vivo

### 1. Consulta resuelta con información respaldada
```bash
curl -X POST http://127.0.0.1:5678/webhook/consultas \
-H "Content-Type: application/json" \
-d '{"id": "demo1", "question": "¿Cuáles son los requisitos para Programación Inicial?"}'
```

### 2. Consulta derivada a revisión humana
```bash
curl -X POST http://127.0.0.1:5678/webhook/consultas \
-H "Content-Type: application/json" \
-d '{"id": "demo2", "question": "¿Puedo pagar los cursos en cuotas?"}'
```

### 3. Fallo técnico y recuperación
```bash
# Detener n8n
docker compose stop

# Ejecutar Python (registra error sin romperse)
python3 processor.py

# Reiniciar n8n
docker compose up -d --wait

# Volver a ejecutar (reintento automático)
python3 processor.py
```

## Enlaces a evidencias
- [Diseño](../docs/diseno.md)
- [Bitácora](../docs/bitacora.md)
- [Pruebas](../docs/pruebas.md)