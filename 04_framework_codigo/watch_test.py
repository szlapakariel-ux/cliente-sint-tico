#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
watch_test.py — Ejecuta un test y abre la interfaz del celular en tiempo real

Uso:
    python watch_test.py --persona 001 --escenario secretaria_agendar_turno_simple

El script:
1. Inicia un servidor HTTP en background
2. Abre http://localhost:8000/phone.html en el navegador
3. Ejecuta el test
4. La interfaz muestra la conversación en tiempo real
"""
import sys
import os
import subprocess
import time
import webbrowser
import threading

def start_http_server():
    """Inicia servidor HTTP en background"""
    os.chdir(os.path.join(os.path.dirname(__file__), 'dashboard'))
    subprocess.Popen(
        [sys.executable, '-m', 'http.server', '8000'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(1)

def open_browser():
    """Abre el navegador con la interfaz"""
    print("\n📱 Abriendo interfaz de celular en el navegador...")
    webbrowser.open('http://localhost:8000/phone.html')
    time.sleep(2)

def run_test(persona, escenario):
    """Ejecuta el test"""
    print(f"\n🧪 Iniciando test: {persona} × {escenario}")
    print("📡 Puedes ver la conversación en tiempo real en la interfaz del celular\n")

    # Import después de cambiar directorio
    os.chdir(os.path.dirname(__file__))

    # Arreglar encoding para Windows
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

    sys.argv = ['test', '--persona', persona, '--escenario', escenario]

    import run_test
    run_test.main()

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Ejecutar test con vista de celular en tiempo real"
    )
    parser.add_argument("--persona", required=True, help="ID de persona")
    parser.add_argument("--escenario", required=True, help="ID de escenario")

    args = parser.parse_args()

    print("\n" + "="*80)
    print("🚀 AGENTE TESTER — VISTA DE CELULAR EN TIEMPO REAL")
    print("="*80)

    # Iniciar servidor en background
    print("\n⚙️  Iniciando servidor HTTP...")
    start_http_server()

    # Abrir navegador
    print("✅ Servidor iniciado en http://localhost:8000")
    open_browser()

    # Ejecutar test
    try:
        run_test(args.persona, args.escenario)
    except KeyboardInterrupt:
        print("\n\n⏸️  Test interrumpido por el usuario")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
    finally:
        print("\n✅ Test finalizado")

if __name__ == "__main__":
    main()
