"""
run_dialogue.py — Ejecutor de diálogos orgánicos IA-to-IA.

Dos agentes IA conversan entre sí de forma real (no guionada). Cada uno lee
la respuesta del otro y genera su siguiente mensaje basándose en ello.

Uso:
    python run_dialogue.py --persona1 002 --persona2 secretaria --max-turnos 8
    python run_dialogue.py --persona1 laura --persona2 secretaria --verbose
"""
import asyncio
import argparse
import yaml
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from datetime import datetime

import config
import dialogue_agent

console = Console()


def cargar_yaml(directorio: Path, termino_busqueda: str) -> tuple[dict, Path]:
    """Carga un YAML buscando por nombre o por id."""
    for archivo in directorio.glob("*.yaml"):
        if termino_busqueda.lower() in archivo.stem.lower():
            with open(archivo, encoding="utf-8") as f:
                return yaml.safe_load(f), archivo

    for archivo in directorio.glob("*.yaml"):
        with open(archivo, encoding="utf-8") as f:
            datos = yaml.safe_load(f)
            if str(datos.get("id", "")).lower() == termino_busqueda.lower():
                return datos, archivo

    raise FileNotFoundError(f"No se encontró '{termino_busqueda}' en {directorio}")


async def ejecutar_dialogo(
    persona1_id: str,
    persona2_id: str,
    max_turnos: int = 8,
    verbose: bool = False
) -> dict:
    """
    Ejecuta un diálogo orgánico entre dos agentes IA.

    Args:
        persona1_id: ID de la primera persona
        persona2_id: ID de la segunda persona (o "secretaria" para la default)
        max_turnos: Máximo número de turnos
        verbose: Mostrar más detalles

    Returns:
        Diccionario con los resultados del diálogo
    """
    console.rule("[bold cyan]Iniciando diálogo IA-to-IA[/bold cyan]")

    # ── Validar config ────────────────────────────────────────────────────────
    errores_config = config.validar_config()
    if errores_config:
        for e in errores_config:
            console.print(f"[bold red]❌ Config: {e}")
        return {
            "exitoso": False,
            "error": "Error de configuración: " + ", ".join(errores_config)
        }

    # ── Cargar personas ──────────────────────────────────────────────────────
    console.print("[cyan]📂 Cargando agentes...[/cyan]")

    try:
        persona1, path1 = cargar_yaml(config.PERSONAS_DIR, persona1_id)
    except FileNotFoundError:
        console.print(f"[red]❌ No se encontró persona1: {persona1_id}[/red]")
        return {"exitoso": False, "error": f"Persona1 no encontrada: {persona1_id}"}

    # Persona2 puede ser una persona real o "secretaria"
    if persona2_id.lower() == "secretaria":
        persona2 = None  # Usaremos el system prompt default de secretaria
        path2 = "secretaria_virtual (default)"
        nombre_p2 = "Secretaria Virtual"
    else:
        try:
            persona2, path2 = cargar_yaml(config.PERSONAS_DIR, persona2_id)
            nombre_p2 = persona2["nombre"]
        except FileNotFoundError:
            console.print(f"[red]❌ No se encontró persona2: {persona2_id}[/red]")
            return {"exitoso": False, "error": f"Persona2 no encontrada: {persona2_id}"}

    console.print(f"   Agente 1: [bold]{persona1['nombre']}[/bold] ({persona1['arquetipo']})")
    console.print(f"   Agente 2: [bold]{nombre_p2}[/bold]")
    console.print(f"   Max turnos: {max_turnos}")

    # ── Crear agentes ──────────────────────────────────────────────────────
    console.print("\n[cyan]🤖 Configurando agentes...[/cyan]")

    # Agent 1: es una persona sintética que quiere agendar
    rol_persona1 = f"Necesitás {persona1.get('metas_escenarios', [{}])[0].get('descripcion', 'agendar un turno')}."
    prompt1 = dialogue_agent.crear_system_prompt_persona(persona1, rol_persona1)
    agent1 = dialogue_agent.DialogueAgent(persona1["nombre"], prompt1)

    # Agent 2: secretaria o otra persona
    if persona2 is None:
        prompt2 = dialogue_agent.crear_system_prompt_secretaria()
        agent2 = dialogue_agent.DialogueAgent("Secretaria Virtual", prompt2)
    else:
        rol_persona2 = f"Tu rol es responder los pedidos que te haga {persona1['nombre']} de forma profesional."
        prompt2 = dialogue_agent.crear_system_prompt_persona(persona2, rol_persona2)
        agent2 = dialogue_agent.DialogueAgent(persona2["nombre"], prompt2)

    console.print("   ✅ Agentes listos")

    # ── Ejecutar diálogo ────────────────────────────────────────────────────
    console.print(f"\n[cyan]💬 Iniciando diálogo...{' (verbose)' if verbose else ''}[/cyan]\n")

    historial_agent1: list[dict] = []
    historial_agent2: list[dict] = []
    mensajes_diálogo: list[dict] = []  # Para reporte

    ultima_respuesta_agent2 = None
    ultima_respuesta_agent1 = None
    dialogo_finalizado = False

    for turno_num in range(1, max_turnos + 1):
        console.print(f"[dim]── Turno {turno_num}/{max_turnos} ──[/dim]")

        # ── Agent 1 genera ──────────────────────────────────────────────────
        try:
            mensaje_agent1 = await agent1.generar_mensaje(
                historial_agent1, ultima_respuesta_agent2
            )

            if "[FIN]" in mensaje_agent1:
                mensaje_agent1 = mensaje_agent1.replace("[FIN]", "").strip()

            console.print(f"👤 [bold cyan]{agent1.nombre}:[/bold cyan] {mensaje_agent1}")
            mensajes_diálogo.append({"agente": agent1.nombre, "mensaje": mensaje_agent1})

            # Actualizar historial del agent1 (su propio mensaje como assistant)
            historial_agent1.append({"role": "assistant", "content": mensaje_agent1})

            # El mensaje de agent1 se convierte en "input" para agent2
            ultima_respuesta_agent1 = mensaje_agent1

        except Exception as e:
            console.print(f"[red]❌ Error en {agent1.nombre}: {str(e)}[/red]")
            return {
                "exitoso": False,
                "error": f"Error generando mensaje de {agent1.nombre}: {str(e)}",
                "turnos_completados": turno_num
            }

        # ── Agent 2 genera ─────────────────────────────────────────────────
        try:
            mensaje_agent2 = await agent2.generar_mensaje(
                historial_agent2, ultima_respuesta_agent1
            )

            if "[FIN]" in mensaje_agent2:
                mensaje_agent2 = mensaje_agent2.replace("[FIN]", "").strip()
                dialogo_finalizado = True

            console.print(f"🤖 [bold blue]{agent2.nombre}:[/bold blue] {mensaje_agent2}")
            mensajes_diálogo.append({"agente": agent2.nombre, "mensaje": mensaje_agent2})

            # Actualizar historial del agent2
            historial_agent2.append({"role": "assistant", "content": mensaje_agent2})

            # El mensaje de agent2 se convierte en "input" para agent1
            ultima_respuesta_agent2 = mensaje_agent2

        except Exception as e:
            console.print(f"[red]❌ Error en {agent2.nombre}: {str(e)}[/red]")
            return {
                "exitoso": False,
                "error": f"Error generando mensaje de {agent2.nombre}: {str(e)}",
                "turnos_completados": turno_num
            }

        if dialogo_finalizado:
            console.print(f"\n[bold green]✅ Diálogo finalizado por {agent2.nombre}[/bold green]")
            break

        console.print()  # Salto de línea entre turnos

    # ── Resumen ──────────────────────────────────────────────────────────
    console.print("\n")
    console.rule("[bold cyan]📊 RESUMEN DEL DIÁLOGO[/bold cyan]")

    tabla = Table(title="Mensajes Intercambiados")
    tabla.add_column("Agente", style="cyan")
    tabla.add_column("Mensaje", style="white")

    for msg in mensajes_diálogo:
        tabla.add_row(msg["agente"], msg["mensaje"][:60] + "..." if len(msg["mensaje"]) > 60 else msg["mensaje"])

    console.print(tabla)

    console.print(Panel(
        f"""[bold]Agentes:[/bold] {agent1.nombre} ↔ {agent2.nombre}
[bold]Total turnos:[/bold] {turno_num}/{max_turnos}
[bold]Finalizado:[/bold] {'Sí ✅' if dialogo_finalizado else 'No ⏸️'}
[bold]Timestamp:[/bold] {datetime.now().isoformat()}""",
        title="Estadísticas",
        border_style="cyan"
    ))

    return {
        "exitoso": True,
        "agente1": agent1.nombre,
        "agente2": agent2.nombre,
        "turnos": turno_num,
        "finalizado": dialogo_finalizado,
        "mensajes": mensajes_diálogo,
        "timestamp": datetime.now().isoformat()
    }


async def main():
    parser = argparse.ArgumentParser(
        description="Diálogos orgánicos IA-to-IA — szoluciones"
    )
    parser.add_argument(
        "--persona1",
        required=True,
        help="ID de la primera persona (ej: 002 o laura)"
    )
    parser.add_argument(
        "--persona2",
        default="secretaria",
        help="ID de la segunda persona o 'secretaria' (default: secretaria)"
    )
    parser.add_argument(
        "--max-turnos",
        type=int,
        default=8,
        help="Máximo de turnos (default: 8)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Mostrar más detalles"
    )

    args = parser.parse_args()

    resultado = await ejecutar_dialogo(
        args.persona1,
        args.persona2,
        max_turnos=args.max_turnos,
        verbose=args.verbose
    )

    if resultado["exitoso"]:
        print(f"\n✅ Diálogo completado: {resultado['agente1']} ↔ {resultado['agente2']}")
    else:
        print(f"\n❌ Error: {resultado['error']}")


if __name__ == "__main__":
    asyncio.run(main())
