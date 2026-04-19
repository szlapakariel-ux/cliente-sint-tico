# 🚀 Quick Start — Diálogos IA-to-IA

## Qué acabamos de crear

**Sistema de diálogos orgánicos entre agentes IA.** Dos IAs conversan sin guiones.

```
Laura (IA #1)
    ↓ "Agendame turno para el martes a la tarde"
    ↓ ESPERA respuesta real del otro agente
Secretaria (IA #2)
    ↓ "¿A qué hora específico en la tarde?"
    ↓ ESPERA respuesta real del otro agente
Laura (Lee respuesta REAL)
    ↓ "A las 15:00, porfa" ← Genera basándose en lo que Secretaria preguntó
```

## Paso 1: Verificar configuración

Asegúrate de tener en `04_framework_codigo/.env`:

```bash
ANTHROPIC_API_KEY=sk-ant-xxxxx  # Tu API key de Anthropic
CLAUDE_MODEL=claude-3-5-sonnet-20241022
```

## Paso 2: Ejecutar la demostración

```bash
cd 04_framework_codigo
python demo_dialogue.py
```

Verás a Laura agendando un turno con la Secretaria en tiempo real.

## Paso 3: Pruebas manuales

### Parámetros disponibles

```bash
# Persona1 (Laura) + Secretaria default
python run_dialogue.py --persona1 002

# Persona1 (Laura) + Persona2 (Martín)  
python run_dialogue.py --persona1 002 --persona2 003

# Con 10 turnos máximo
python run_dialogue.py --persona1 002 --max-turnos 10

# Con verbose
python run_dialogue.py --persona1 002 --verbose
```

## Personas disponibles

| ID | Nombre | Arquetipo |
|----|--------|-----------|
| 001 | Juan Carlos | Adulto Mayor |
| 002 | Laura | Diseñadora Impaciente |
| 003 | Martín | Ejecutivo Power User |
| 004 | Roberto | Viajero de Negocios |
| 005 | Lucía | Turista Indecisa |
| 006 | Antonio | Paciente Crónico |
| 007 | Elena | Contadora Bancaria |
| 008 | Facundo | Comprador Impulsivo |
| 009 | Horacio | Cliente Reclamador |

## Ejemplos interesantes

### Ejecutivo hablando con Secretaria
```bash
python run_dialogue.py --persona1 003 --persona2 secretaria --max-turnos 6
```
Martín (impaciente, directo) interactúa con la Secretaria.

### Persona mayor agendando
```bash
python run_dialogue.py --persona1 001 --persona2 secretaria
```
Juan Carlos (paciente) interactúa con la Secretaria.

### Dos personas interactuando
```bash
python run_dialogue.py --persona1 001 --persona2 002
```
Juan Carlos (adulto mayor) conversa con Laura (joven impaciente).

## Archivos nuevos creados

```
04_framework_codigo/
├── dialogue_agent.py          ← Clase DialogueAgent
├── run_dialogue.py            ← Orquestador principal
├── demo_dialogue.py           ← Demostración simple
└── DIALOGUE_README.md         ← Documentación detallada

QUICK_START_DIALOGUE.md        ← Estás acá 👈
```

## Cómo funciona internamente

Cada turno:

1. **Agent1 genera** un mensaje leyendo:
   - Su system prompt (personalidad)
   - El historial acumulado
   - La respuesta REAL que acaba de generar Agent2

2. **Agent2 genera** un mensaje leyendo:
   - Su system prompt (personalidad)  
   - El historial acumulado
   - La respuesta REAL que acaba de generar Agent1

3. Ambos **adaptan su siguiente mensaje** basándose en lo que el otro realmente dijo, no en un script.

## Diferencia clave: ORGÁNICO vs. GUIONADO

### ❌ Antes (Guionado)
```
Laura: "Necesito agendar"
Script: ├→ "Respuesta del bot: ..."
        ├→ Laura: "Martes a la tarde"  ← Siempre igual, sin importar qué dijo bot
        └→ Script: ├→ "Respuesta del bot: ..."
                   └→ Laura: "A las 15:00"  ← Predefinido
```

### ✅ Ahora (Orgánico)
```
Laura: "Necesito agendar"
    ↓ Lee respuesta REAL de Secretaria
Secretaria: "¿Qué tipo de turno?"
    ↓ Laura genera NUEVO mensaje basándose en esa pregunta específica
Laura: "Médico, urgente"  ← Adaptado a lo que Secretaria preguntó
    ↓ Lee respuesta REAL
Secretaria: "¿Cuál es tu disponibilidad?"
    ↓ Laura genera NUEVO mensaje basándose en ESA pregunta
Laura: "Mañana entre 14 y 16"  ← Adaptado nuevamente
```

## Siguientes pasos

- Usar los diálogos para testing del bot
- Guardar diálogos en JSON para análisis
- Crear métricas de "éxito" del diálogo
- Integrar con WebUI para visualizar

## ¿Preguntas?

Lee `DIALOGUE_README.md` para más detalles técnicos.
