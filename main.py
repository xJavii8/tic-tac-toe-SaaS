import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

logging.basicConfig(format="%(filename)s:%(lineno)d - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup")
    yield
    logger.info("Application shutdown")


app = FastAPI()

@app.get("/")
async def read_root():
    return {"Hello": "World"}