"""
test_orchestrator.py — Agente que ejecuta múltiples tests en paralelo.

Uso:
    python test_orchestrator.py --personas 001,002,003 --escenario ESC-001
    python test_orchestrator.py --todas-personas --escenario ESC-001
    python test_orchestrator.py --batch batch_config.json
"""
import asyncio
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn

import config
import run_test
import reporter

console = Console()


class TestOrchestrator:
    def __init__(self):
        self.resultados = []
        self.inicio = datetime.now()

    async def ejecutar_test_seguro(self, persona_id: str, escenario_id: str) -> dict:
        """Ejecuta un test con manejo de errores."""
        try:
            resultado = await run_test.ejecutar_test(persona_id, escenario_id)
            return {
                "persona_id": persona_id,
                "escenario_id": escenario_id,
                "resultado": resultado["resultado"],
                "motivo": resultado["motivo"],
                "exitoso": resultado["resultado"] in ["PASS"],
                "error": None
            }
        except Exception as e:
            console.print(f"[red]❌ Error en test {persona_id}×{escenario_id}: {str(e)}")
            return {
                "persona_id": persona_id,
                "escenario_id": escenario_id,
                "resultado": "ERROR",
                "motivo": str(e),
                "exitoso": False,
                "error": str(e)
            }

    async def ejecutar_batch(self, tests: list[dict], max_concurrentes: int = 3) -> list[dict]:
        """
        Ejecuta un lote de tests en paralelo.

        Args:
            tests: Lista de {"persona": "001", "escenario": "ESC-001"}
            max_concurrentes: Cantidad máxima de tests simultáneos
        """
        console.print(f"\n[cyan]🚀 Ejecutando {len(tests)} tests en paralelo (máx {max_concurrentes} simultáneos)...")

        semaforo = asyncio.Semaphore(max_concurrentes)

        async def ejecutar_con_semaforo(test):
            async with semaforo:
                with console.status(f"[cyan]▶ Test: {test['persona']} × {test['escenario']}"):
                    resultado = await self.ejecutar_test_seguro(test["persona"], test["escenario"])
                    self.resultados.append(resultado)
                    return resultado

        # Ejecutar todos los tests
        tareas = [ejecutar_con_semaforo(t) for t in tests]
        await asyncio.gather(*tareas)

        return self.resultados

    def mostrar_resumen(self):
        """Muestra un resumen visual de los resultados."""
        total = len(self.resultados)
        exitosos = sum(1 for r in self.resultados if r["exitoso"])
        fallos = sum(1 for r in self.resultados if not r["exitoso"] and r["error"] is None)
        errores = sum(1 for r in self.resultados if r["error"] is not None)

        duracion = (datetime.now() - self.inicio).total_seconds()

        console.print("\n")
        console.rule("[bold cyan]📊 RESUMEN DE EJECUCIÓN[/bold cyan]")

        # Tabla de resultados
        tabla = Table(title="Resultados por Test")
        tabla.add_column("Persona", style="cyan")
        tabla.add_column("Escenario", style="magenta")
        tabla.add_column("Resultado", style="green")
        tabla.add_column("Detalle", style="dim")

        for r in self.resultados:
            emoji = "✅" if r["exitoso"] else ("⚠️" if r["error"] else "❌")
            tabla.add_row(
                r["persona_id"],
                r["escenario_id"],
                f"{emoji} {r['resultado']}",
                r["motivo"][:50] if r["motivo"] else "—"
            )

        console.print(tabla)

        # Estadísticas
        console.print(Panel(
            f"""[bold]Total Tests:[/bold] {total}
[green]✅ Exitosos:[/green] {exitosos} ({exitosos*100//total if total else 0}%)
[red]❌ Fallos:[/red] {fallos}
[yellow]⚠️ Errores:[/yellow] {errores}
[cyan]⏱️ Duración:[/cyan] {duracion:.1f}s
[cyan]⚡ Velocidad:[/cyan] {total/duracion:.1f} tests/s""",
            title="Estadísticas",
            border_style="cyan"
        ))

    def guardar_resumen_json(self, ruta: Path | str):
        """Guarda un resumen JSON detallado."""
        ruta = Path(ruta)
        ruta.parent.mkdir(parents=True, exist_ok=True)

        resumen = {
            "timestamp": self.inicio.isoformat(),
            "total_tests": len(self.resultados),
            "exitosos": sum(1 for r in self.resultados if r["exitoso"]),
            "duracion_segundos": (datetime.now() - self.inicio).total_seconds(),
            "tests": self.resultados
        }

        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(resumen, f, ensure_ascii=False, indent=2)

        console.print(f"\n💾 Resumen guardado: {ruta}")


async def main():
    parser = argparse.ArgumentParser(
        description="Orquestador de tests con clientes sintéticos — szoluciones"
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--personas",
        help="IDs de personas separadas por coma (ej: 001,002,003)"
    )
    group.add_argument(
        "--todas-personas",
        action="store_true",
        help="Ejecutar todas las personas definidas"
    )
    group.add_argument(
        "--batch",
        help="Ruta a archivo JSON con configuración de batch"
    )

    parser.add_argument(
        "--escenario",
        required=False,
        help="ID del escenario (requerido si no usa --batch)"
    )
    parser.add_argument(
        "--max-concurrentes",
        type=int,
        default=3,
        help="Máximo de tests simultáneos (default: 3)"
    )
    parser.add_argument(
        "--guardar-resumen",
        help="Ruta donde guardar resumen JSON (ej: resumen.json)"
    )

    args = parser.parse_args()

    # Determinar tests a ejecutar
    tests = []

    if args.batch:
        # Cargar desde JSON
        with open(args.batch, "r", encoding="utf-8") as f:
            batch = json.load(f)
            tests = batch.get("tests", [])
    else:
        # Construir a partir de --personas y --escenario
        if not args.escenario:
            console.print("[red]❌ --escenario es requerido si no usas --batch")
            sys.exit(1)

        personas_ids = []

        if args.todas_personas:
            # Buscar todas las personas
            for archivo in config.PERSONAS_DIR.glob("*.yaml"):
                id_persona = archivo.stem.split("_", 1)[0]  # "001_juan..." → "001"
                personas_ids.append(id_persona)
            console.print(f"[cyan]Found {len(personas_ids)} personas")
        else:
            personas_ids = args.personas.split(",")

        tests = [
            {"persona": pid.strip(), "escenario": args.escenario}
            for pid in personas_ids
        ]

    if not tests:
        console.print("[red]❌ No hay tests para ejecutar")
        sys.exit(1)

    # Ejecutar
    orquestador = TestOrchestrator()
    await orquestador.ejecutar_batch(tests, max_concurrentes=args.max_concurrentes)

    # Mostrar resultados
    orquestador.mostrar_resumen()

    if args.guardar_resumen:
        orquestador.guardar_resumen_json(args.guardar_resumen)

    # Exit code basado en resultados
    exitosos = sum(1 for r in orquestador.resultados if r["exitoso"])
    total = len(orquestador.resultados)

    if exitosos == total:
        console.print("\n[green]✅ Todos los tests pasaron[/green]")
        sys.exit(0)
    else:
        console.print(f"\n[red]❌ {total - exitosos} test(s) fallaron[/red]")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
