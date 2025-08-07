from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from ..models import Base, Match
import logging
from . import config
from datetime import datetime, UTC

logger = logging.getLogger(__name__)

engine = create_engine(config.POSTGRES_URL, echo=config.TTT_DEBUG)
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

def createMatchDB(db):
    try:
        match = Match(
            board=[["", "", ""], ["", "", ""], ["", "", ""]],
            nextPlayer="X",
            status="active",
            createdAt=datetime.now(UTC),
            updatedAt=datetime.now(UTC),
        )
        
        db.add(match)
        db.commit()
        db.refresh(match)

        logger.debug(f"Match created with ID: {match.id}")
        
        return {"matchId": match.id}
    except Exception as e:
        logger.error(f"Error creating match in DB: {e}")
        db.rollback()
        return {"error": str(e)}
    
def getMatchById(db, matchId):
    try:
        match = db.query(Match).filter(Match.id == matchId).first()
        if not match:
            return None
        return match
    except Exception as e:
        logger.error(f"Error retrieving match: {e}")
        return {"error": str(e)}
    
def getMatchByIdForUpdate(db, matchId):
    try:
        match = db.query(Match).filter(Match.id == matchId).with_for_update().first()
        if not match:
            return None
        return match
    except Exception as e:
        logger.error(f"Error retrieving match: {e}")
        return {"error": str(e)}
    
def executeMatchMove(db, matchId, playerId, square):
    try:
        match = getMatchByIdForUpdate(db, matchId)
        logger.debug(f"Executing move for matchId: {matchId}, playerId: {playerId}, square: {square}")

        if not match:
            logger.warning(f"Match with ID {matchId} not found.")
            raise ValueError("Match not found")
        
        if isinstance(match, dict) and "error" in match:
            logger.error(f"Database error: {match['error']}")
            raise RuntimeError(f"Database error: {match['error']}")

        match.makeMove(playerId, square)
        db.commit()
        db.refresh(match)
        logger.debug(f"Match state after move: {match.toDict()}")

        return match.toDict()
    except ValueError as ve:
        db.rollback()
        logger.warning(f"Validation failed: {ve}")
        raise ve
    except Exception as e:
        db.rollback()
        logger.error(f"Error executing match move: {e}")
        raise ValueError(f"Error making move: {str(e)}")
