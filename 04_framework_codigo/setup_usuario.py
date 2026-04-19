"""
setup_usuario.py — Crear y eliminar usuarios sintéticos via /admin/usuarios.
"""
import httpx
from config import BASE_URL


async def crear_usuario(persona: dict, admin_jwt: str) -> str:
    """
    Crea el usuario sintético en la API y retorna su ID.
    persona: dict cargado desde el YAML de la persona.
    """
    payload = {
        "nombre": persona["nombre"],
        "email": persona["email_test"],
        "password": persona["password_test"],
        "whatsapp_id": persona["whatsapp_id"],
        "telefono": f"+{persona['whatsapp_id']}",
        "rol": "USER",
    }
    headers = {"Authorization": f"Bearer {admin_jwt}"}

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/admin/usuarios",
            json=payload,
            headers=headers,
            timeout=15,
        )

    if response.status_code in (200, 201):
        data = response.json()
        # El ID puede venir en distintos campos según la API
        user_id = data.get("id") or data.get("usuario_id") or data.get("data", {}).get("id")
        if not user_id:
            raise RuntimeError(f"Usuario creado pero sin ID en respuesta: {data}")
        return str(user_id)

    # Si ya existe (409 Conflict) intentamos obtener el ID existente y REACTIVARLO
    if response.status_code == 409:
        user_id = await obtener_id_por_email(persona["email_test"], admin_jwt)
        # Como el DELETE anterior fue un soft-delete (lo desactivó), lo volvemos a activar
        await reactivar_usuario(user_id, admin_jwt)
        return user_id

    raise RuntimeError(
        f"Error al crear usuario {persona['email_test']}: "
        f"{response.status_code} — {response.text}"
    )


async def obtener_id_por_email(email: str, admin_jwt: str) -> str:
    """Obtiene el ID de usuario buscando por email en /admin/usuarios."""
    headers = {"Authorization": f"Bearer {admin_jwt}"}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/admin/usuarios",
            headers=headers,
            timeout=15,
        )
    usuarios = response.json()
    # Puede ser lista directa o wrapper {"data": [...]}
    if isinstance(usuarios, dict):
        usuarios = usuarios.get("data", [])
    for u in usuarios:
        if u.get("email") == email:
            return str(u["id"])
    raise RuntimeError(f"No se encontró usuario con email {email}")


async def reactivar_usuario(user_id: str, admin_jwt: str) -> None:
    """Reactiva al usuario en caso de que haya sido soft-deleted anteriormente."""
    headers = {"Authorization": f"Bearer {admin_jwt}"}
    async with httpx.AsyncClient() as client:
        response = await client.patch(
            f"{BASE_URL}/admin/usuarios/{user_id}",
            json={"activo": True},
            headers=headers,
            timeout=15,
        )
    if response.status_code not in (200, 204):
        print(f"⚠️  No se pudo reactivar el usuario {user_id}: {response.status_code}")


async def eliminar_usuario(user_id: str, admin_jwt: str) -> None:
    """Elimina el usuario sintético al finalizar el test (teardown)."""
    headers = {"Authorization": f"Bearer {admin_jwt}"}
    async with httpx.AsyncClient() as client:
        # Primero limpiamos los datos del usuario (eventos, tareas, etc.)
        await client.delete(
            f"{BASE_URL}/admin/testing/limpiar/{user_id}",
            headers=headers,
            timeout=15,
        )

        # Luego borramos el usuario
        response = await client.delete(
            f"{BASE_URL}/admin/usuarios/{user_id}",
            headers=headers,
            timeout=15,
        )
    if response.status_code not in (200, 204):
        # No lanzamos excepción en teardown, solo avisamos
        print(f"⚠️  No se pudo eliminar usuario {user_id}: {response.status_code}")
