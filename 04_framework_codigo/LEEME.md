# 📁 Carpeta: 04_framework_codigo

En esta carpeta vive **todo el código Python** que ejecuta los tests automáticos.

## Estructura del código (a implementar)

```
04_framework_codigo/
├── config.py                  ← URL base, credenciales admin, timeouts
├── setup_usuario.py           ← crea/elimina usuarios sintéticos via /admin/usuarios
├── whatsapp_client.py         ← envía mensajes al webhook POST /webhook/whatsapp
├── persona_agent.py           ← LLM (Claude) que encarna la personalidad y genera mensajes
├── agenda_verifier.py         ← consulta GET /agenda/eventos para verificar resultados
├── evaluator.py               ← compara resultado real vs. esperado del escenario
├── reporter.py                ← genera el reporte de QA en /05_reportes_qa
└── run_test.py                ← punto de entrada principal
```

## Cómo ejecutar un test (diseño previsto)

```bash
# Un test específico:
python run_test.py --persona 002_martin_ferreyra --escenario secretaria_agendar_turno_simple

# Todos los tests de una persona:
python run_test.py --persona 002_martin_ferreyra --todos

# Todos los tests de un escenario con todas las personas:
python run_test.py --escenario secretaria_agendar_turno_simple --todas-las-personas
```

## Estado

- [ ] En construcción — pendiente URL base de Railway
