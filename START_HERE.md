# 🎯 START HERE — Diálogos IA-to-IA Orgánicos

## ¿Qué acaba de pasar?

Implementé un sistema que permite que **dos agentes IA conversen sin guiones**, de forma **completamente orgánica y real**:

```
Laura (IA)  ←→  Secretaria (IA)

"¡Agendame para mañana!"
         ↓ Lee respuesta REAL
"¿A qué hora te va bien?"
         ↓ Lee respuesta REAL, NO script
"A las 15:00" ← Generado en tiempo real, no predefinido
```

## 🚀 Inicio rápido (30 segundos)

### Paso 1: Ir a la carpeta
```bash
cd C:\Users\szlap\OneDrive\Desktop\Clientes\ sinteticos\04_framework_codigo
```

### Paso 2: Ejecutar demo
```bash
python demo_dialogue.py
```

**Fin.** Verás a Laura agendando un turno con la Secretaria Virtual en tiempo real.

---

## 📋 Checklist de configuración

- [ ] **ANTHROPIC_API_KEY en `.env`**
  ```bash
  # En 04_framework_codigo/.env
  ANTHROPIC_API_KEY=sk-ant-xxxxx  # Tu API key
  CLAUDE_MODEL=claude-3-5-sonnet-20241022
  ```
  
- [ ] **Archivos nuevos creados**
  ```
  ✅ dialogue_agent.py (módulo de agentes)
  ✅ run_dialogue.py (orquestador)
  ✅ demo_dialogue.py (demo)
  ✅ DIALOGUE_README.md (docs)
  ✅ ARCHITECTURE.md (arquitectura)
  ✅ QUICK_START_DIALOGUE.md (quick start)
  ✅ START_HERE.md (estás acá 👈)
  ```

---

## 🎬 Ejemplos de uso

### 1️⃣ Demo simple (Laura + Secretaria)
```bash
python demo_dialogue.py
```
**Resultado:** Diálogo natural entre Laura (diseñadora impaciente) y Secretaria.

### 2️⃣ Persona 1 + Secretaria (customizable)
```bash
# Laura agendando
python run_dialogue.py --persona1 002

# Juan Carlos (adulto mayor) agendando
python run_dialogue.py --persona1 001 --max-turnos 6

# Martín (ejecutivo) agendando
python run_dialogue.py --persona1 003 --verbose
```

### 3️⃣ Dos personas hablando
```bash
# Juan Carlos (adulto mayor) y Laura (joven impaciente)
python run_dialogue.py --persona1 001 --persona2 002

# Martín (ejecutivo) y Lucía (turista indecisa)
python run_dialogue.py --persona1 003 --persona2 005
```

### 4️⃣ Con parámetros avanzados
```bash
# 10 turnos máximo
python run_dialogue.py --persona1 002 --max-turnos 10

# Con verbose (más detalles)
python run_dialogue.py --persona1 002 --verbose

# Combinado
python run_dialogue.py --persona1 001 --persona2 003 --max-turnos 12 --verbose
```

---

## 🔍 Qué ver en la salida

```
[cyan]💬 Iniciando diálogo...

── Turno 1 ──
👤 [bold cyan]Laura:[/bold cyan] Agendame algo para el martes a la tarde 🏃
🤖 [bold blue]Secretaria Virtual:[/bold blue] ¿A qué hora en la tarde te va bien? (14:30, 15:00, 16:00) 📅
```

**Cada mensaje es REAL y generado por Claude**, no un script.

---

## 📁 Personas disponibles

| ID | Nombre | Perfil |
|----|----|--------|
| **001** | Juan Carlos | 68 años, jubilado, paciente |
| **002** | Laura | 34 años, diseñadora, impaciente |
| **003** | Martín | Ejecutivo, power user, directo |
| **004** | Roberto | Viajero, negocios, flexible |
| **005** | Lucía | Turista, indecisa, detallista |
| **006** | Antonio | Paciente crónico, preocupado |
| **007** | Elena | Contadora, metódica, profesional |
| **008** | Facundo | Comprador impulsivo, ansioso |
| **009** | Horacio | Cliente reclamador, exigente |

---

## 🎓 Conceptos clave

### ✅ ORGÁNICO (lo que tenemos ahora)
```
Laura genera → Secretaria LEE y genera → Laura LEE y genera...
Cada respuesta se adapta a lo que el otro REALMENTE dijo
```

### ❌ GUIONADO (lo que evitamos)
```
Laura: "Turno para mañana"
Script: Respuesta fija #1
Laura: "A las 15:00"  ← Predefinido, sin importar lo que respondió el bot
```

---

## 📚 Documentación

Según necesites:

| Archivo | Para |
|---------|------|
| **QUICK_START_DIALOGUE.md** | Más ejemplos y uso rápido |
| **DIALOGUE_README.md** | Detalles técnicos y personalización |
| **ARCHITECTURE.md** | Cómo funciona internamente |

---

## 🔧 Troubleshooting

### ❌ "Falta ANTHROPIC_API_KEY"
**Solución:** Agrega a `04_framework_codigo/.env`:
```bash
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

### ❌ "No se encontró '999'"
**Solución:** Usa un ID válido (001-009 o "secretaria"):
```bash
python run_dialogue.py --persona1 002
```

### ❌ "Error conectando con Claude API"
**Solución:** Verifica que tu API key sea válida:
```bash
echo $ANTHROPIC_API_KEY  # Linux/Mac
echo %ANTHROPIC_API_KEY%  # Windows
```

---

## 🎯 Próximos pasos

Después de probar:

1. **Ejecuta diferentes combinaciones** de personas
2. **Lee ARCHITECTURE.md** para entender el flujo
3. **Personaliza system prompts** en `dialogue_agent.py`
4. **Integra con tu testing framework** (skills de psicologa, etc.)

---

## 💡 Ejemplo: ¿Qué hace diferente?

### Antes (guionado)
```python
turno_1 = {"laura": "¿Agendo?", "bot": "¿Cuándo?"}
turno_2 = {"laura": "Martes", "bot": "¿Hora?"} # Siempre igual
turno_3 = {"laura": "15:00", "bot": "Confirmado"}  # Siempre igual
```

### Ahora (orgánico)
```python
# Turno 1: Laura genera  
laura_msg = await agent1.generar_mensaje([], None)
# Output: "Agendame para el martes a la tarde"

# Turno 1: Secretaria lee y adapta
secretaria_msg = await agent2.generar_mensaje([], laura_msg)
# Output: "¿A qué hora específicamente?"

# Turno 2: Laura LEE la pregunta específica y responde
laura_msg = await agent1.generar_mensaje(historial, secretaria_msg)
# Output: "A las 15:00" o "Depende, ¿qué horarios tienes?"
# ← Depende de lo que Secretaria preguntó, NO es predefinido
```

---

## ✨ Resumen

**Creaste un sistema donde:**
- ✅ Dos IAs conversan sin guiones
- ✅ Cada mensaje es real, no simulado
- ✅ Se adaptan dinámicamente al contexto
- ✅ Variabilidad real en cada ejecución
- ✅ Perfecto para testing y evaluación

**Comandos:**
```bash
# Demo simple (recomendado primero)
python demo_dialogue.py

# Con parámetros
python run_dialogue.py --persona1 002 --persona2 secretaria
```

**¿Listo para probar?**
```bash
cd 04_framework_codigo
python demo_dialogue.py
```

---

## 📞 Soporte

- **Código:** `04_framework_codigo/dialogue_agent.py`, `run_dialogue.py`
- **Docs:** `DIALOGUE_README.md`, `ARCHITECTURE.md`, `QUICK_START_DIALOGUE.md`
- **Config:** `04_framework_codigo/.env`

**¡Listo! 🚀**
