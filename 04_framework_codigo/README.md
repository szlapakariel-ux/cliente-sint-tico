# 🤖 Agente Tester Profesional

**Sistema de testing conversacional automatizado para szoluciones**

Ejecuta tests reales con personas sintéticas contra APIs en producción. Verifica no solo que el bot responda, sino que las acciones ocurran realmente.

---

## ⚡ Quick Start

```bash
# 1. Instalar
pip install -r requirements.txt

# 2. Setup (te pide tu clave de Anthropic)
python cli.py setup

# 3. Ejecutar test
python cli.py test --persona 001 --escenario secretaria_agendar_turno_simple

# 4. O ejecutar todas las personas en paralelo
python cli.py batch --all --escenario secretaria_agendar_turno_simple
```

**Duración esperada:**
- Test individual: 30-45 segundos
- Batch de 10 personas: ~90 segundos (paralelo)

---

## 📚 Documentación

| Documento | Propósito |
|-----------|-----------|
| **[QUICKSTART.md](QUICKSTART.md)** | Guía en 3 minutos (READ THIS FIRST) |
| **[AGENTE_TESTER_README.md](AGENTE_TESTER_README.md)** | Documentación técnica completa |
| **.env.example** | Template de variables de entorno |

---

## 🎯 Comandos Principales

### Test Individual (debugging)
```bash
python cli.py test --persona 001 --escenario secretaria_agendar_turno_simple
```

### Batch Paralelo (recomendado)
```bash
# 4 personas específicas
python cli.py batch --ids 001,002,003,004 --escenario secretaria_agendar_turno_simple

# Todas las 10 personas
python cli.py batch --all --escenario secretaria_agendar_turno_simple --max-concurrentes 4

# Guardar resultados
python cli.py batch --all --escenario secretaria_agendar_turno_simple --guardar-resumen resultados.json
```

### Batch Predefinido
```bash
python cli.py batch --file batch_produccion.json
```

### Listar Recursos
```bash
python cli.py list personas
python cli.py list escenarios
```

### Mantenimiento
```bash
python cli.py clean  # Limpiar reportes viejos
```

---

## 🏗️ Arquitectura

```
┌─ CLI (cli.py) ────────────────────┐
│                                    │
│  setup → Setup Interactivo         │
│  test  → Test Individual           │
│  batch → Orquestador Paralelo      │
│  list  → Listar personas/escenarios│
│  clean → Limpiar reportes          │
│                                    │
└──────────────────────────────────┬─┘
                                   │
                    ┌──────────────▼─────────────┐
                    │  test_orchestrator.py      │
                    │  (Executor paralelo)       │
                    └──────────────┬─────────────┘
                                   │
      ┌────────────┬───────────────┼───────────────┬──────────┐
      │            │               │               │          │
      ▼            ▼               ▼               ▼          ▼
    Test 1      Test 2          Test 3          Test 4    Test N
     (run_test.py × N)
      │
      ├─ Setup: crear usuario sintético
      ├─ Conversación: persona_agent_claude + whatsapp_client
      ├─ Verificación: agenda_verifier
      ├─ Reporte: reporter.py → 05_reportes_qa/
      └─ Teardown: eliminar usuario
```

---

## 📂 Estructura de Archivos

```
04_framework_codigo/
│
├─ 🚀 PUNTO DE ENTRADA
│  └─ cli.py                    ← Usar esto para todo
│
├─ 🔧 SETUP & CONFIGURACIÓN
│  ├─ setup_claude.py           ← Configura Anthropic
│  ├─ setup_agent_tester.py     ← Valida entorno
│  ├─ config.py                 ← Variables centralizadas
│  └─ .env                      ← Credenciales (no commitear)
│
├─ 🧪 MOTOR DE TESTING
│  ├─ run_test.py              ← Ejecuta un test individual
│  ├─ test_orchestrator.py     ← Ejecuta tests en paralelo
│  ├─ persona_agent_claude.py  ← Motor LLM (Claude)
│  ├─ whatsapp_client.py       ← Simula webhooks
│  ├─ agenda_verifier.py       ← Verifica acciones reales
│  ├─ auth.py                  ← Login/autenticación
│  └─ reporter.py              ← Genera reportes
│
├─ 📚 DOCUMENTACIÓN
│  ├─ README.md                ← Este archivo
│  ├─ QUICKSTART.md            ← Guía rápida
│  ├─ AGENTE_TESTER_README.md ← Doc completa
│  └─ .env.example             ← Template de variables
│
├─ 📊 EJEMPLOS
│  └─ batch_ejemplo.json       ← Batch de ejemplo
│
└─ 📁 DIRECTORIOS RELACIONADOS
   ├─ ../02_personas_sinteticas/     ← YAML de personas
   ├─ ../03_escenarios_de_test/      ← YAML de escenarios
   └─ ../05_reportes_qa/             ← Reportes generados
```

---

## 🤖 Tecnología

| Componente | Tecnología |
|-----------|-----------|
| **LLM** | Claude 3.5 Sonnet (Anthropic) |
| **Lenguaje** | Python 3.11+ |
| **Async** | AsyncIO, httpx |
| **CLI** | Rich (pretty output) |
| **Config** | python-dotenv, YAML |

---

## 🔑 Variables de Entorno

Configúrate en `.env`:

```ini
# API del servidor
BASE_URL=https://web-production-8f06.up.railway.app

# Credenciales admin
ADMIN_EMAIL=admin@test.szoluciones.com
ADMIN_PASSWORD=QA_szolo_2026!

# LLM Provider
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...  ← Obtén en https://console.anthropic.com/account/keys
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# (Opcional) OpenAI legacy
OPENAI_API_KEY=sk-proj-...

# Comportamiento
WEBHOOK_WAIT_SECONDS=3
```

---

## 📊 Personas Sintéticas (10)

```yaml
001 - Juan Carlos       (adulto mayor)
002 - Laura             (diseñadora impaciente)
003 - Martín            (ejecutivo power user)
004 - Roberto           (viajero negocios)
005 - Lucía             (turista indecisa)
006 - Antonio           (paciente crónico)
007 - Elena             (contadora bancaria)
008 - Facundo           (comprador impulsivo)
009 - Horacio           (cliente reclamador)
010 - Red Team Agent    (erratico)
```

Cada persona tiene:
- Personalidad definida (YAML)
- Reglas de comportamiento
- Contexto personal
- Metas explícitas

---

## 📊 Salida de Reportes

### Reporte Individual (Markdown)
```
05_reportes_qa/20260418_123456_ESC-001_001.md
```

Incluye:
- Metadatos (persona, escenario, timestamp)
- Transcripción conversacional
- Resultado de verificación
- Estado de agenda (ANTES/DESPUÉS)
- Conclusiones

### Resumen Batch (JSON)
```json
{
  "timestamp": "2026-04-18T12:34:56",
  "total_tests": 10,
  "exitosos": 9,
  "duracion_segundos": 92.5,
  "tests": [...]
}
```

---

## 🐛 Troubleshooting

| Problema | Solución |
|----------|----------|
| `ModuleNotFoundError: No module named 'anthropic'` | `pip install -r requirements.txt` |
| `ANTHROPIC_API_KEY not configured` | `python cli.py setup` → Opción 1 |
| `API no accessible` | Verifica BASE_URL en `.env` |
| Tests se cuelgan | Aumenta WEBHOOK_WAIT_SECONDS |

---

## 🚀 Casos de Uso

### Desarrollo
```bash
python cli.py test --persona 001 --escenario mi_escenario_nuevo
```

### Cobertura Rápida
```bash
python cli.py batch --ids 001,002,003 --escenario secretaria_agendar_turno_simple
```

### Ejecución Nocturna
```bash
python cli.py batch --all --escenario secretaria_agendar_turno_simple \
  --max-concurrentes 4 \
  --guardar-resumen noche_$(date +%Y%m%d_%H%M%S).json
```

### CI/CD
```bash
python cli.py batch --batch ci_batch.json --guardar-resumen ci_results.json
# Exit code: 0 = success, 1 = failure
```

---

## 📞 Ayuda

```bash
python cli.py --help
python cli.py setup --help
python cli.py test --help
python cli.py batch --help
python cli.py list --help
```

O lee la documentación:
- **QUICKSTART.md** — En 3 minutos
- **AGENTE_TESTER_README.md** — Documentación técnica

---

## 📝 Próximas Mejoras

- [ ] Dashboard web en tiempo real
- [ ] Alertas por Slack/Email
- [ ] Análisis de patrones de fallo
- [ ] Video replay de conversaciones
- [ ] Métricas de performance
- [ ] Soporte para múltiples escenarios en batch

---

**Versión:** 1.0  
**Última actualización:** 2026-04-18  
**Framework:** Claude 3.5 Sonnet | Python 3.11+ | AsyncIO  
**Status:** ✅ Listo para Producción
