# 🚀 QUICKSTART — Agente Tester

**Comienza en 3 minutos.**

---

## ⚡ Instalación

### 1. Dependencias
```bash
cd 04_framework_codigo
pip install -r requirements.txt
```

### 2. Setup Interactivo
```bash
python cli.py setup
```

Esto te guiará por:
- ✅ Configuración de Claude (Anthropic API key)
- ✅ Validación de credenciales
- ✅ Verificación de estructura

---

## 📝 Tu Primera Ejecución

### Test Individual (debugging)
```bash
python cli.py test --persona 001 --escenario secretaria_agendar_turno_simple
```

Verás:
1. Autenticación admin
2. Creación del usuario sintético
3. Conversación en vivo (persona ↔ bot)
4. Verificación de agenda
5. Reporte guardado en `05_reportes_qa/`

**Duración esperada:** 30-45 segundos

---

### Múltiples Tests (paralelo)
```bash
python cli.py batch --ids 001,002,003 --escenario secretaria_agendar_turno_simple
```

O todas las 10 personas:
```bash
python cli.py batch --all --escenario secretaria_agendar_turno_simple
```

**Duración esperada:** 4 personas en 90 segundos (con max_concurrentes=3)

---

## 📊 Ver Resultados

### Listar Personas
```bash
python cli.py list personas
```

### Listar Escenarios
```bash
python cli.py list escenarios
```

### Último Reporte
```bash
ls -t 05_reportes_qa/*.md | head -1 | xargs cat
```

---

## 🎯 Flujo Típico

```
┌─────────────────────────────────────┐
│ 1. python cli.py setup              │  ← Una sola vez
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│ 2. python cli.py test --persona ... │  ← Desarrollo/Debug
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│ 3. python cli.py batch --all        │  ← Cobertura completa
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│ 4. Ver reportes en                  │
│    05_reportes_qa/                  │
└─────────────────────────────────────┘
```

---

## 🔧 Troubleshooting

| Problema | Solución |
|----------|----------|
| `ANTHROPIC_API_KEY not configured` | `python cli.py setup` → Opción 1 |
| `API no accessible` | Verifica BASE_URL en `.env` |
| Test se cuelga | Aumenta WEBHOOK_WAIT_SECONDS en `.env` |
| Importación de módulos falla | `pip install -r requirements.txt` |

---

## 📚 Comandos Disponibles

```bash
python cli.py setup                              # Configuración inicial
python cli.py test --persona 001 --escenario X  # Test individual
python cli.py batch --ids 001,002 --escenario X # Batch específico
python cli.py batch --all --escenario X         # Todas las personas
python cli.py batch --file batch.json           # Batch predefinido
python cli.py list personas                     # Ver personas
python cli.py list escenarios                   # Ver escenarios
python cli.py clean                             # Limpiar reportes viejos
```

---

## 📂 Estructura de Archivos

```
04_framework_codigo/
├── cli.py                       ← PUNTO DE ENTRADA (usa esto)
├── setup_claude.py              ← Config de LLM
├── setup_agent_tester.py        ← Validación
├── run_test.py                  ← Test individual
├── test_orchestrator.py         ← Batch paralelo
├── persona_agent_claude.py      ← Motor LLM (Claude)
├── whatsapp_client.py           ← Simulador WhatsApp
├── agenda_verifier.py           ← Verificación
├── reporter.py                  ← Reportes
├── config.py                    ← Config centralizada
├── .env                         ← Variables de entorno
├── requirements.txt             ← Dependencias
├── QUICKSTART.md                ← Este archivo
├── AGENTE_TESTER_README.md      ← Documentación completa
│
├── dashboard/
│   ├── index.html               ← Dashboard web (experimental)
│   └── live_chat.json           ← Chat en vivo
│
├── batch_ejemplo.json           ← Ejemplo de batch
└── __pycache__/                 ← Python cache
```

---

## 🎓 Ejemplos Prácticos

### Desarrollo de Nueva Persona
```bash
# 1. Crear 11_nueva_persona.yaml en 02_personas_sinteticas/
# 2. Probar solo esa persona
python cli.py test --persona 11 --escenario secretaria_agendar_turno_simple

# 3. Cuando funcione, agregar a batch
python cli.py batch --ids 011,001,002 --escenario secretaria_agendar_turno_simple
```

### Desarrollo de Nuevo Escenario
```bash
# 1. Crear escenario_nuevo.yaml en 03_escenarios_de_test/
# 2. Testearlo con una persona simple
python cli.py test --persona 001 --escenario escenario_nuevo

# 3. Cuando funcione, cobertura completa
python cli.py batch --all --escenario escenario_nuevo --guardar-resumen resultados.json
```

### Pipeline de CI/CD
```bash
# Ejecutar y guardar resultados
python cli.py batch --all --escenario secretaria_agendar_turno_simple \
  --max-concurrentes 4 \
  --guardar-resumen ci_results_$(date +%Y%m%d_%H%M%S).json

# Exit code automático: 0 si todos pasan, 1 si hay fallos
```

---

## 🌟 Próximas Mejoras

En el roadmap:
- [ ] Dashboard web en tiempo real
- [ ] Alertas por Slack/Email
- [ ] Análisis de patrones de fallo
- [ ] Video replay de conversaciones
- [ ] Métricas de performance

---

## 📞 Necesitas Ayuda?

```bash
# Documentación completa
cat AGENTE_TESTER_README.md

# Validación del entorno
python setup_agent_tester.py

# Logs detallados
tail -f 05_reportes_qa/*.md
```

---

**¡Listo para empezar!**

```bash
python cli.py setup
```

Eso es todo. El sistema te guiará desde ahí. 🚀
