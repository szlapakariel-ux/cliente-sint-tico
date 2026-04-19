"""
reporter.py — Genera reportes de QA en /05_reportes_qa.
Cada test produce un archivo Markdown con evidencia completa.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from config import REPORTES_DIR


def guardar_reporte(
    persona: dict,
    escenario: dict,
    historial_chat: list[dict],
    resultado_verificacion: dict,
) -> Path:
    """
    Genera un reporte Markdown completo del test y lo guarda en 05_reportes_qa.

    Returns:
        Path al archivo generado.
    """
    REPORTES_DIR.mkdir(parents=True, exist_ok=True)

    ahora = datetime.now(timezone.utc)
    timestamp = ahora.strftime("%Y%m%d_%H%M%S")
    persona_id = persona.get("id", "???")
    escenario_id = escenario.get("id", "???")

    nombre_archivo = f"{timestamp}_{escenario_id}_{persona_id}.md"
    ruta = REPORTES_DIR / nombre_archivo

    resultado = resultado_verificacion.get("resultado", "DESCONOCIDO")
    emoji = {"PASS": "✅", "FAIL": "❌", "FAIL_CRITICO": "🔴", "ERROR": "⚠️"}.get(
        resultado, "❓"
    )

    # ── Sección de conversación ───────────────────────────────────────────────
    msgs_persona = [m for m in historial_chat if m.get("rol") == "persona"]
    msgs_bot     = [m for m in historial_chat if m.get("rol") == "bot"]

    chat_md = ""
    for turno in historial_chat:
        rol   = turno.get("rol", "?")
        texto = turno.get("texto", "")
        if rol == "persona":
            chat_md += f"\n**👤 {persona['nombre']}:** {texto}\n"
        elif rol == "bot":
            chat_md += f"\n**🤖 Bot:** {texto}\n"

    # ── Evento encontrado ─────────────────────────────────────────────────────
    evento_match  = resultado_verificacion.get("evento_match")
    todos_eventos = resultado_verificacion.get("eventos_encontrados", [])

    evento_md = (
        f"```json\n{json.dumps(evento_match, indent=2, ensure_ascii=False)}\n```"
        if evento_match
        else "_No se encontró ningún evento que cumpla las condiciones._"
    )
    todos_md = (
        f"```json\n{json.dumps(todos_eventos, indent=2, ensure_ascii=False)}\n```"
        if todos_eventos
        else "_Agenda vacía._"
    )

    # ── IDs de referencia rápida ──────────────────────────────────────────────
    evento_ids = [
        f"`{ev.get('id', '?')}` — {ev.get('titulo', '?')} ({(ev.get('fecha_inicio') or '')[:16]})"
        for ev in todos_eventos
        if ev.get("id")
    ]
    evento_ids_md = "\n".join(f"- {e}" for e in evento_ids) if evento_ids else "- _ninguno_"

    from config import BASE_URL
    usuario_id = resultado_verificacion.get("usuario_id", "—")

    # ── Markdown completo ─────────────────────────────────────────────────────
    contenido = f"""# {emoji} Reporte de QA — {escenario['nombre']}

| Campo | Valor |
|-------|-------|
| **Escenario** | `{escenario_id}` — {escenario['nombre']} |
| **Persona** | `{persona_id}` — {persona['nombre']} ({persona.get('arquetipo', '')}) |
| **Proyecto** | {escenario.get('proyecto', '?')} |
| **Resultado** | {emoji} **{resultado}** |
| **Fecha/Hora** | {ahora.strftime('%Y-%m-%d %H:%M:%S UTC')} |
| **Turnos** | {len(msgs_persona)} persona / {len(msgs_bot)} bot |

---

## 🔗 Referencia rápida para el programador

| Recurso | Valor |
|---------|-------|
| **whatsapp_id** | `{persona.get('whatsapp_id', '—')}` |
| **email_test** | `{persona.get('email_test', '—')}` |
| **Endpoint conversación** | `GET {BASE_URL}/admin/testing/conversacion/{persona.get('whatsapp_id', '?')}` |
| **Endpoint agenda** | `GET {BASE_URL}/agenda/eventos` _(auth: JWT del usuario)_ |

**Eventos creados (IDs directos):**
{evento_ids_md}

---

## 💬 Conversación simulada
{chat_md}

---

## 🔍 Verificación en agenda real

**Motivo:** {resultado_verificacion.get('motivo', '—')}

### Evento que matchea las condiciones
{evento_md}

### Todos los eventos encontrados en el período
{todos_md}

---

## 📋 Criterio del escenario

- **Aprobación:** {escenario.get('criterio_aprobacion', '—')}
- **Falla crítica:** {escenario.get('criterio_falla_critica', '—')}

---
_Generado automáticamente por el framework de Clientes Sintéticos — szoluciones_
"""

    ruta.write_text(contenido, encoding="utf-8")
    return ruta
