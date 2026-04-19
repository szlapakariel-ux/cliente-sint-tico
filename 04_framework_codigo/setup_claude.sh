#!/bin/bash

# setup_claude.sh — Configura Anthropic Claude como LLM provider

set -e

ENV_FILE="$(cd "$(dirname "$0")" && pwd)/.env"

echo "🤖 Configurando Anthropic Claude..."
echo ""
echo "Opciones:"
echo "1. Usar mi clave de Anthropic"
echo "2. Mantener OpenAI por ahora"
echo ""
read -p "Selecciona (1 o 2): " option

if [ "$option" = "1" ]; then
    echo ""
    echo "Para obtener tu clave:"
    echo "👉 https://console.anthropic.com/account/keys"
    echo ""
    read -sp "Ingresa tu clave de Anthropic (ANTHROPIC_API_KEY): " api_key
    echo ""

    # Actualizar .env
    if grep -q "ANTHROPIC_API_KEY" "$ENV_FILE"; then
        # Reemplazar línea existente
        sed -i.bak "s/^ANTHROPIC_API_KEY=.*/ANTHROPIC_API_KEY=$api_key/" "$ENV_FILE"
    else
        # Agregar nueva línea
        echo "ANTHROPIC_API_KEY=$api_key" >> "$ENV_FILE"
    fi

    # Cambiar provider a anthropic
    if grep -q "^LLM_PROVIDER=" "$ENV_FILE"; then
        sed -i.bak "s/^LLM_PROVIDER=.*/LLM_PROVIDER=anthropic/" "$ENV_FILE"
    else
        echo "LLM_PROVIDER=anthropic" >> "$ENV_FILE"
    fi

    echo "✅ Claude configurado como LLM provider"
    echo "   CLAUDE_MODEL=claude-3-5-sonnet-20241022"

elif [ "$option" = "2" ]; then
    echo "✅ Mantening OpenAI"
    if grep -q "^LLM_PROVIDER=" "$ENV_FILE"; then
        sed -i.bak "s/^LLM_PROVIDER=.*/LLM_PROVIDER=openai/" "$ENV_FILE"
    else
        echo "LLM_PROVIDER=openai" >> "$ENV_FILE"
    fi
else
    echo "❌ Opción inválida"
    exit 1
fi

echo ""
echo "✨ Configuración completada. Próximo paso:"
echo "   python setup_agent_tester.py"
