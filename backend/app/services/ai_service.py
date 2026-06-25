import json
import anthropic
from app.core.config import get_settings
from app.models.mention import MentionModel, Sentiment, Intent

settings = get_settings()
_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

ANALYSIS_SYSTEM = """Eres un analista de reputación corporativa para NETICS, empresa chilena de infraestructura TI y ciberseguridad.
Tu trabajo es analizar menciones en redes sociales y devolver un JSON con esta estructura exacta:
{
  "sentiment": "positive" | "negative" | "neutral",
  "intent": "lead" | "risk" | "neutral" | "complaint" | "praise",
  "summary": "resumen de 1 oración en español",
  "action": "acción recomendada concreta en español (máx 15 palabras)"
}
Solo devuelve el JSON, sin explicaciones ni markdown."""

NL_SYSTEM = """Eres un asistente de inteligencia OSINT para NETICS.
Se te entregan menciones recientes de redes sociales y una pregunta del usuario.
Responde en español chileno, de forma directa y accionable.
No inventes datos que no estén en el contexto."""


async def analyze_mention(mention: MentionModel) -> dict:
    """Analiza sentimiento, intención y genera recomendación para una mención."""
    prompt = f"""Plataforma: {mention.platform.value}
Autor: {mention.author_handle} ({mention.author_followers} seguidores)
Texto: {mention.text}"""

    message = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        system=ANALYSIS_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # fallback si el modelo devuelve algo inesperado
        return {
            "sentiment": "neutral",
            "intent": "neutral",
            "summary": raw[:120],
            "action": "Revisar manualmente",
        }


async def nl_query(question: str, mentions: list[MentionModel]) -> str:
    """Responde una pregunta en lenguaje natural usando menciones como contexto."""
    context_lines = []
    for m in mentions[:20]:  # limite de contexto
        context_lines.append(
            f"[{m.platform.value}] @{m.author_handle}: {m.text[:200]}"
            f" | sentimiento={m.sentiment} | intención={m.intent}"
        )
    context = "\n".join(context_lines)

    message = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=NL_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": f"Menciones recientes:\n{context}\n\nPregunta: {question}",
            }
        ],
    )

    return message.content[0].text.strip()


def assess_alert_priority(analysis: dict, followers: int) -> str | None:
    """Determina si una mención requiere alerta y su prioridad."""
    if analysis["sentiment"] == "negative":
        if followers >= 1000 or analysis["intent"] in ("risk", "complaint"):
            return "high"
        return "medium"
    if analysis["intent"] == "lead":
        return "medium"
    return None
