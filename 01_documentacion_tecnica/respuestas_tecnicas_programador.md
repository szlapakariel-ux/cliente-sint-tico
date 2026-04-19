# Respuestas Técnicas — Framework de Testing Sintético

**Fecha:** 2026-04-18  
**Respondido por:** programador del sistema (extraído del código fuente)

---

## 🔴 BLOQUE CRÍTICO — Sin esto no se puede construir nada

---

### Pregunta 5 — ¿Se puede llamar al webhook directamente sin WhatsApp real?

**Respuesta: SÍ.**

El endpoint es:
```
POST /webhook/whatsapp
```

Acepta cualquier HTTP client (curl, Python requests, httpx). La verificación HMAC (`X-Hub-Signature-256`) se **salta automáticamente** si la variable de entorno `META_APP_SECRET` no está configurada.

**Payload mínimo:**
```json
{
  "entry": [{
    "changes": [{
      "value": {
        "messages": [{
          "from": "5491112345678",
          "type": "text",
          "id": "wamid.test001",
          "text": { "body": "Hola, agendame una reunión mañana a las 10" }
        }]
      }
    }]
  }]
}
```

**Headers necesarios:** `Content-Type: application/json`

**Deduplicación:** el campo `id` del mensaje se usa para deduplicar. Usar IDs únicos por llamada.

**El webhook siempre responde HTTP 200.** El resultado real está en los logs y en la BD.

---

### Preguntas 6-9 — API REST de Agenda

**Base URL producción:** Railway (misma que el webhook)
**Autenticación:** JWT Bearer Token

#### Endpoints disponibles

**Eventos:**
```
GET    /agenda/eventos                    → lista con filtros desde/hasta/tipo
GET    /agenda/eventos/{id}               → evento por ID
POST   /agenda/eventos                    → crear evento
PATCH  /agenda/eventos/{id}               → editar evento
DELETE /agenda/eventos/{id}               → eliminar evento
GET    /agenda/dia/{YYYY-MM-DD}           → eventos + tareas de un día
```

**Tareas:**
```
GET    /agenda/tareas                     → lista (filtro: estado=PENDIENTE|COMPLETADA|etc)
GET    /agenda/tareas/{id}               → tarea por ID
POST   /agenda/tareas                    → crear tarea
PATCH  /agenda/tareas/{id}               → editar tarea
POST   /agenda/tareas/{id}/completar     → completar tarea
DELETE /agenda/tareas/{id}               → eliminar tarea
```

**Notas:**
```
GET    /agenda/notas                     → lista de notas
POST   /agenda/notas                     → crear nota
DELETE /agenda/notas/{id}                → eliminar nota
```

**Patrón de verificación recomendado:**
1. Enviar mensaje al webhook → esperar ~2 segundos
2. Consultar `GET /agenda/eventos?desde=...&hasta=...`
3. Comparar título, fecha_inicio, recordatorio_minutos con lo esperado

---

### Pregunta 14 — Identificación de usuario

**Campo:** `whatsapp_id` — solo dígitos, sin `+`, sin espacios.  
Ejemplo: `5491112345678`

**Crear usuario de prueba:**
```
POST /admin/usuarios
Authorization: Bearer {admin_token}

{
  "nombre": "Test P02 Experto",
  "email": "p02@test.szoluciones.com",
  "password": "test1234!",
  "whatsapp_id": "5491100000002",
  "telefono": "+5491100000002",
  "rol": "USER"
}
```

---

### Pregunta 18 — Entorno de testing

**Solo producción (Railway). No existe staging.**

Estrategia: usuarios sintéticos con emails `p01@test.sz...` y `whatsapp_id` ficticios.
El sistema no valida que el número exista en Meta.

**Limpieza:** `DELETE /admin/usuarios/{id}` con admin token.

---

## 🟡 BLOQUE MEDIO

### Autenticación JWT

```
POST /auth/login
{ "email": "...", "password": "..." }
→ { "access_token": "eyJ...", "rol": "USER", "usuario_id": "uuid" }
```

Usar en headers: `Authorization: Bearer eyJ...`

- Rate limit login: 10 req/min por IP
- Roles: `USER` → /agenda/* | `ADMIN`/`SUPERADMIN` → /admin/*
- Sin expiración documentada (válido hasta cambio de JWT_SECRET)

### Modelo de conversación (tabla `conversacion`)

```
id, usuario_id, numero_whatsapp, mensajes (JSON array últimos 40), estado, intencion_detectada
```

Mensajes: array de `{role, content}`.

---

## 🟢 BLOQUE NICE TO HAVE

### Rate Limiting

- General: 60 req/min por IP
- Auth: 10 req/min por IP
- Webhook: sin límite HTTP (detección abuso > 20 msg/min → tabla `abuse_alert`)

### Panel de administración (via API)

```
GET  /admin/usuarios          → listar usuarios
POST /admin/usuarios          → crear usuario
PUT  /admin/usuarios/{id}     → editar usuario
DELETE /admin/usuarios/{id}   → eliminar usuario
```

Requiere rol `ADMIN` o `SUPERADMIN`.

---

## ⚡ Resumen ejecutivo — Flujo de un test completo

```
1. Setup:     POST /auth/login (admin)           → admin JWT
2. Setup:     POST /admin/usuarios               → crear usuario sintético
3. Setup:     POST /auth/login (usuario)         → user JWT
4. Acción:    POST /webhook/whatsapp (sin JWT)   → simular mensaje WhatsApp
5. Espera:    ~2 segundos
6. Verificar: GET /agenda/eventos (con user JWT) → confirmar creación
7. Evaluar:   comparar resultado vs. esperado
8. Teardown:  DELETE /admin/usuarios/{id}        → limpiar
```

**Lo que el framework NO puede verificar sin WhatsApp real:**
- Que el mensaje de respuesta llegó al teléfono
- Que el recordatorio automático llegó al teléfono
- (Inferible de logs Railway o BD: `recordatorio_enviado = True`)
