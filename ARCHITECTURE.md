# 🏗️ Arquitectura: Diálogos IA-to-IA Orgánicos

## Flujo General

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ USUARIO EJECUTA: python run_dialogue.py --persona1 002   ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                            ↓
┌─────────────────────────────────────────────────────────┐
│ run_dialogue.py: ejecutar_dialogo()                     │
│ ├─ Validar config (ANTHROPIC_API_KEY)                  │
│ ├─ Cargar YAML: Persona1 (Laura)                       │
│ ├─ Cargar YAML: Persona2 (Secretaria) o persona YAML   │
│ └─ Crear instancias de DialogueAgent                   │
└─────────────────────────────────────────────────────────┘
                            ↓
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                   TURNO 1, 2, 3, ...                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                            ↓
┌─────────────────────────────────────────────────────────┐
│ AGENT1.generar_mensaje(historial, respuesta_agent2)    │
│                                                         │
│ Input:                                                  │
│   • System prompt (personalidad de Laura)              │
│   • Historial completo [Agent1, Agent2, Agent1, ...]   │
│   • Respuesta REAL que Agent2 acaba de generar        │
│                                                         │
│ Proceso:                                                │
│   → Claude API recibe TODO el contexto                 │
│   → Genera mensaje adaptándose a lo que Agent2 dijo   │
│   → No usa script, es respuesta orgánica              │
│                                                         │
│ Output: "Agendame para el martes a la tarde"          │
└─────────────────────────────────────────────────────────┘
                            ↓
        Mostrar en consola: 👤 Laura: "..."
                            ↓
┌─────────────────────────────────────────────────────────┐
│ AGENT2.generar_mensaje(historial, respuesta_agent1)    │
│                                                         │
│ Input:                                                  │
│   • System prompt (personalidad de Secretaria)         │
│   • Historial completo [Agent1, Agent2, Agent1, ...]   │
│   • Respuesta REAL que Agent1 acaba de generar        │
│                                                         │
│ Proceso:                                                │
│   → Claude API recibe TODO el contexto                 │
│   → Genera mensaje adaptándose a lo que Agent1 dijo   │
│   → Respuesta profesional, natural                    │
│                                                         │
│ Output: "¿A qué hora específicamente?"                 │
└─────────────────────────────────────────────────────────┘
                            ↓
        Mostrar en consola: 🤖 Secretaria: "..."
                            ↓
        ¿Alcanzó max_turnos o [FIN]?
        ├─ NO: Volver a TURNO (N+1)
        └─ SÍ: Mostrar resumen y salir
```

## Componentes principales

### 1. `dialogue_agent.py`

```python
class DialogueAgent:
    """Representa un agente en el diálogo."""
    
    def __init__(self, nombre, system_prompt):
        # Define quién es (Laura, Secretaria, etc.)
        
    async def generar_mensaje(historial, respuesta_otro):
        # Lee el historial + respuesta del otro
        # Llama a Claude API
        # Retorna mensaje REAL, no guionado
```

**System Prompts:**
- `crear_system_prompt_persona()`: Para personas sintéticas (Laura, Martín, etc.)
- `crear_system_prompt_secretaria()`: Para la Secretaria Virtual default

### 2. `run_dialogue.py`

```python
async def ejecutar_dialogo(persona1_id, persona2_id, max_turnos):
    """Orquesta el diálogo entre dos agentes."""
    
    # 1. Validar config
    # 2. Cargar YAMLs
    # 3. Crear DialogueAgent para cada uno
    # 4. Loop de turnos:
    #    - Agent1 genera mensaje
    #    - Agent2 genera mensaje
    #    - Mostrar en consola
    # 5. Mostrar resumen
```

### 3. `demo_dialogue.py`

Script simple que ejecuta `run_dialogue.py` con valores por defecto.

## Estructura de datos

### Historial de cada agente

```python
historial_agent1 = [
    {"role": "assistant", "content": "Agendame turno para el martes"},
    # (El mensaje de Agent2 NO va aquí como "user", 
    #  se pasa como parámetro separado a generar_mensaje)
]
```

### Mensaje del diálogo

```python
mensaje_diálogo = {
    "agente": "Laura",
    "mensaje": "Agendame para el martes a la tarde"
}
```

### Resultado final

```python
{
    "exitoso": True,
    "agente1": "Laura",
    "agente2": "Secretaria Virtual", 
    "turnos": 5,
    "finalizado": True,  # Si alguien escribió [FIN]
    "mensajes": [
        {"agente": "Laura", "mensaje": "..."},
        {"agente": "Secretaria", "mensaje": "..."},
        ...
    ],
    "timestamp": "2026-04-18T14:32:00"
}
```

## Diferencia: Persona vs. Secretaria

### Persona Sintética (YAML-driven)
```yaml
nombre: "Laura"
edad: 34
ocupacion: "Diseñadora Freelance"
perfil_psicologico:
  personalidad: "Impaciente, creativa, multitasking"
behavioral_fidelity:
  tono: "Coloquial, rápido, informal"
  reglas:
    - "Usa lenguaje coloquial"
    - "No tolera más de 2 pasos"
```

→ System prompt construido dinámicamente desde YAML

### Secretaria Virtual (Hardcoded)
```python
def crear_system_prompt_secretaria():
    return """Sos la Secretaria Virtual...
    Profesional, cordial, resuelves problemas rápido"""
```

→ System prompt fijo, pero editable en código

## Variables de entorno necesarias

```bash
# .env en 04_framework_codigo/
ANTHROPIC_API_KEY=sk-ant-xxxxx
CLAUDE_MODEL=claude-3-5-sonnet-20241022
```

## Comandos de ejecución

```bash
# Demo simple (Laura + Secretaria)
python demo_dialogue.py

# Persona1 + Secretaria con parámetros
python run_dialogue.py --persona1 002 --max-turnos 8 --verbose

# Dos personas
python run_dialogue.py --persona1 001 --persona2 003

# Persona2 diferente
python run_dialogue.py --persona1 002 --persona2 006
```

## Ventajas del sistema

| Aspecto | Antes (Guionado) | Ahora (Orgánico) |
|---------|------------------|------------------|
| **Flexibilidad** | Cada respuesta es predefinida | Cada respuesta se adapta |
| **Realismo** | Conversación mecánica | Conversación natural |
| **Variabilidad** | Siempre igual | Diferente cada ejecución |
| **Testing** | Limitado (sigue script) | Pruebas reales |
| **Debugging** | Fácil (script conocido) | Requiere revisar logs |

## Próximas optimizaciones

1. **Guardar diálogos**: JSON/Markdown para análisis
2. **Métricas**: Duración, turnos, satisfacción
3. **Evaluación**: ¿Llegó al objetivo? ¿Fue natural?
4. **Paralelización**: Múltiples diálogos simultáneos
5. **Integración**: Con `/testing-bot-psicologa` skill

## Error handling

```python
# Si falla ANTHROPIC_API_KEY
❌ Falta ANTHROPIC_API_KEY en .env

# Si no encuentra persona
❌ No se encontró '999' en PERSONAS_DIR

# Si Claude API falla
❌ Error generando mensaje de Laura: [error details]
```
