import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.content import router as content_router
from routes.workspace import router as workspace_router


load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

logger.info(
    "Environment loaded. LangSmith configured=%s",
    bool(os.getenv("LANGCHAIN_API_KEY") or os.getenv("LANGSMITH_API_KEY")),
)

app = FastAPI(title="VectorVault 2.0 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "name": "VectorVault 2.0 API",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/ping")
async def ping():
    return {"status": "ok"}


app.include_router(content_router)
app.include_router(workspace_router)
app.include_router(content_router, prefix="/api")
app.include_router(workspace_router, prefix="/api")
