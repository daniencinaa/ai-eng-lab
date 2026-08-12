# Progress Log

---

## 2026-08-11 — Fase 0: servicio FastAPI con salida estructurada

### Qué construimos
Un servicio FastAPI con un único endpoint `POST /extract` que:
- Recibe texto libre en el body (`{"text": "..."}`).
- Llama a Claude con `messages.parse()` pidiendo un JSON estructurado con `nombre`, `email` e `intencion`.
- Valida la respuesta con Pydantic (`ExtractedContact`).
- Devuelve los datos extraídos junto con el modelo usado, tokens in/out y costo estimado en USD.
- Loguea el costo por llamada a stdout.

El servidor arranca con `uv run uvicorn app.main:app --reload` y necesita `.env` con `ANTHROPIC_API_KEY`.

### Decisiones clave y su razón
- **`AsyncAnthropic`**: FastAPI es async; el cliente sync bloquea el event loop.
- **`messages.parse(output_format=Model)`**: delega la validación al SDK — si Claude no devuelve JSON conforme al schema, el SDK lanza `ValidationError` antes de llegar al router.
- **Modelo default `claude-haiku-4-5`**: el más barato ($1/M in, $5/M out) para iteración de aprendizaje. Configurable vía `MODEL=` en `.env`.
- **5 ramas `except` en el router**: cada tipo de error de la API tiene semántica distinta y debe dar un HTTP status diferente al cliente.

### Problemas encontrados y soluciones
1. **Hatchling no encontraba el paquete**: el directorio se llama `app`, no `ai_eng_lab`. Solución: agregar `[tool.hatch.build.targets.wheel] packages = ["app"]` en `pyproject.toml`.
2. **`[project.scripts]` rechazó el script con flags** (`uvicorn app.main:app --reload`): `console_scripts` no admite argumentos en el valor. Solución: eliminar esa sección y usar `uv run uvicorn ...` directamente.

### Estado al cierre de sesión
- Importaciones verificadas con `uv run python -c "..."` → sin errores.
- Servidor **no probado en vivo** (falta crear `.env` con la API key real).
- Docs automáticas disponibles en `http://localhost:8000/docs` al arrancar.

---

## Próximos pasos

### Inmediato (antes de continuar con Fase 1)
- [ ] Crear `.env` con `ANTHROPIC_API_KEY=sk-ant-...` y arrancar el servidor.
- [ ] Probar el endpoint con `curl` o desde `/docs` con un email de ejemplo.
- [ ] Verificar que el log de costo aparece en consola con el formato esperado.

### Fase 1 (siguientes sesiones)
- [ ] Agregar tests con `pytest` + `httpx.AsyncClient` (mockear el cliente de Anthropic).
- [ ] Explorar streaming: modificar el endpoint para devolver la respuesta en chunks via `StreamingResponse`.
- [ ] Agregar un segundo caso de extracción (p.ej. extraer entidades de un artículo de noticias) para practicar distintos schemas Pydantic.
- [ ] Configurar un segundo modelo (openai) y comparar latencia y costo en el mismo endpoint.
