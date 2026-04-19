"""
run_test.py — Punto de entrada principal del framework.

Uso:
    python run_test.py --persona 001_juan_carlos_adulto_mayor --escenario secretaria_agendar_turno_simple
    python run_test.py --persona 001 --escenario ESC-001
    python run_test.py --ayuda
"""
import asyncio
import argparse
import sys
import json
import time
import yaml

from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

import config
import auth
import setup_usuario
import whatsapp_client
import persona_agent
import agenda_verifier
import reporter

console = Console()

DASHBOARD_STATE = config.ROOT_DIR / "04_framework_codigo" / "dashboard" / "current_test.json"


def _dashboard_set(activo: bool, persona: dict | None = None, escenario: dict | None = None, user_jwt: str | None = None):
    """Actualiza el estado del test en el dashboard."""
    try:
        state = {
            "activo": activo,
            "persona_nombre":   persona["nombre"] if persona else None,
            "persona_id":       str(persona.get("id", "")) if persona else None,
            "escenario_nombre": escenario["nombre"] if escenario else None,
            "user_jwt":         user_jwt,
            "inicio":           __import__("datetime").datetime.now().isoformat() if activo else None,
        }
        with open(DASHBOARD_STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass  # El dashboard es opcional, no interrumpir el test


def cargar_yaml(directorio: Path, termino_busqueda: str) -> tuple[dict, Path]:
    """
    Busca y carga un YAML en un directorio por nombre de archivo o por campo 'id'.
    """
    for archivo in directorio.glob("*.yaml"):
        if termino_busqueda.lower() in archivo.stem.lower():
            with open(archivo, encoding="utf-8") as f:
                return yaml.safe_load(f), archivo

    # Intento por campo id dentro del archivo
    for archivo in directorio.glob("*.yaml"):
        with open(archivo, encoding="utf-8") as f:
            datos = yaml.safe_load(f)
            if str(datos.get("id", "")).lower() == termino_busqueda.lower():
                return datos, archivo

    raise FileNotFoundError(
        f"No se encontró '{termino_busqueda}' en {directorio}"
    )


async def ejecutar_test(persona_id: str, escenario_id: str) -> dict:
    """
    Ejecuta un test completo:
    Setup → Conversación simulada → Verificación → Reporte → Teardown
    """
    console.rule(f"[bold cyan]Iniciando test: {persona_id} × {escenario_id}")

    # ── 0. Validar configuración ──────────────────────────────────────────────
    errores_config = config.validar_config()
    if errores_config:
        for e in errores_config:
            console.print(f"[bold red]❌ Config: {e}")
        sys.exit(1)

    # ── 1. Cargar YAML de persona y escenario ─────────────────────────────────
    console.print("[cyan]📂 Cargando persona y escenario...")
    persona, _ = cargar_yaml(config.PERSONAS_DIR, persona_id)
    escenario, _ = cargar_yaml(config.ESCENARIOS_DIR, escenario_id)

    console.print(f"   Persona  : [bold]{persona['nombre']}[/bold] ({persona['arquetipo']})")
    console.print(f"   Escenario: [bold]{escenario['nombre']}[/bold]")

    # ── 2. Setup ──────────────────────────────────────────────────────────────
    console.print("\n[cyan]🔧 Setup: autenticando admin...")
    admin_jwt = await auth.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)
    console.print("   ✅ Admin autenticado")

    console.print(f"   Creando usuario sintético: {persona['email_test']}...")
    user_id = await setup_usuario.crear_usuario(persona, admin_jwt)
    console.print(f"   ✅ Usuario creado (ID: {user_id})")

    console.print(f"   Login como usuario sintético...")
    user_jwt = await auth.login(persona["email_test"], persona["password_test"])
    console.print("   ✅ Usuario autenticado")

    # Activar dashboard con JWT del usuario
    _dashboard_set(activo=True, persona=persona, escenario=escenario, user_jwt=user_jwt)

    verifier = agenda_verifier.AgendaVerifier(user_jwt)

    # ── 3. Captura de agenda ANTES del test ───────────────────────────────────
    from datetime import datetime, timedelta, timezone
    hoy = datetime.now(timezone.utc).date()
    agenda_antes = await verifier.obtener_eventos(
        hoy.isoformat(), (hoy + timedelta(days=7)).isoformat()
    )
    console.print(f"\n📅 Agenda antes del test: {len(agenda_antes)} evento(s)")

    # ── 4. Conversación simulada ──────────────────────────────────────────────
    console.print("\n[cyan]💬 Iniciando conversación simulada...")
    historial_llm: list[dict] = []  # historial para Claude (role/content)
    historial_reporte: list[dict] = []  # historial para el reporte (rol/texto)

    max_turnos = escenario.get("flujo_conversacional", {}).get("max_turnos", 6)
    respuesta_bot = None
    objetivo_logrado = False

    for turno_num in range(1, max_turnos + 1):
        console.print(f"\n   [dim]── Turno {turno_num}/{max_turnos} ──[/dim]")

        # La persona genera su mensaje
        mensaje_persona = await persona_agent.generar_turno(
            persona, escenario, historial_llm, respuesta_bot
        )

        # Detectar fin de conversación
        if "[FIN]" in mensaje_persona:
            mensaje_persona = mensaje_persona.replace("[FIN]", "").strip()
            objetivo_logrado = True

        if mensaje_persona:
            console.print(f"   👤 [bold]{persona['nombre']}:[/bold] {mensaje_persona}")
            historial_reporte.append({"rol": "persona", "texto": mensaje_persona})
            historial_llm.append({"role": "assistant", "content": mensaje_persona})

            # ACTUALIZAR DASHBOARD
            with open(config.ROOT_DIR / "04_framework_codigo" / "dashboard" / "live_chat.json", "w", encoding="utf-8") as f:
                json.dump({
                    "persona": persona["nombre"],
                    "status": "Conversando...",
                    "mensajes": historial_reporte
                }, f, ensure_ascii=False)

            # Enviar al webhook
            resultado_webhook = await whatsapp_client.enviar_mensaje(
                persona["whatsapp_id"], mensaje_persona
            )
            console.print(
                f"   [dim]📤 Webhook: HTTP {resultado_webhook['status_code']}[/dim]"
            )

            # Esperar que el bot procese
            espera = escenario.get("verificacion_esperada", {}).get(
                "espera_segundos", config.WEBHOOK_WAIT_SECONDS
            )
            console.print(f"   [dim]⏳ Esperando {espera}s...[/dim]")
            await asyncio.sleep(espera)

            # Intentar leer la respuesta del bot desde la agenda/conversación
            respuesta_bot = await whatsapp_client.leer_respuesta_bot(persona["whatsapp_id"], admin_jwt)
            
            if respuesta_bot and "[Error" not in respuesta_bot and "[Sin respuesta" not in respuesta_bot:
                console.print(f"   🤖 [bold blue]Secretaria:[/bold blue] {respuesta_bot}")
                historial_reporte.append({"rol": "bot", "texto": respuesta_bot})
                historial_llm.append({"role": "user", "content": respuesta_bot})
                
                # ACTUALIZAR DASHBOARD PARA EL BOT
                with open(config.ROOT_DIR / "04_framework_codigo" / "dashboard" / "live_chat.json", "w", encoding="utf-8") as f:
                    json.dump({
                        "persona": persona["nombre"],
                        "status": "Conversando...",
                        "mensajes": historial_reporte
                    }, f, ensure_ascii=False)
            else:
                console.print(f"   [dim yellow]⚠️ No se pudo obtener la respuesta: {respuesta_bot}[/dim yellow]")
                historial_llm.append({
                    "role": "user",
                    "content": "[El bot respondió pero no pudiste leerlo, continuá según tu objetivo]"
                })

        if objetivo_logrado:
            console.print(f"\n   ✅ [bold green]Objetivo declarado por el agente.[/bold green]")
            break

    # ── 5. Verificación en la agenda real ─────────────────────────────────────
    console.print("\n[cyan]🔍 Verificando en la agenda real...")
    resultado_verificacion = await verifier.verificar(
        escenario.get("verificacion_esperada", {})
    )

    resultado = resultado_verificacion["resultado"]
    emoji_res = {"PASS": "✅", "FAIL": "❌", "FAIL_CRITICO": "🔴", "ERROR": "⚠️"}.get(
        resultado, "❓"
    )

    panel_color = {"PASS": "green", "FAIL": "red", "FAIL_CRITICO": "bold red", "ERROR": "yellow"}.get(
        resultado, "white"
    )
    console.print(
        Panel(
            f"{emoji_res} [bold]{resultado}[/bold]\n{resultado_verificacion['motivo']}",
            style=panel_color,
            title="Resultado de Verificación",
        )
    )

    # ── 6. Reporte ────────────────────────────────────────────────────────────
    ruta_reporte = reporter.guardar_reporte(
        persona, escenario, historial_reporte, resultado_verificacion
    )
    console.print(f"\n📄 Reporte guardado: [link={ruta_reporte}]{ruta_reporte.name}[/link]")

    # ── 7. Teardown ───────────────────────────────────────────────────────────
    console.print("\n[cyan]🧹 Teardown: eliminando usuario sintético...")
    await setup_usuario.eliminar_usuario(user_id, admin_jwt)
    console.print("   ✅ Usuario eliminado")

    # Desactivar dashboard
    _dashboard_set(activo=False)

    console.rule("[bold]Test finalizado[/bold]")
    return resultado_verificacion


def main():
    parser = argparse.ArgumentParser(
        description="Framework de testing con clientes sintéticos — szoluciones"
    )
    parser.add_argument(
        "--persona",
        required=True,
        help="ID o nombre de archivo de la persona (ej: 001 o 001_juan_carlos_adulto_mayor)",
    )
    parser.add_argument(
        "--escenario",
        required=True,
        help="ID o nombre de archivo del escenario (ej: ESC-001 o secretaria_agendar_turno_simple)",
    )
    args = parser.parse_args()

    asyncio.run(ejecutar_test(args.persona, args.escenario))


if __name__ == "__main__":
    main()
