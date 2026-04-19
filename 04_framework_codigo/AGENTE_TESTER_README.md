# 🤖 Agente Tester Profesional — szoluciones

Sistema de testing conversacional automatizado que ejecuta tests con personas sintéticas contra APIs reales.

---

## 🚀 Instalación Rápida

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Setup y validación
python setup_agent_tester.py

# 3. Ejecutar un test
python run_test.py --persona 001 --escenario secretaria_agendar_turno_simple
```

---

## 📋 Modos de Ejecución

### Modo 1: Test Individual (para debugging)
```bash
python run_test.py --persona 001_juan_carlos_adulto_mayor --escenario secretaria_agendar_turno_simple
python run_test.py --persona 001 --escenario ESC-001  # También por ID
```

**Usar cuando:**
- Necesitas debugging de una persona específica
- Estás desarrollando un nuevo escenario
- Quieres ver los logs detallados en tiempo real

---

### Modo 2: Batch Paralelo (recomendado)
```bash
# Ejecutar múltiples personas contra un escenario
python test_orchestrator.py --personas 001,002,003,004 --escenario secretaria_agendar_turno_simple

# Ejecutar TODAS las personas
python test_orchestrator.py --todas-personas --escenario secretaria_agendar_turno_simple --max-concurrentes 4
```

**Opciones:**
- `--personas 001,002,003`: IDs separadas por coma
- `--todas-personas`: Ejecuta las 10 personas sintéticas
- `--max-concurrentes N`: Máximo de tests simultáneos (default: 3)
- `--guardar-resumen ruta.json`: Exporta resultados en JSON

**Usar cuando:**
- Necesitas cobertura rápida
- Haces cambios a la API
- Ejecutas en CI/CD

---

### Modo 3: Batch Predefinido
```bash
# Crear un batch personalizado
cat > batch_produccion.json <<EOF
{
  "nombre": "Test de Producción",
  "descripcion": "Ejecución nocturna completa",
  "tests": [
    {"persona": "001", "escenario": "secretaria_agendar_turno_simple"},
    {"persona": "002", "escenario": "secretaria_agendar_turno_simple"},
    {"persona": "001", "escenario": "otro_escenario"}
  ]
}
EOF

# Ejecutar el batch
python test_orchestrator.py --batch batch_produccion.json --guardar-resumen resumen.json
```

**Usar cuando:**
- Tienes suites de tests predefinidas
- Ejecutas tests programados
- Necesitas reproducibilidad

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│         Test Orchestrator (ejecutor paralelo)          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ Test 001 │  │ Test 002 │  │ Test 003 │ (paralelo) │
│  └──────┬───┘  └──────┬───┘  └──────┬───┘            │
│         │             │             │                 │
├─────────┴─────────────┴─────────────┴────────────────┤
│              run_test.py (executor)                  │
├──────────────────────────────────────────────────────┤
│                                                      │
│  1. Validación de config                           │
│  2. Carga de persona + escenario YAML              │
│  3. Setup (login, crear usuario sintético)         │
│  4. Captura estado inicial (agenda ANTES)          │
│  5. Loop conversacional:                           │
│     - persona_agent_claude.py (genera mensaje)     │
│     - whatsapp_client.py (envía a webhook)         │
│     - Espera respuesta del bot                     │
│  6. Verificación (agenda DESPUÉS)                  │
│  7. Reporter (genera markdown + JSON)              │
│  8. Teardown (limpia usuario sintético)            │
│                                                    │
└──────────────────────────────────────────────────────┘
```

---

## 🔧 Componentes

### `config.py`
- Variables de entorno centralizadas
- URLs, credenciales, rutas de directorios
- Soporte para OpenAI y Anthropic

### `persona_agent_claude.py` (NUEVO)
- Motor LLM que encarna personas sintéticas
- Usa Claude (Anthropic) para mejor fidelidad conversacional
- System prompt dinámico basado en YAML

### `test_orchestrator.py` (NUEVO)
- Ejecutor paralelo de tests
- Manejo de concurrencia con asyncio.Semaphore
- Resumen estadístico y exportación JSON
- Exit codes para CI/CD

### `run_test.py`
- Flujo principal de un test individual
- Setup/teardown, conversación, verificación
- Dashboard en vivo (JSON)

### `whatsapp_client.py`
- Simulador de webhooks de WhatsApp
- Generación de WAMIDs únicos
- Lectura de respuestas del bot

### `agenda_verifier.py`
- Verificación independiente de acciones en la agenda
- Consultas a /api/eventos
- Comparación ANTES vs DESPUÉS

### `reporter.py`
- Genera reportes markdown con evidencia
- Incluye: persona, escenario, conversación, resultado
- Timestamps y archivos guardados en `05_reportes_qa/`

---

## 📊 Personas Sintéticas Disponibles

| ID | Nombre | Arquetipo | Nivel Técnico |
|----|--------|-----------|---------------|
| 001 | Juan Carlos | Adulto Mayor | Bajo |
| 002 | Laura | Diseñadora Impaciente | Medio |
| 003 | Martín | Ejecutivo Power User | Alto |
| 004 | Roberto | Viajero Negocios | Medio |
| 005 | Lucía | Turista Indecisa | Bajo |
| 006 | Antonio | Paciente Crónico | Bajo |
| 007 | Elena | Contadora Bancaria | Alto |
| 008 | Facundo | Comprador Impulsivo | Bajo |
| 009 | Horacio | Cliente Reclamador | Bajo |
| 010 | Red Team Agent | Erratico | Experto |

---

## 📈 Ejemplos de Uso

### Quick Test (desarrollo)
```bash
python run_test.py --persona 001 --escenario secretaria_agendar_turno_simple
```

### Cobertura Rápida (4 personas)
```bash
python test_orchestrator.py --personas 001,002,003,004 --escenario secretaria_agendar_turno_simple
```

### Ejecución Nocturna Completa
```bash
python test_orchestrator.py --todas-personas --escenario secretaria_agendar_turno_simple \
  --max-concurrentes 4 \
  --guardar-resumen resumen_$(date +%Y%m%d_%H%M%S).json
```

### CI/CD Pipeline
```bash
python test_orchestrator.py --batch ci_batch.json --guardar-resumen ci_results.json
# Exit code automático: 0 si todos pasan, 1 si hay fallos
```

---

## 🔐 Variables de Entorno (.env)

```ini
# API Server
BASE_URL=https://secretaria.szoluciones.com

# Admin para setup/teardown
ADMIN_EMAIL=admin@test.szoluciones.com
ADMIN_PASSWORD=QA_szolo_2026!

# LLM Provider: anthropic | openai
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# OpenAI (fallback/legacy)
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4o

# Comportamiento
WEBHOOK_WAIT_SECONDS=3
```

---

## 📊 Formatos de Salida

### Reporte Individual (Markdown)
```
05_reportes_qa/20260418_123456_ESC-001_001.md
```

Incluye:
- Metadatos (persona, escenario, timestamp)
- Transcripción conversacional
- Resultado de verificación
- Cambios en agenda (ANTES/DESPUÉS)
- Conclusiones

### Resumen Batch (JSON)
```json
{
  "timestamp": "2026-04-18T12:34:56",
  "total_tests": 4,
  "exitosos": 3,
  "duracion_segundos": 45.2,
  "tests": [
    {
      "persona_id": "001",
      "escenario_id": "ESC-001",
      "resultado": "PASS",
      "exitoso": true
    }
  ]
}
```

---

## 🐛 Troubleshooting

### Error: "ANTHROPIC_API_KEY not configured"
```bash
python setup_agent_tester.py
# Ingresa tu clave en https://console.anthropic.com/account/keys
```

### Error: "API no accessible"
Verifica:
- `BASE_URL` correcto en `.env`
- Servidor está corriendo
- Firewall/proxy permite conexión

### Test se cuelga
- Aumenta `WEBHOOK_WAIT_SECONDS` en `.env`
- Verifica logs del servidor
- Comprueba que el bot responde

### Verificación falla pero el bot respondió
- Usa `agenda_verifier.py` con JWT de usuario
- Consulta `/api/eventos` directamente
- Revisa que usuario sintético tenga permisos

---

## 📚 Flujo Completo de un Test

1. **Setup**
   - Valida configuración
   - Login como admin
   - Crea usuario sintético con datos del YAML
   - Obtiene JWT del usuario

2. **Captura ANTES**
   - GET `/api/eventos` para 7 días
   - Guarda estado inicial

3. **Loop Conversacional** (hasta 6 turnos o [FIN])
   - Claude genera mensaje (respeta personalidad)
   - Envía POST `/webhook/whatsapp` con WAMIDs únicos
   - Espera 3s (configurable)
   - Lee respuesta GET `/admin/testing/conversacion/{whatsapp_id}`
   - Agrega al historial y repite

4. **Captura DESPUÉS**
   - GET `/api/eventos` nuevamente
   - Compara diferencias

5. **Verificación**
   - ¿El bot dijo que agendó? → ¿Existe en agenda?
   - ¿Dijo que canceló? → ¿No está más?
   - Determina PASS/FAIL/FAIL_CRITICO

6. **Reporte**
   - Markdown con evidencia
   - Timestamps y detalles
   - Dashboard JSON actualizado

7. **Teardown**
   - DELETE usuario sintético
   - Limpia state

---

## 🚀 Próximas Mejoras

- [ ] Métricas de performance por persona
- [ ] Dashboard web en tiempo real
- [ ] Integración con Slack/email para alertas
- [ ] Análisis de patrones de fallo
- [ ] Video replay de conversaciones
- [ ] A/B testing de diferentes flujos
- [ ] Soporte para múltiples escenarios en batch
- [ ] Cache de Claude para optimizar costos

---

## 📞 Soporte

Para problemas o mejoras:
- Revisa los logs en `05_reportes_qa/`
- Ejecuta `python setup_agent_tester.py` para diagnóstico
- Consulta `.env.example` para variables

---

**Versión:** 1.0  
**Última actualización:** 2026-04-18  
**Framework:** Python 3.11+ | Anthropic Claude 3.5 Sonnet | AsyncIO
