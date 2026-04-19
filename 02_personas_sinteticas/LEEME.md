# 📁 Carpeta: 02_personas_sinteticas

En esta carpeta vive **cada persona sintética** como un archivo YAML independiente.

## Convención de nombres

```
{id_numerico}_{nombre_apellido}_{arquetipo}.yaml

Ejemplos:
  001_maria_gutierrez_usuario_estandar.yaml
  002_martin_ferreyra_tecnico_exigente.yaml
  003_roberto_silva_usuario_confuso.yaml
  004_sofia_mendez_usuaria_impaciente.yaml
  005_dra_valentina_psicologa.yaml
  006_carlos_benitez_paciente.yaml
```

## Estructura de cada archivo persona

```yaml
id: "001"
nombre: "María Gutierrez"
edad: 45
ocupacion: "Ama de casa"
arquetipo: "Usuario Estándar"
tecnica_aplicada: "Flujo Feliz"
proposito: "Verificar el flujo base sin fricción"

whatsapp_id: "5491100000001"           # ID ficticio único para esta persona
email_test: "p001@test.szoluciones.com"
password_test: "test1234!"

perfil_psicologico:
  personalidad: "Amigable, paciente, poco técnica"
  nivel_tecnico: "básico"
  tolerancia_errores: "alta"

behavioral_fidelity:
  tono: "informal, cálido, con emojis ocasionales"
  reglas:
    - "Saluda siempre con 'Hola!'"
    - "Puede escribir con errores ortográficos leves"
    - "Acepta la primera sugerencia de horario"

memoria_consistente:
  contexto_personal:
    - "Tiene dos hijos en edad escolar"
    - "Prefiere turnos por la mañana"

metas_escenarios:
  - escenario: "agendar_turno_simple"
  - escenario: "consultar_proximo_turno"
```

## Proyectos que usan estas personas

Cada persona puede testearse contra múltiples proyectos.
El archivo de la persona es independiente del escenario.
La combinación persona + escenario define un test.
