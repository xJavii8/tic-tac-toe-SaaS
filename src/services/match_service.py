from ..core.db import execute_match_move
import logging

logger = logging.getLogger(__name__)

def handle_match_move(match_id, player_id, square, db):
    logger.debug(f"Handling match move for matchId: {match_id}, playerId: {player_id}, square: {square}")

    try:
        result = execute_match_move(db, match_id, player_id, square)
        logger.debug(f"Move executed successfully: {result}")
        return result
    except ValueError as ve:
        logger.warning(f"Validation failed: {str(ve)}")
        raise ve
    except Exception as e:
        logger.error(f"Error executing move: {str(e)}")
        raise ValueError(f"Error executing move: {str(e)}")