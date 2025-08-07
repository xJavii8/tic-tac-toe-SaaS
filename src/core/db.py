from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from ..models import Base, Match
import logging
from . import config
from datetime import datetime, UTC

logger = logging.getLogger(__name__)

echoSQL = config.TTT_ENV == "dev"
engine = create_engine(config.POSTGRES_URL, echo=echoSQL)
dbSession = sessionmaker(bind=engine)

def initDB():
    retries = 3
    for attempt in range(retries):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
                logger.info("Database connection successful.")
            Base.metadata.create_all(bind=engine)
            logger.info("Database initialized successfully.")
            return
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            if attempt < retries - 1:
                logger.info(f"Retrying database connection ({attempt + 1}/{retries})...")
            else:
                logger.error("Failed to initialize database after multiple attempts.")
                raise e

def getDB():
    db = dbSession()
    try:
        yield db
    finally:
        db.close()