import logging
import sys

from fastapi import FastAPI

from .routers.extract import router as extract_router

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)

app = FastAPI(title="ai-eng-lab", version="0.1.0")
app.include_router(extract_router)
