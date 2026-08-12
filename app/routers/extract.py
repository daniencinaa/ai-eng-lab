import logging

import anthropic
from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from ..llm import extract_contact
from ..models import ExtractRequest, ExtractResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/extract", response_model=ExtractResponse)
async def extract(body: ExtractRequest) -> ExtractResponse:
    try:
        contact, model, tokens_in, tokens_out, cost = await extract_contact(body.text)

    except anthropic.AuthenticationError as e:
        logger.error("API key inválida: %s", e.message)
        raise HTTPException(status_code=401, detail="API key de Anthropic inválida o ausente.")

    except anthropic.RateLimitError as e:
        retry = e.response.headers.get("retry-after", "desconocido")
        logger.warning("Rate limit alcanzado, retry-after=%s", retry)
        raise HTTPException(
            status_code=429,
            detail=f"Límite de tasa alcanzado. Reintenta en {retry}s.",
        )

    except anthropic.BadRequestError as e:
        logger.error("Solicitud inválida a la API: %s", e.message)
        raise HTTPException(status_code=400, detail=f"Solicitud inválida: {e.message}")

    except anthropic.APIConnectionError:
        logger.error("Error de red al conectar con Anthropic")
        raise HTTPException(status_code=503, detail="No se pudo conectar con la API de Anthropic.")

    except anthropic.APIStatusError as e:
        logger.error("Error de la API (status=%d): %s", e.status_code, e.message)
        raise HTTPException(
            status_code=502,
            detail=f"Error de la API de Anthropic ({e.status_code}): {e.message}",
        )

    except ValidationError as e:
        # Claude devolvió JSON con estructura inesperada
        logger.error("La respuesta de Claude no pasó la validación Pydantic: %s", e)
        raise HTTPException(
            status_code=422,
            detail=f"La respuesta estructurada no es válida: {e.error_count()} error(es).",
        )

    return ExtractResponse(
        data=contact,
        model=model,
        input_tokens=tokens_in,
        output_tokens=tokens_out,
        costo_estimado_usd=cost,
    )
