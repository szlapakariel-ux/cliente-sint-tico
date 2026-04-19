"""
auth.py — Login y gestión de tokens JWT.
"""
import httpx
from config import BASE_URL


async def login(email: str, password: str) -> str:
    """
    Hace POST /auth/login y retorna el access_token JWT.
    Lanza excepción si falla.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=15,
        )
    if response.status_code != 200:
        raise RuntimeError(
            f"Login fallido para {email}: {response.status_code} — {response.text}"
        )
    data = response.json()
    token = data.get("access_token") or data.get("token")
    if not token:
        raise RuntimeError(f"Respuesta de login sin token: {data}")
    return token
