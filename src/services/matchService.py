from ..core.db import executeMatchMove

def handleMatchMove(matchId, playerId, square, db):
    try:
        result = executeMatchMove(db, matchId, playerId, square)
        return result
    except ValueError as ve:
        raise ve
    except Exception as e:
        raise ValueError(f"Error making move: {str(e)}")