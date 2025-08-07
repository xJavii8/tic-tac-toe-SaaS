import logging
import sys
from fastapi import FastAPI, status
from contextlib import asynccontextmanager
from .core import db
from .api.routers import match
from .core import config

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if config.TTT_LOG_DEBUG else logging.INFO,
    stream=sys.stderr,
    format="%(filename)s:%(lineno)d - %(levelname)s - %(message)s")

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    logger.info("Tic-Tac-Toe application started")
    yield
    logger.info("Shutting down the Tic-Tac-Toe application...")

app = FastAPI(
    title="Tic-Tac-Toe API",
    description="A SaaS Tic-Tac-Toe application",
    version="0.0.1", 
    lifespan=lifespan)

# Include routers
app.include_router(match.router, tags=["matches"])

@app.get("/",
        summary="Root endpoint",
        description="Returns basic information about the Tic-Tac-Toe SaaS service.",
        response_model=dict,
        responses={
            200: {
                "description": "Basic service information",
                "content": {
                    "application/json": {
                        "example": {
                            "service": "Tic-Tac-Toe SaaS",
                            "endpoints": ["/create", "/move", "/status"],
                            "docs": "/docs",
                            "version": "0.0.1"
                        }
                    }
                }
            }
        },
        status_code=status.HTTP_200_OK)
async def root():
    return {"service": "Tic-Tac-Toe SaaS",
            "endpoints": ["/create", "/move", "/status"],
            "docs": "/docs",
            "version": "0.0.1"}