# ❓ Preguntas Técnicas para el Programador — Secretaria Virtual

> Objetivo: relevar todo lo necesario para construir el framework de testing con personas sintéticas.

---

## 1. 📱 WhatsApp / Canal de Entrada

1. ¿Qué proveedor usan para WhatsApp? (Twilio, Meta API oficial, Gupshup, otro)
2. ¿El sistema recibe los mensajes via webhook? ¿Cuál es el endpoint?
3. ¿Qué formato tiene el payload que llega al webhook? (¿es el estándar de Twilio/Meta o customizado?)
4. ¿Hay algún número de WhatsApp de testing/sandbox separado del de producción?
5. ¿Se puede enviar mensajes al webhook directamente (sin pasar por WhatsApp real) para simular conversaciones?

---

## 2. 📅 API de Agenda (Verificación Real)

6. ¿Existe una API REST para leer la agenda? (GET de turnos/eventos)
7. ¿Cuáles son los endpoints disponibles para:
   - Listar turnos de un paciente/usuario
   - Listar turnos por fecha
   - Ver si un turno fue creado/cancelado/modificado
8. ¿La agenda tiene un ID de recurso por turno (un ID único que podamos trackear)?
9. ¿Hay endpoints de escritura (POST/DELETE) además de lectura, o solo el bot puede modificar la agenda?
10. ¿Hay documentación de la API (Swagger, Postman collection, README)?

---

## 3. 🔐 Autenticación

11. ¿La API requiere autenticación? ¿Qué tipo? (API Key, Bearer Token, Basic Auth, sesión)
12. ¿Hay un rol o usuario de "testing" con acceso de solo lectura a la agenda?
13. ¿El bot usa algún token o clave para operar que podamos reutilizar en el framework?

---

## 4. 🗃️ Modelo de Datos

14. ¿Con qué campo identifica el sistema a un usuario/paciente? (nombre, teléfono, email, ID interno)
15. Cuando el bot agenda un turno, ¿qué datos guarda exactamente? (fecha, hora, nombre, teléfono, tipo de turno, notas)
16. ¿Los turnos tienen estados? (pendiente, confirmado, cancelado, reprogramado)
17. ¿Hay lógica de disponibilidad de slots?

---

## 5. 🧪 Entorno de Testing

18. ¿Existe un entorno de staging/desarrollo separado de producción?
19. ¿Hay forma de limpiar/borrar turnos de prueba fácilmente?
20. ¿El sistema tiene logs de conversación accesibles?

---

## 6. 🤖 Lógica del Bot

21. ¿El bot está construido sobre algún framework?
22. ¿El bot mantiene estado de conversación entre mensajes?
23. ¿Hay un timeout de sesión?
24. ¿El bot detecta el idioma o solo funciona en español?
25. ¿Existen casos que el bot no sabe manejar (fallback)?

---

## 7. 📊 Extra (nice to have)

26. ¿Hay algún panel de administración para ver la actividad del bot?
27. ¿El sistema envía notificaciones cuando se agenda un turno?
28. ¿Existe rate limiting en los endpoints?
