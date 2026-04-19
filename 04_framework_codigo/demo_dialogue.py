"""
demo_dialogue.py — Demostración simple de diálogo IA-to-IA.

Ejemplo de uso:
    python demo_dialogue.py

Este script ejecuta un diálogo real entre Laura y una Secretaria Virtual.
Laura quiere agendar un turno, Secretaria lo gestiona. Sin guiones, sin scripts.
"""
import asyncio
import sys
from rich.console import Console

import config
import run_dialogue

console = Console()


async def main():
    console.print("\n[bold cyan]═══════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]🤖 DEMOSTRACIÓN: Diálogo Orgánico IA-to-IA[/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════════════════[/bold cyan]\n")

    # Validar config
    errores = config.validar_config()
    if errores:
        console.print("[bold red]❌ Errores de configuración:[/bold red]")
        for e in errores:
            console.print(f"   • {e}")
        console.print("\n[yellow]💡 Tip: Asegúrate de tener ANTHROPIC_API_KEY en .env[/yellow]")
        sys.exit(1)

    console.print("[cyan]✅ Configuración validada[/cyan]\n")

    # Ejecutar diálogo
    console.print("[bold]Parámetros:[/bold]")
    console.print("   • Agente 1: Laura (Diseñadora Freelance, impaciente)")
    console.print("   • Agente 2: Secretaria Virtual (Profesional, eficiente)")
    console.print("   • Objetivo: Laura quiere agendar un turno")
    console.print("   • Max turnos: 6\n")

    resultado = await run_dialogue.ejecutar_dialogo(
        persona1_id="002",  # Laura
        persona2_id="secretaria",  # Secretaria Virtual default
        max_turnos=6,
        verbose=True
    )

    # Mostrar resultado final
    if resultado["exitoso"]:
        console.print("\n[bold green]✅ Diálogo completado exitosamente[/bold green]")
        console.print(f"   Turnos: {resultado['turnos']}")
        console.print(f"   Finalizado por: {'Sí ✅' if resultado['finalizado'] else 'No (máx turnos alcanzado)'}")
    else:
        console.print(f"\n[bold red]❌ Error: {resultado['error']}[/bold red]")
        if "turnos_completados" in resultado:
            console.print(f"   Turnos completados: {resultado['turnos_completados']}")

    console.print("\n[cyan]═════════════════════════════════════════════════════[/cyan]\n")


if __name__ == "__main__":
    asyncio.run(main())
