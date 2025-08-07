from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from ..models import Base, Match
import logging
from . import config
from datetime import datetime, UTC
from time import sleep

logger = logging.getLogger(__name__)

engine = create_engine(config.POSTGRES_URL, echo=(config.TTT_ENV == 'dev' and config.TTT_SQL_DEBUG))
dbSession = sessionmaker(bind=engine)

def init_db():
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
                sleep(3)
            else:
                logger.error("Failed to initialize database after multiple attempts.")
                raise e

def get_db():
    db = dbSession()
    try:
        yield db
    finally:
        db.close()

def create_match_db(db):
    try:
        match = Match(
            board=[["", "", ""], ["", "", ""], ["", "", ""]],
            next_player="X",
            status="active",
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        
        db.add(match)
        db.commit()
        db.refresh(match)
        
        return {"matchId": match.id}
    except Exception as e:
        logger.error(f"Error creating match in DB: {e}")
        db.rollback()
        return {"error": str(e)}
    
def get_match_by_id(db, match_id):
    try:
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match:
            return None
        return match
    except Exception as e:
        logger.error(f"Error retrieving match: {e}")
        return {"error": str(e)}
    
def get_match_by_id_for_update(db, match_id):
    try:
        match = db.query(Match).filter(Match.id == match_id).with_for_update().first()
        if not match:
            return None
        return match
    except Exception as e:
        logger.error(f"Error retrieving match: {e}")
        return {"error": str(e)}
    
def execute_match_move(db, match_id, player_id, square):
    try:
        match = get_match_by_id_for_update(db, match_id)
        if not match:
            logger.warning(f"Match with ID {match_id} not found.")
            raise ValueError("Match not found")
        
        if isinstance(match, dict) and "error" in match:
            logger.error(f"Database error: {match['error']}")
            raise RuntimeError(f"Database error: {match['error']}")

        logger.debug(f"Executing move for matchId: {match_id}, playerId: {player_id}, square: {square}")
        match.make_move(player_id, square)
        db.commit()
        db.refresh(match)
        return match.to_dict()
    except ValueError as ve:
        db.rollback()
        logger.warning(f"Validation failed: {ve}")
        raise ve
    except Exception as e:
        db.rollback()
        logger.error(f"Error executing match move: {e}")
        raise ValueError(f"Error making move: {str(e)}")
