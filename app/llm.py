import logging

import anthropic

from .config import settings
from .models import ExtractedContact

logger = logging.getLogger(__name__)

# Precios en USD por millón de tokens (fuente: Anthropic, agosto 2026)
_PRICES_PER_M: dict[str, dict[str, float]] = {
    "claude-haiku-4-5": {"in": 1.0, "out": 5.0},
    "claude-sonnet-4-6": {"in": 3.0, "out": 15.0},
    "claude-opus-4-7": {"in": 5.0, "out": 25.0},
}

_SYSTEM_PROMPT = """\
Eres un asistente especializado en extraer información de contacto de emails.
Tu tarea es identificar: nombre completo, dirección de email e intención principal del mensaje.
Si un campo no está presente en el texto, devuelve null para ese campo.
Responde ÚNICAMENTE con el JSON estructurado, sin explicaciones adicionales.
"""

_async_client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


def _estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    prices = _PRICES_PER_M.get(model, {"in": 5.0, "out": 25.0})
    return (input_tokens * prices["in"] + output_tokens * prices["out"]) / 1_000_000


async def extract_contact(text: str) -> tuple[ExtractedContact, str, int, int, float]:
    """
    Llama a Claude para extraer contacto estructurado del texto.

    Retorna: (datos_extraídos, modelo_usado, tokens_in, tokens_out, costo_usd)
    """
    response = await _async_client.messages.parse(
        model=settings.MODEL,
        max_tokens=512,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
        output_format=ExtractedContact,
    )

    contact: ExtractedContact = response.parsed_output  # type: ignore[assignment]
    model_used = response.model
    input_tokens = response.usage.input_tokens
    output_tokens = response.usage.output_tokens
    cost = _estimate_cost(model_used, input_tokens, output_tokens)

    logger.info(
        "Claude call — model=%s input_tokens=%d output_tokens=%d costo_usd=%.6f",
        model_used,
        input_tokens,
        output_tokens,
        cost,
    )

    return contact, model_used, input_tokens, output_tokens, cost
