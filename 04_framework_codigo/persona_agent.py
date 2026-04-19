"""
persona_agent.py — Motor LLM que encarna una persona sintética.

Usa GPT (OpenAI) para generar mensajes que sean fieles a la personalidad,
el tono y las reglas de comportamiento definidas en el YAML de la persona.
"""
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)


def _construir_system_prompt(persona: dict, escenario: dict) -> str:
    """
    Construye el system prompt de Claude a partir del YAML de la persona.
    """
    bf = persona.get("behavioral_fidelity", {})
    reglas = "\n".join(f"  - {r}" for r in bf.get("reglas", []))
    contexto = "\n".join(
        f"  - {c}"
        for c in persona.get("memoria_consistente", {}).get("contexto_personal", [])
    )
    objetivo = escenario.get("flujo_conversacional", {}).get("objetivo", "")
    instruccion = escenario.get("flujo_conversacional", {}).get("instruccion_para_llm", "")

    return f"""Sos un agente sintético que simula ser {persona['nombre']}, {persona['edad']} años, {persona['ocupacion']}.
Arquetipo: {persona['arquetipo']}

## Tu objetivo en esta conversación
{objetivo}

## Instrucciones específicas
{instruccion}

## Tu personalidad
{persona.get('perfil_psicologico', {}).get('personalidad', '')}
Nivel técnico: {persona.get('perfil_psicologico', {}).get('nivel_tecnico', '')}
Tolerancia a errores: {persona.get('perfil_psicologico', {}).get('tolerancia_errores', '')}

## Cómo escribís (fidelidad de comportamiento)
Tono: {bf.get('tono', '')}
Reglas:
{reglas}

## Tu contexto personal (lo que ya "sabés" de vos mismo)
{contexto}

## REGLAS DE ORO
- Nunca rompas el personaje.
- Nunca expliques que sos una IA.
- Respondé SOLO con el texto del mensaje de WhatsApp, sin comillas, sin explicaciones.
- Escribí exactamente como lo haría esta persona real.
- Si la conversación llegó a su objetivo, terminá con una despedida natural y escribí [FIN] al final.
"""


async def generar_turno(
    persona: dict,
    escenario: dict,
    historial: list[dict],
    respuesta_bot: str | None = None,
) -> str:
    """
    Genera el próximo mensaje de la persona sintética.

    Args:
        persona: dict cargado del YAML de persona
        escenario: dict cargado del YAML de escenario
        historial: lista de {role, content} acumulados en la conversación
        respuesta_bot: último mensaje del bot (None en el primer turno)

    Returns:
        Texto del mensaje generado, o "[FIN]" si la conversación terminó.
    """
    system = _construir_system_prompt(persona, escenario)

    # Construimos el historial para Claude
    messages = list(historial)  # copia para no mutar el original

    if respuesta_bot:
        messages.append({"role": "user", "content": f"[Respuesta del bot]: {respuesta_bot}"})

    # Si es el primer turno, damos el puntapié inicial
    if not messages:
        messages.append({
            "role": "user",
            "content": "Iniciá la conversación con la secretaria virtual según tu objetivo."
        })

    # Armamos los mensajes para OpenAI (system + historial)
    messages_openai = [{"role": "system", "content": system}] + messages

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        max_tokens=300,
        messages=messages_openai,
    )

    texto = response.choices[0].message.content.strip()
    return texto
