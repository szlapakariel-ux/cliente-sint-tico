# 🤖 Diálogos IA-to-IA Orgánicos

## ¿Qué es esto?

Un sistema que permite que **dos agentes IA conversenrealidad y de forma orgánica** (no guionada). Cada agente:
- Lee la respuesta **REAL** del otro agente
- Genera su siguiente mensaje basándose en eso
- No usa scripts predefinidos

### Ejemplo: Laura ↔ Secretaria

```
┌─────────────────────────────────────────────────────┐
│ Laura (Diseñadora, impaciente)                      │
│ "Agendame algo para el martes a la tarde, ¿va?" 🏃 │
│                  ↓ lee                              │
│              ↓ responde                             │
│ ┌───────────────────────────────────────────────┐   │
│ │ Secretaria Virtual                            │   │
│ │ "Claro! ¿A qué hora en la tarde te va bien?  │   │
│ │  (14:30, 15:00, 16:00)?" 📅                  │   │
│ └───────────────────────────────────────────────┘   │
│                  ↑ lee                              │
│              ↑ responde                             │
│ "A las 15:00 perfecto. ¿Es confirmado?" ✅          │
└─────────────────────────────────────────────────────┘
```

## Archivos nuevos

| Archivo | Propósito |
|---------|-----------|
| `dialogue_agent.py` | Clase `DialogueAgent` + system prompts |
| `run_dialogue.py` | Orquestador principal |
| `demo_dialogue.py` | Demostración simple |

## Uso rápido

### 1. Demostración simple

```bash
python demo_dialogue.py
```

Ver a Laura agendando un turno con la Secretaria en diálogo orgánico.

### 2. Dos personas sintéticas (IA-to-IA)

```bash
python run_dialogue.py --persona1 002 --persona2 003
```

Laura (002) conversa con Martín (003).

### 3. Una persona + Secretaria

```bash
python run_dialogue.py --persona1 002 --persona2 secretaria --max-turnos 10
```

### 4. Con más verbosity

```bash
python run_dialogue.py --persona1 002 --persona2 secretaria --verbose
```

## Cómo funciona

### Arquitectura del flujo

```
┌──────────────────────────────────────────────────────────┐
│ Turno N                                                  │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  1. Agent1.generar_mensaje(                             │
│       historial_acumulado,                              │
│       ultima_respuesta_agent2  ← REAL, no simulada!    │
│     )                                                   │
│                                                          │
│  2. Mensaje de Agent1 + Historial → Claude API         │
│     Claude lee TODO el contexto y genera respuesta     │
│                                                          │
│  3. Agent2.generar_mensaje(                             │
│       historial_acumulado,                              │
│       ultima_respuesta_agent1  ← REAL, no simulada!    │
│     )                                                   │
│                                                          │
│  4. Mensaje de Agent2 + Historial → Claude API         │
│     Claude lee TODO el contexto y genera respuesta     │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

## Diferencia: Guionado vs. Orgánico

### ❌ Diálogo guionado (ANTES)
```python
# Script predefinido
turno_1 = "El martes a la tarde"
turno_2 = "¿A qué hora específico?"
turno_3 = "A las 15:00"  # ← FIJO, sin importar qué respondió el bot
```

### ✅ Diálogo orgánico (AHORA)
```python
# Claude LEE la respuesta real y adapta su siguiente mensaje
respuesta_bot = "¿A qué hora en la tarde?"
proximo_mensaje = await agent.generar_mensaje(
    historial,
    respuesta_bot  # ← REAL, generada por Claude, no un script
)
# Resultado: "A las 15:00" O "Depende, ¿qué horarios tenés?"
# según lo que el bot realmente preguntó
```

## Personalización

### Cambiar la Secretaria

Edita `dialogue_agent.py`, función `crear_system_prompt_secretaria()`:

```python
def crear_system_prompt_secretaria() -> str:
    """Personaliza la personalidad de la secretaria."""
    return """Sos la Secretaria de [TU EMPRESA]...
    # Personalidad: amable, eficiente, etc.
    """
```

### Cambiar el rol de una Persona

En `run_dialogue.py`:

```python
rol_persona1 = "Querés agendar un turno médico urgente"
prompt1 = dialogue_agent.crear_system_prompt_persona(persona1, rol_persona1)
```

## Validación

Antes de ejecutar, asegúrate de:

✅ `ANTHROPIC_API_KEY` en `.env`
✅ Personas cargadas en `02_personas_sinteticas/`
✅ `claude-3-5-sonnet-20241022` o similar disponible

## Resultados

El sistema genera:

1. **Salida en consola**: Diálogo en tiempo real
2. **Diccionario de resultado**:
   ```python
   {
       "exitoso": True,
       "agente1": "Laura",
       "agente2": "Secretaria Virtual",
       "turnos": 5,
       "finalizado": True,
       "mensajes": [
           {"agente": "Laura", "mensaje": "..."},
           {"agente": "Secretaria Virtual", "mensaje": "..."},
           ...
       ]
   }
   ```

## Próximos pasos

- [ ] Guardar diálogos en JSON/Markdown
- [ ] Análisis de "éxito" del diálogo
- [ ] Metrics: duración, claridad, satisfacción
- [ ] WebUI para visualizar diálogos en tiempo real
- [ ] Integración con `/testing-bot-psicologa` skill
