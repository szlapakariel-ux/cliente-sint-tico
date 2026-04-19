"""
setup_claude.py — Configura Anthropic Claude como LLM provider.

Uso:
    python setup_claude.py
"""
import os
from pathlib import Path
from dotenv import load_dotenv, set_key
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel

console = Console()

def main():
    env_path = Path(__file__).parent / ".env"

    console.print(Panel(
        "[cyan]🤖 Configurando Anthropic Claude como LLM Provider[/cyan]",
        border_style="cyan",
    ))

    console.print("\n[cyan]Opciones:[/cyan]")
    console.print("  1️⃣  Usar mi clave de Anthropic (RECOMENDADO)")
    console.print("  2️⃣  Mantener OpenAI por ahora")
    console.print()

    option = Prompt.ask("Selecciona", choices=["1", "2"], default="1")

    if option == "1":
        console.print("\n[cyan]Para obtener tu clave:[/cyan]")
        console.print("  👉 https://console.anthropic.com/account/keys")
        console.print()

        api_key = Prompt.ask("Ingresa tu ANTHROPIC_API_KEY", password=True)

        if not api_key.startswith("sk-ant-"):
            console.print("[yellow]⚠️  Advertencia: La clave debe comenzar con 'sk-ant-'")

        # Actualizar .env
        set_key(env_path, "ANTHROPIC_API_KEY", api_key)
        set_key(env_path, "CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
        set_key(env_path, "LLM_PROVIDER", "anthropic")

        console.print("\n[green]✅ Claude configurado como LLM provider[/green]")
        console.print("   [dim]CLAUDE_MODEL=claude-3-5-sonnet-20241022[/dim]")

    else:
        set_key(env_path, "LLM_PROVIDER", "openai")
        console.print("\n[green]✅ Mantening OpenAI[/green]")

    console.print("\n[cyan]✨ Configuración completada[/cyan]")
    console.print("   Próximo paso: python setup_agent_tester.py")


if __name__ == "__main__":
    main()
