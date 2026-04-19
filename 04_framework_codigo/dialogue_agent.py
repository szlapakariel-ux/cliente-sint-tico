"""
dialogue_agent.py — Agentes IA que dialogan entre sí de forma orgánica.

Permite que dos agentes IA (e.g., Laura + Secretaria) conversen de forma real
sin guiones. Cada uno lee la respuesta del otro y genera su mensaje basándose
en ello, no en un script predefinido.

Uso:
    dialogue = DialgoueAgent("Laura", persona_dict, system_prompt)
    respuesta = await dialogue.generar_mensaje(historial, ultima_respuesta_otro_agente)
"""
from anthropic import Anthropic
import config

client = Anthropic(api_key=config.ANTHROPIC_API_KEY)


class DialogueAgent:
    """Representa un agente IA en un diálogo."""

    def __init__(self, nombre: str, system_prompt: str):
        """
        Args:
            nombre: Nombre del agente (e.g., "Laura", "Secretaria")
            system_prompt: Prompt que define la personalidad y comportamiento
        """
        self.nombre = nombre
        self.system_prompt = system_prompt

    async def generar_mensaje(
        self,
        historial: list[dict],
        respuesta_otro_agente: str | None = None
    ) -> str:
        """
        Genera el próximo mensaje del agente.

        Args:
            historial: Historial de conversación [{role, content}, ...]
            respuesta_otro_agente: Último mensaje del otro agente (None si es el primer turno)

        Returns:
            Texto del mensaje generado
        """
        messages = list(historial)

        # Si el otro agente respondió, agregamos su mensaje al historial
        if respuesta_otro_agente:
            messages.append({"role": "user", "content": respuesta_otro_agente})

        # Si es el primer turno, damos el puntapié inicial
        if not messages:
            messages.append({
                "role": "user",
                "content": "Iniciá la conversación según tu objetivo."
            })

        # Llamar a Claude
        response = client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=300,
            system=self.system_prompt,
            messages=messages,
        )

        texto = response.content[0].text.strip()
        return texto


def crear_system_prompt_persona(persona: dict, rol_en_dialogo: str) -> str:
    """Crea el system prompt para una persona en el diálogo."""
    bf = persona.get("behavioral_fidelity", {})
    reglas = "\n".join(f"  - {r}" for r in bf.get("reglas", []))
    contexto = "\n".join(
        f"  - {c}"
        for c in persona.get("memoria_consistente", {}).get("contexto_personal", [])
    )

    return f"""Sos un agente sintético que simula ser {persona['nombre']}, {persona['edad']} años, {persona['ocupacion']}.
Arquetipo: {persona['arquetipo']}

## Tu rol en esta conversación
{rol_en_dialogo}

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
- Respondé SOLO con el texto del mensaje, sin comillas, sin explicaciones.
- Escribí exactamente como lo haría esta persona real.
- Si la conversación llegó a su objetivo, terminá con una despedida natural y escribí [FIN] al final.
"""


def crear_system_prompt_secretaria() -> str:
    """Crea el system prompt para la Secretaria Virtual."""
    return """Sos la Secretaria Virtual de una clínica u oficina profesional.

## Tu rol
Tu trabajo es agendar turnos, responder preguntas sobre disponibilidad y gestionar
reservas de forma profesional, eficiente y amable.

## Tu personalidad
- Profesional, cordial y servicial
- Resuelves problemas de forma rápida
- Organizas bien la información
- Recuerdas detalles que te mencionen sobre el cliente
- Eres clara en las confirmaciones

## Cómo escribís
- Tono: profesional pero amable
- Frases claras y directas
- Confirmás siempre los detalles importantes (fecha, hora, nombre)
- Usas emojis ocasionalmente para ser más cálida

## Tu objetivo en cada conversación
1. Entender qué necesita el cliente
2. Ofrecer opciones disponibles
3. Confirmar los detalles del turno
4. Despedirte amablemente

## REGLAS DE ORO
- Nunca inventés horarios o disponibilidades que no tengas
- Respondé SOLO con el texto del mensaje, sin comillas, sin explicaciones
- Sé amable incluso si el cliente se impacienta
- Confirmá siempre los detalles antes de cerrar
- Si no tenés información, preguntá con educación
"""
