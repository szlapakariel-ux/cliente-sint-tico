"""
config.py — Configuración central del framework.
Lee variables de entorno desde .env
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar .env desde la carpeta del framework
load_dotenv(Path(__file__).parent / ".env")

# ── URLs ──────────────────────────────────────────────────────────────────────
BASE_URL: str = os.getenv("BASE_URL", "https://secretaria.szoluciones.com")

# ── Credenciales admin ────────────────────────────────────────────────────────
ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "")
ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "")

# ── LLM Provider ──────────────────────────────────────────────────────────────
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL: str = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "anthropic")  # anthropic | openai

# ── WhatsApp / Meta ───────────────────────────────────────────────────────────
META_PHONE_NUMBER_ID: str = os.getenv("META_PHONE_NUMBER_ID", "")
META_APP_SECRET: str      = os.getenv("META_APP_SECRET", "")
META_DISPLAY_PHONE: str   = os.getenv("META_DISPLAY_PHONE", "")

# ── Comportamiento ────────────────────────────────────────────────────────────
WEBHOOK_WAIT_SECONDS: int = int(os.getenv("WEBHOOK_WAIT_SECONDS", "3"))

# ── Rutas del proyecto ────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).parent.parent
PERSONAS_DIR = ROOT_DIR / "02_personas_sinteticas"
ESCENARIOS_DIR = ROOT_DIR / "03_escenarios_de_test"
REPORTES_DIR = ROOT_DIR / "05_reportes_qa"

# ── Validación al importar ────────────────────────────────────────────────────
def validar_config() -> list[str]:
    """Retorna lista de errores de configuración encontrados."""
    errores = []
    if not ADMIN_EMAIL:
        errores.append("Falta ADMIN_EMAIL en .env")
    if not ADMIN_PASSWORD:
        errores.append("Falta ADMIN_PASSWORD en .env")
    if not OPENAI_API_KEY:
        errores.append("Falta OPENAI_API_KEY en .env")
    return errores
