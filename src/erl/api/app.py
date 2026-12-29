from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from erl.api.config import API_DESCRIPTION, API_TITLE, API_VERSION
from erl.api.routes.datasets import router as datasets_router

WEB_DIR = Path(__file__).resolve().parents[3] / "web"


app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)


app.include_router(datasets_router)


@app.get("/", tags=["General"])
def home():
    return {
        "message": "Economic Research Lab API",
        "status": "operational"
    }


@app.get("/health", tags=["General"])
def health():
    return {
        "status": "healthy"
    }


app.mount(
    "/app",
    StaticFiles(directory=WEB_DIR, html=True),
    name="web"
)
