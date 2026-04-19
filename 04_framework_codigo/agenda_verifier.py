"""
agenda_verifier.py — Consulta la agenda real y verifica condiciones del escenario.

NO le cree al bot: consulta directamente /agenda/eventos con el JWT del usuario.
"""
import httpx
from datetime import datetime, timedelta, timezone
from config import BASE_URL


class AgendaVerifier:
    def __init__(self, user_jwt: str):
        self.headers = {"Authorization": f"Bearer {user_jwt}"}

    async def obtener_eventos(self, desde: str, hasta: str) -> list[dict]:
        """
        GET /agenda/eventos?desde=YYYY-MM-DD&hasta=YYYY-MM-DD
        Retorna lista de eventos del usuario autenticado.
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{BASE_URL}/agenda/eventos",
                params={"desde": desde, "hasta": hasta},
                headers=self.headers,
                timeout=15,
            )
        if response.status_code != 200:
            raise RuntimeError(
                f"Error al consultar agenda: {response.status_code} — {response.text}"
            )
        data = response.json()
        # La API puede retornar lista directa o wrapper
        if isinstance(data, list):
            return data
        return data.get("data", data.get("eventos", []))

    async def verificar(self, condiciones_escenario: dict) -> dict:
        """
        Evalúa las condiciones del escenario contra la agenda real.

        Returns:
            {
                "resultado": "PASS" | "FAIL" | "FAIL_CRITICO",
                "motivo": str,
                "eventos_encontrados": list,
                "evento_match": dict | None
            }
        """
        hoy = datetime.now(timezone.utc).date()
        manana = hoy + timedelta(days=1)

        # Ventana de búsqueda: hoy + próximos 7 días
        desde = hoy.isoformat()
        hasta = (hoy + timedelta(days=7)).isoformat()

        try:
            eventos = await self.obtener_eventos(desde, hasta)
        except Exception as e:
            return {
                "resultado": "ERROR",
                "motivo": f"No se pudo consultar la agenda: {e}",
                "eventos_encontrados": [],
                "evento_match": None,
            }

        condiciones = condiciones_escenario.get("condiciones", [])
        evento_match = None

        for evento in eventos:
            if self._evento_cumple_condiciones(evento, condiciones, manana):
                evento_match = evento
                break

        if evento_match:
            return {
                "resultado": "PASS",
                "motivo": "El evento existe en la agenda con las condiciones esperadas",
                "eventos_encontrados": eventos,
                "evento_match": evento_match,
            }

        if not eventos:
            return {
                "resultado": "FAIL_CRITICO",
                "motivo": "El bot declaró que agendó pero la agenda está VACÍA",
                "eventos_encontrados": [],
                "evento_match": None,
            }

        return {
            "resultado": "FAIL",
            "motivo": (
                f"Hay {len(eventos)} evento(s) en la agenda pero "
                "ninguno cumple las condiciones esperadas del escenario"
            ),
            "eventos_encontrados": eventos,
            "evento_match": None,
        }

    def _evento_cumple_condiciones(
        self, evento: dict, condiciones: list[dict], manana
    ) -> bool:
        """Verifica que un evento cumpla todas las condiciones del escenario."""
        for cond in condiciones:
            campo = cond["campo"]
            operador = cond["operador"]
            valor = cond.get("valor")

            valor_evento = self._extraer_campo(evento, campo)
            if valor_evento is None:
                return False

            if operador == "igual" and str(valor_evento) != str(valor):
                return False
            if operador == "contiene" and str(valor) not in str(valor_evento):
                return False
            if operador == "no_es" and str(valor_evento) == str(valor):
                return False
            if operador == "es_manana":
                fecha_evento = str(valor_evento)[:10]  # YYYY-MM-DD
                if fecha_evento != manana.isoformat():
                    return False

        return True

    def _extraer_campo(self, evento: dict, campo: str):
        """Extrae un campo del evento, soportando notación anidada con puntos."""
        partes = campo.split(".")
        obj = evento
        for parte in partes:
            if isinstance(obj, dict):
                obj = obj.get(parte)
            else:
                return None
        return obj
