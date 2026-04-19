"""
cli.py — CLI principal del agente tester.

Punto de entrada unificado para todas las operaciones:
- Setup
- Tests individuales
- Batch paralelos
- Configuración

Uso:
    python cli.py setup                 # Configuración inicial
    python cli.py test --persona 001 --escenario ESC-001
    python cli.py batch --all --escenario ESC-001
    python cli.py batch --ids 001,002,003 --escenario ESC-001
"""
import asyncio
import sys
import subprocess
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt
import argparse

console = Console()

def cmd_setup():
    """Ejecuta setup completo."""
    console.print("[cyan]🔧 Iniciando setup del agente tester...[/cyan]\n")

    # Primero, setup de Claude
    console.print("[yellow]1. Configurando LLM provider[/yellow]")
    subprocess.run([sys.executable, "setup_claude.py"], check=False)

    # Luego, validación general
    console.print("\n[yellow]2. Validando entorno[/yellow]")
    subprocess.run([sys.executable, "setup_agent_tester.py"], check=False)

    console.print("\n[green]✅ Setup completado[/green]")
    console.print("   Próximo paso: python cli.py test --persona 001 --escenario secretaria_agendar_turno_simple")


def cmd_test(persona: str, escenario: str):
    """Ejecuta un test individual."""
    console.print(f"[cyan]▶ Ejecutando test: {persona} × {escenario}[/cyan]\n")
    subprocess.run(
        [sys.executable, "run_test.py", "--persona", persona, "--escenario", escenario],
        check=False
    )


def cmd_batch(
    personas: list[str] | None = None,
    escenario: str | None = None,
    max_concurrentes: int = 3,
    guardar_resumen: str | None = None,
    batch_file: str | None = None,
):
    """Ejecuta múltiples tests."""
    args = [sys.executable, "test_orchestrator.py"]

    if batch_file:
        args.extend(["--batch", batch_file])
    elif personas:
        if personas == ["all"]:
            args.append("--todas-personas")
        else:
            args.extend(["--personas", ",".join(personas)])

        if escenario:
            args.extend(["--escenario", escenario])
        else:
            console.print("[red]❌ --escenario es requerido")
            sys.exit(1)
    else:
        console.print("[red]❌ Especifica --personas, --batch, o --all")
        sys.exit(1)

    if max_concurrentes:
        args.extend(["--max-concurrentes", str(max_concurrentes)])

    if guardar_resumen:
        args.extend(["--guardar-resumen", guardar_resumen])

    console.print(f"[cyan]▶ Ejecutando batch: {' '.join(args[2:])}[/cyan]\n")
    subprocess.run(args, check=False)


def cmd_list_personas():
    """Lista las personas sintéticas disponibles."""
    import yaml
    import config

    console.print("[cyan]📋 Personas Sintéticas Disponibles[/cyan]\n")

    personas = sorted(config.PERSONAS_DIR.glob("*.yaml"))

    from rich.table import Table
    tabla = Table(title="Personas")
    tabla.add_column("ID", style="cyan")
    tabla.add_column("Nombre", style="magenta")
    tabla.add_column("Edad", style="dim")
    tabla.add_column("Arquetipo", style="green")
    tabla.add_column("Nivel Técnico", style="yellow")

    for archivo in personas:
        with open(archivo, encoding="utf-8") as f:
            datos = yaml.safe_load(f)

        id_persona = datos.get("id", archivo.stem)
        tabla.add_row(
            id_persona,
            datos.get("nombre", "—"),
            str(datos.get("edad", "—")),
            datos.get("arquetipo", "—"),
            datos.get("perfil_psicologico", {}).get("nivel_tecnico", "—"),
        )

    console.print(tabla)


def cmd_list_escenarios():
    """Lista los escenarios disponibles."""
    import yaml
    import config

    console.print("[cyan]📋 Escenarios Disponibles[/cyan]\n")

    escenarios = sorted(config.ESCENARIOS_DIR.glob("*.yaml"))

    from rich.table import Table
    tabla = Table(title="Escenarios")
    tabla.add_column("ID", style="cyan")
    tabla.add_column("Nombre", style="magenta")
    tabla.add_column("Objetivo", style="dim")

    for archivo in escenarios:
        with open(archivo, encoding="utf-8") as f:
            datos = yaml.safe_load(f)

        id_escenario = datos.get("id", archivo.stem)
        tabla.add_row(
            id_escenario,
            datos.get("nombre", "—"),
            datos.get("flujo_conversacional", {}).get("objetivo", "—")[:40],
        )

    console.print(tabla)


def cmd_clean_reports():
    """Limpia reportes antiguos."""
    import config
    from datetime import datetime, timedelta

    reportes = list(config.REPORTES_DIR.glob("*.md"))
    if not reportes:
        console.print("[yellow]ℹ️  No hay reportes para limpiar")
        return

    from rich.prompt import Confirm

    console.print(f"[cyan]Encontrados {len(reportes)} reportes[/cyan]")

    for reporte in sorted(reportes)[-5:]:
        console.print(f"  {reporte.name}")

    if Confirm.ask("¿Eliminar todos?", default=False):
        for reporte in reportes:
            reporte.unlink()
        console.print(f"[green]✅ {len(reportes)} reportes eliminados[/green]")


def main():
    parser = argparse.ArgumentParser(
        description="🤖 Agente Tester Profesional — CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python cli.py setup
  python cli.py test --persona 001 --escenario secretaria_agendar_turno_simple
  python cli.py batch --ids 001,002 --escenario secretaria_agendar_turno_simple
  python cli.py batch --all --escenario secretaria_agendar_turno_simple
  python cli.py list personas
  python cli.py list escenarios
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Comando a ejecutar")

    # Setup
    subparsers.add_parser("setup", help="Configuración inicial")

    # Test individual
    test_parser = subparsers.add_parser("test", help="Ejecutar un test individual")
    test_parser.add_argument("--persona", required=True, help="ID de persona")
    test_parser.add_argument("--escenario", required=True, help="ID de escenario")

    # Batch
    batch_parser = subparsers.add_parser("batch", help="Ejecutar múltiples tests")
    batch_group = batch_parser.add_mutually_exclusive_group(required=True)
    batch_group.add_argument("--ids", help="IDs de personas (001,002,003)")
    batch_group.add_argument("--all", action="store_true", help="Todas las personas")
    batch_group.add_argument("--file", help="Archivo JSON de batch")
    batch_parser.add_argument("--escenario", help="ID de escenario (no requerido si usa --file)")
    batch_parser.add_argument("--max-concurrentes", type=int, default=3)
    batch_parser.add_argument("--guardar-resumen", help="Ruta de salida para resumen JSON")

    # List
    list_parser = subparsers.add_parser("list", help="Listar recursos")
    list_parser.add_argument("resource", choices=["personas", "escenarios"], help="Qué listar")

    # Clean
    subparsers.add_parser("clean", help="Limpiar reportes")

    args = parser.parse_args()

    if not args.command:
        console.print("[cyan]🤖 Agente Tester Profesional[/cyan]\n")
        console.print("Usa: python cli.py COMANDO [opciones]\n")
        console.print("[cyan]Comandos disponibles:[/cyan]")
        console.print("  setup           - Configuración inicial")
        console.print("  test            - Ejecutar test individual")
        console.print("  batch           - Ejecutar múltiples tests")
        console.print("  list            - Listar personas/escenarios")
        console.print("  clean           - Limpiar reportes")
        console.print("\nUsa: python cli.py COMANDO --help para más detalles")
        sys.exit(0)

    if args.command == "setup":
        cmd_setup()
    elif args.command == "test":
        cmd_test(args.persona, args.escenario)
    elif args.command == "batch":
        personas = args.ids.split(",") if args.ids else (["all"] if args.all else None)
        cmd_batch(
            personas=personas,
            escenario=args.escenario,
            max_concurrentes=args.max_concurrentes,
            guardar_resumen=args.guardar_resumen,
            batch_file=args.file,
        )
    elif args.command == "list":
        if args.resource == "personas":
            cmd_list_personas()
        elif args.resource == "escenarios":
            cmd_list_escenarios()
    elif args.command == "clean":
        cmd_clean_reports()


if __name__ == "__main__":
    main()
