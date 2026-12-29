from fastapi import FastAPI

from erl.api.config import (
    API_DESCRIPTION,
    API_TITLE,
    API_VERSION
)
from erl.api.routes.datasets import router as datasets_router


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