# 📁 Carpeta: 03_escenarios_de_test

En esta carpeta vive **cada escenario de prueba** como un archivo YAML independiente.

Un escenario define:
- Qué quiere lograr el usuario
- Los mensajes que enviará (guía para el LLM)
- Qué se espera que haya ocurrido en la agenda al finalizar

## Convención de nombres

```
{proyecto}_{accion}_{variante}.yaml

Ejemplos:
  secretaria_agendar_turno_simple.yaml
  secretaria_agendar_turno_zona_horaria.yaml
  secretaria_cancelar_turno.yaml
  secretaria_reprogramar_turno.yaml
  secretaria_consultar_disponibilidad.yaml
  psicologa_solicitar_primera_cita.yaml
```

## Estructura de cada archivo escenario

```yaml
id: "ESC-001"
nombre: "Agendar turno simple"
proyecto: "secretaria_virtual"
descripcion: "El usuario pide un turno para mañana a las 10hs sin complicaciones"

flujo_conversacional:
  objetivo: "Conseguir que la secretaria agende un evento para mañana a las 10:00"
  mensajes_guia:
    - "Saludar e indicar que quiere un turno mañana a las 10"
    - "Confirmar el horario si la secretaria pregunta"
    - "Aceptar el recordatorio que sugiera"

verificacion_esperada:
  tipo: "evento_creado"
  condiciones:
    - campo: "fecha_inicio"
      operador: "contiene_fecha"
      valor: "mañana"
    - campo: "hora_inicio"
      operador: "igual"
      valor: "10:00"
    - campo: "estado"
      operador: "igual"
      valor: "confirmado"

criterio_aprobacion: "El evento existe en /agenda/eventos con las condiciones esperadas"
criterio_falla_critica: "El bot dice que agendó pero no hay ningún evento en la agenda"
```

## Personas compatibles por escenario

Cada escenario puede ejecutarse con distintas personas.
Ejemplo: ESC-001 ejecutado con persona 001 (estándar) y persona 002 (técnico) 
produce resultados distintos y ambos son válidos para el QA.
