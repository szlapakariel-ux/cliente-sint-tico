# 🎯 Proyecto: Clientes Sintéticos — szoluciones

## Visión General

Desarrollar un **framework profesional de testing conversacional** basado en personas sintéticas hiper-realistas, capaz de simular interacciones de WhatsApp contra las APIs reales de los productos de szoluciones, evaluando automáticamente si el sistema responde correctamente ante cada perfil de usuario.

---

## 🧭 Objetivo Principal

Crear un sistema que genere, gestione y ejecute **agentes de usuario sintéticos** con identidades completas, reglas de comportamiento y metas definidas, que interactúen de forma autónoma con los proyectos de szoluciones a través de sus canales reales (WhatsApp / API), y validen automáticamente las respuestas contra un criterio de éxito predefinido.

---

## 📦 Proyectos a Testear (por orden de prioridad)

### 1. Secretaria Virtual (WhatsApp)
- **Canal**: Simulación de conversación WhatsApp → API real de Secretaria Virtual
- **Objetivo del test**: Verificar que el sistema interpreta correctamente las solicitudes de cada tipo de personalidad, agenda citas, responde con coherencia y maneja casos límite
- **URL referencia**: https://secretaria.szoluciones.com

### 2. Sistema de Psicólogas + Pacientes
- **Canal**: Por definir
- **Objetivo del test**: Testear flujos de asignación de turnos, gestión de pacientes, acceso por rol (psicóloga vs. paciente)
- **Shared personas**: Algunos pacientes sintéticos serán compartidos entre este proyecto y la secretaria virtual

---

## 👤 Estructura de una Persona Sintética

Cada persona tiene los siguientes atributos:

```yaml
id: "agente_003"
nombre: "Martín Ferreyra"
edad: 29
ocupacion: "Ingeniero de software freelance"
arquetipo: "Técnico Exigente"
tecnica_aplicada: "Emulación de Comportamiento Errático/Técnico"
proposito: "Medir límites y robustez técnica del sistema"

perfil_psicologico:
  personalidad: "Lógico, calculador, intolerante a la ineficiencia"
  nivel_tecnico: "experto"
  tolerancia_errores: "nula"

behavioral_fidelity:
  tono: "extremadamente formal, técnico y conciso"
  reglas:
    - "Va directo al punto, sin saludos innecesarios"
    - "Señala errores inmediatamente si ocurren"
    - "Usa formato de 24hs y fechas ISO (YYYY-MM-DD)"

memoria_consistente:
  contexto_personal:
    - "Trabaja con clientes en Europa (CET) y USA (EST)"
    - "Maneja múltiples zonas horarias"

metas_explicitas:
  - "Programar videollamada recurrente los miércoles con cliente en Madrid (CET)"
  - "Agendar compra de boletos de tren y reserva de hotel para viaje a fin de mes"
```

---

## ⚙️ Arquitectura del Sistema

```
[Generador de Personas]
        ↓
[Motor de Conversación] ← Personalidad + Reglas + Metas
        ↓
[Simulador WhatsApp / API Client]
        ↓
[API Real del Proyecto szoluciones]
        ↓
[Evaluador de Respuesta Conversacional]  ← ¿Respondió correctamente?
        ↓
[Verificador de Efectos Reales]          ← ¿Realmente lo hizo en la agenda?
        |                                    (API de lectura)
        ↓                                    https://secretaria.szoluciones.com
[Comparador Esperado vs. Real]
        ↓
[Reporte de QA con evidencia]
```

### 🔍 Capa de Verificación Real (crítica)

No es suficiente que la Secretaria Virtual **diga** que agendó un turno. El framework debe **confirmar independientemente** que la acción ocurrió en el sistema real:

| Acción declarada por el bot | Verificación real |
|-----------------------------|-------------------|
| "Te agendé para el martes" | Consultar agenda → buscar el turno creado |
| "Cancelé tu turno" | Consultar agenda → confirmar que no existe |
| "Te reprogramé al jueves" | Confirmar turno nuevo + ausencia del anterior |
| "No hay turnos disponibles" | Verificar que efectivamente no había slots |

---

## ✅ Criterios de Éxito del Framework

1. **Fidelidad**: El agente mantiene su personalidad consistentemente durante toda la conversación
2. **Cobertura**: Se prueban todos los flujos críticos del sistema
3. **Evaluación conversacional**: El sistema determina si la *respuesta del bot* fue correcta (tono, datos, coherencia)
4. **Verificación real**: El sistema confirma que lo que el bot *dijo que hizo* **realmente ocurrió** en la agenda
5. **Reportes con evidencia**: Cada test incluye captura del estado de la agenda antes y después
6. **Reutilización**: Las personas pueden testearse contra múltiples proyectos sin redefinirlas
7. **Detección de mentiras del sistema**: Si el bot dice "agendé" pero no hay nada en la agenda → falla crítica registrada

---

## 📋 Tipos de Personas Planificadas

| Categoría | Ejemplos | Técnica |
|-----------|----------|---------|
| Usuario estándar | María, 45 años, ama de casa | Flujo feliz |
| Usuario técnico exigente | Martín, 29, ingeniero | Emulación errática/técnica |
| Usuario confuso | Roberto, 67, jubilado | Ambigüedad y reformulaciones |
| Usuario impaciente | Sofía, 33, ejecutiva | Presión y cortocircuitos |
| Psicóloga (rol profesional) | Dra. Valentina | Gestión de agenda profesional |
| Paciente psicología | Carlos, 28 | Flujo de turno + seguimiento |

---

## 📅 Estado del Proyecto

- [x] Definición de objetivos
- [x] Documentación técnica del sistema relevada
- [ ] Diseño y creación de personas sintéticas
- [ ] Implementación del framework de código
- [ ] Integración con API de Secretaria Virtual
- [ ] Evaluador automático de respuestas
- [ ] Sistema de reportes
- [ ] Testeo del sistema de Psicólogas
