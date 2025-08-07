from ..core.db import executeMatchMove
import logging

logger = logging.getLogger(__name__)

def handleMatchMove(matchId, playerId, square, db):
    logger.debug(f"Handling match move for matchId: {matchId}, playerId: {playerId}, square: {square}")

    try:
        result = executeMatchMove(db, matchId, playerId, square)
        logger.debug(f"Move executed successfully: {result}")
        return result
    except ValueError as ve:
        logger.warning(f"Validation failed: {str(ve)}")
        raise ve
    except Exception as e:
        logger.error(f"Error executing move: {str(e)}")
        raise ValueError(f"Error executing move: {str(e)}")