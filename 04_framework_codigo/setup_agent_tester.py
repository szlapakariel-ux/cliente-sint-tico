"""
setup_agent_tester.py — Script de setup e inicialización del agente tester.

Ejecutar:
    python setup_agent_tester.py
"""
import os
import sys
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from dotenv import load_dotenv, set_key

console = Console()

def validar_entorno():
    """Valida que el entorno esté correctamente configurado."""
    console.print("[cyan]🔍 Validando configuración del entorno...\n")

    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)

    requeridos = {
        "BASE_URL": "URL del servidor (ej: https://secretaria.szoluciones.com)",
        "ADMIN_EMAIL": "Email del admin (ej: admin@test.szoluciones.com)",
        "ADMIN_PASSWORD": "Contraseña del admin",
        "ANTHROPIC_API_KEY": "Clave API de Anthropic",
    }

    missing = []

    for var, descripcion in requeridos.items():
        valor = os.getenv(var)
        if valor:
            console.print(f"[green]✅[/green] {var}: {'*' * 8}...{valor[-8:] if len(valor) > 8 else valor}")
        else:
            console.print(f"[yellow]⚠️[/yellow]  {var}: [red]NO CONFIGURADO[/red]")
            missing.append(var)

    console.print()

    if missing:
        console.print(Panel(
            f"[yellow]Faltan {len(missing)} variables de entorno:\n" +
            "\n".join(f"  • {v}" for v in missing),
            title="Configuración Incompleta",
            border_style="yellow"
        ))

        if Confirm.ask("¿Deseas configurarlas ahora?", default=True):
            for var in missing:
                if var == "ANTHROPIC_API_KEY":
                    console.print(
                        "\n[cyan]📌 Obtén tu clave en: https://console.anthropic.com/account/keys")
                    valor = Prompt.ask(f"  Ingresa {var}", password=True)
                else:
                    valor = Prompt.ask(f"  Ingresa {var}")

                set_key(env_path, var, valor)
                console.print(f"  [green]✅ Guardado")

            console.print("\n[green]✨ Entorno configurado correctamente")
        else:
            console.print("[red]❌ No se pueden ejecutar tests sin configuración")
            return False
    else:
        console.print("[green]✅ Todas las variables están configuradas")

    return True


def validar_dependencias():
    """Verifica que las dependencias estén instaladas."""
    console.print("\n[cyan]📦 Validando dependencias...\n")

    try:
        import anthropic
        console.print("[green]✅[/green] anthropic")
    except ImportError:
        console.print("[red]❌[/red] anthropic (ejecuta: pip install -r requirements.txt)")
        return False

    try:
        import httpx
        console.print("[green]✅[/green] httpx")
    except ImportError:
        console.print("[red]❌[/red] httpx")
        return False

    try:
        import yaml
        console.print("[green]✅[/green] pyyaml")
    except ImportError:
        console.print("[red]❌[/red] pyyaml")
        return False

    try:
        import rich
        console.print("[green]✅[/green] rich")
    except ImportError:
        console.print("[red]❌[/red] rich")
        return False

    console.print("\n[green]✅ Todas las dependencias instaladas")
    return True


def validar_estructura():
    """Verifica que los directorios existan."""
    console.print("\n[cyan]📁 Validando estructura de directorios...\n")

    dirs_requeridos = {
        "02_personas_sinteticas": "Personas sintéticas YAML",
        "03_escenarios_de_test": "Escenarios YAML",
        "05_reportes_qa": "Reportes de QA",
    }

    root = Path(__file__).parent.parent
    todos_ok = True

    for dir_name, descripcion in dirs_requeridos.items():
        dir_path = root / dir_name
        if dir_path.exists():
            archivo_count = len(list(dir_path.glob("*.yaml"))) + len(list(dir_path.glob("*.md")))
            console.print(f"[green]✅[/green] {dir_name} ({archivo_count} archivos)")
        else:
            console.print(f"[red]❌[/red] {dir_name} (NO EXISTE)")
            todos_ok = False

    if todos_ok:
        console.print("\n[green]✅ Estructura correcta")
    else:
        console.print("\n[red]❌ Faltan directorios")

    return todos_ok


def test_conexion():
    """Prueba la conexión a la API."""
    console.print("\n[cyan]🌐 Probando conexión a la API...\n")

    import asyncio
    import httpx
    from config import BASE_URL, ADMIN_EMAIL, ADMIN_PASSWORD

    async def probar():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{BASE_URL}/health", timeout=5)
                if response.status_code == 200:
                    console.print(f"[green]✅[/green] API accesible: {BASE_URL}")
                    return True
                else:
                    console.print(f"[yellow]⚠️[/yellow]  API responde con HTTP {response.status_code}")
                    return True
        except Exception as e:
            console.print(f"[red]❌[/red] Error de conexión: {e}")
            return False

    resultado = asyncio.run(probar())
    return resultado


def crear_batch_ejemplo():
    """Crea un archivo batch de ejemplo."""
    console.print("\n[cyan]📋 Creando batch de ejemplo...\n")

    batch = {
        "nombre": "Test Básico",
        "descripcion": "Ejecuta un test con la primera persona",
        "tests": [
            {"persona": "001", "escenario": "secretaria_agendar_turno_simple"}
        ]
    }

    batch_path = Path(__file__).parent / "batch_ejemplo.json"

    import json
    with open(batch_path, "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)

    console.print(f"[green]✅[/green] Batch de ejemplo: {batch_path.name}")
    console.print(f"  Uso: python test_orchestrator.py --batch {batch_path.name}")

    return batch_path


def main():
    console.print(Panel(
        "[bold cyan]🤖 AGENTE TESTER PROFESIONAL[/bold cyan]\n"
        "[dim]Setup e inicialización del framework[/dim]",
        border_style="cyan",
    ))

    # Validaciones
    todo_ok = True

    if not validar_entorno():
        todo_ok = False

    if not validar_dependencias():
        todo_ok = False

    if not validar_estructura():
        todo_ok = False

    # Test conexión (opcional, solo si todo lo anterior está OK)
    if todo_ok:
        test_conexion()
        crear_batch_ejemplo()

    # Resumen final
    console.print("\n")
    if todo_ok:
        console.print(Panel(
            "[green]✅ CONFIGURACIÓN COMPLETADA[/green]\n\n"
            "[cyan]Próximos pasos:[/cyan]\n"
            "  1. Ejecutar un test individual:\n"
            "     python run_test.py --persona 001 --escenario secretaria_agendar_turno_simple\n\n"
            "  2. Ejecutar múltiples tests:\n"
            "     python test_orchestrator.py --personas 001,002,003 --escenario secretaria_agendar_turno_simple\n\n"
            "  3. Ejecutar todas las personas:\n"
            "     python test_orchestrator.py --todas-personas --escenario secretaria_agendar_turno_simple\n\n"
            "  4. Ejecutar un batch predefinido:\n"
            "     python test_orchestrator.py --batch batch_ejemplo.json",
            border_style="green",
        ))
        sys.exit(0)
    else:
        console.print(Panel(
            "[red]❌ CONFIGURACIÓN INCOMPLETA[/red]\n\n"
            "Resuelve los errores arriba e intenta nuevamente.",
            border_style="red",
        ))
        sys.exit(1)


if __name__ == "__main__":
    main()
