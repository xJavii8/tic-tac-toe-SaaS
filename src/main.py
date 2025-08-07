import logging
import sys
from fastapi import FastAPI
from contextlib import asynccontextmanager
from .core import db
from .api.routers import match

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(filename)s:%(lineno)d - %(levelname)s - %(message)s")

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.initDB()
    logger.info("Application startup")
    yield
    logger.info("Application shutdown")


app = FastAPI(lifespan=lifespan)

# Include routers
app.include_router(match.router, tags=["matches"])

@app.get("/")
async def root():
    return {"Hello": "World"}