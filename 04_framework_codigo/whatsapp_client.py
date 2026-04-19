"""
whatsapp_client.py — Simula mensajes de WhatsApp via POST /webhook/whatsapp.
Firma el payload con HMAC-SHA256 usando META_APP_SECRET para que el backend
lo procese (sin firma, el backend retorna 200 pero descarta silenciosamente).
"""
import hashlib
import hmac
import json
import uuid

import httpx
from config import BASE_URL, META_PHONE_NUMBER_ID, META_APP_SECRET, META_DISPLAY_PHONE


def _firmar_payload(payload_bytes: bytes) -> str | None:
    """Computa X-Hub-Signature-256 si META_APP_SECRET está configurado."""
    if not META_APP_SECRET:
        return None
    sig = hmac.new(
        META_APP_SECRET.encode("utf-8"),
        payload_bytes,
        hashlib.sha256,
    ).hexdigest()
    return f"sha256={sig}"


async def enviar_mensaje(whatsapp_id: str, texto: str) -> dict:
    """
    Simula un mensaje de WhatsApp entrante al webhook de la Secretaria Virtual.

    Args:
        whatsapp_id: número de la persona sintética sin + (ej: "5491100000001")
        texto: el mensaje que escribe la persona sintética
    """
    wamid = f"wamid.test_{uuid.uuid4().hex[:16]}"

    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": META_PHONE_NUMBER_ID,
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {
                                "display_phone_number": META_DISPLAY_PHONE or META_PHONE_NUMBER_ID,
                                "phone_number_id": META_PHONE_NUMBER_ID,
                            },
                            "messages": [
                                {
                                    "from": whatsapp_id,
                                    "type": "text",
                                    "id": wamid,
                                    "timestamp": str(int(__import__("time").time())),
                                    "text": {"body": texto},
                                }
                            ],
                        },
                        "field": "messages",
                    }
                ],
            }
        ],
    }

    payload_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")

    headers = {"Content-Type": "application/json"}
    firma = _firmar_payload(payload_bytes)
    if firma:
        headers["X-Hub-Signature-256"] = firma

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/webhook/whatsapp",
            content=payload_bytes,
            headers=headers,
            timeout=20,
        )

    return {
        "status_code": response.status_code,
        "wamid": wamid,
        "firmado": firma is not None,
        "request_texto": texto,
        "response_body": response.text,
    }


async def leer_respuesta_bot(whatsapp_id: str, admin_jwt: str) -> str:
    """Busca la última respuesta del bot en el endpoint de testing."""
    headers = {"Authorization": f"Bearer {admin_jwt}"}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/admin/testing/conversacion/{whatsapp_id}",
            headers=headers,
            timeout=10,
        )

    if response.status_code == 200:
        data = response.json()
        print(f"   [DEBUG] /conversacion/{whatsapp_id} → {data}")
        valor = data.get("ultima_respuesta_bot")
        return valor if valor else "[Sin respuesta o cargando...]"

    print(f"   [DEBUG] /conversacion/{whatsapp_id} → HTTP {response.status_code}: {response.text[:200]}")
    return f"[Error obteniendo respuesta: HTTP {response.status_code}]"
