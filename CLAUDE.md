# ai-eng-lab — Laboratorio de AI Engineering

## Contexto
Proyecto de aprendizaje siguiendo un plan de 90 días de AI engineering.
**Fase 0 completa** (2026-08-11). Ver PROGRESS.md para historial detallado.

## Stack y convenciones
- Python async, gestionado con `uv` (no pip/venv directo).
- FastAPI + Pydantic para validación. pydantic-settings para cargar el .env.
- SDKs: anthropic, openai.
- Secrets solo en .env (nunca en código ni en git). .env está en .gitignore.
- Código tipado y con manejo de errores explícito. Nada de "happy path" a secas.
- Explícame las decisiones de diseño; quiero entender, no solo copiar.

## Estructura actual (post Fase 0)

```
app/
├── config.py          # Settings via pydantic-settings; falla al arrancar si falta ANTHROPIC_API_KEY
├── models.py          # ExtractRequest | ExtractedContact | ExtractResponse
├── llm.py             # AsyncAnthropic, messages.parse(), log de costo por llamada
├── routers/
│   └── extract.py     # POST /extract — manejo explícito de errores de la API
└── main.py            # FastAPI app + logging básico
main.py                # shim: uvicorn app.main:app
```

## Cómo arrancar
```bash
# Necesita .env con ANTHROPIC_API_KEY=sk-ant-...
uv run uvicorn app.main:app --reload
```

## Cómo probar
```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "Hola, soy Juan García, juan@empresa.com, quiero una demo."}'
```

## Decisiones de arquitectura

| Decisión | Razón |
|---|---|
| `AsyncAnthropic` (no `Anthropic`) | FastAPI corre en event loop; el cliente sync bloquearía el loop entero |
| `messages.parse(output_format=Model)` | Fuerza JSON validado contra Pydantic; `ValidationError` se lanza antes del router si Claude devuelve algo inesperado |
| Modelo default `claude-haiku-4-5` | $1/M tokens in — barato para iterar; cambiar a Sonnet/Opus en `.env` |
| 5 ramas `except` distintas en el router | `AuthenticationError` (config rota) ≠ `RateLimitError` (esperar) ≠ `APIConnectionError` (red); agruparlos ocultaría el diagnóstico |
| Cálculo de costo en `llm.py`, no en el router | La lógica de costo vive junto a la llamada; futuros endpoints la heredan sin duplicar |
| `[tool.hatch.build.targets.wheel] packages = ["app"]` | Hatchling necesita el paquete declarado explícitamente porque el directorio se llama `app`, no `ai_eng_lab` |

## Gotchas a recordar
- `[project.scripts]` en `pyproject.toml` **no admite flags** en el valor (`uvicorn ... --reload` da error al instalar). Usar `uv run uvicorn app.main:app --reload` directamente.
- `messages.parse()` devuelve `response.parsed_output` (no `response.content[0].text`).
- El campo se llama `intencion` (sin tilde) para evitar problemas de encoding en JSON keys.
