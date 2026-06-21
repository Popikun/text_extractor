import logging
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.routers import documents, analysis
from app import models  # noqa: F401  — нужно для регистрации моделей
from app.routers import documents, analysis, annotations

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database ready.")
    yield


app = FastAPI(
    title="Система извлечения информации из текстов",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(documents.router)
app.include_router(analysis.router)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(documents.router)
app.include_router(analysis.router)
app.include_router(annotations.router)

@app.get("/")
def root():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}