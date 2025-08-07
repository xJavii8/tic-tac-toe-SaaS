from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from ...core.db import getDB, createMatchDB, getMatchById
from ...services.matchService import handleMatchMove
import logging
from ...schemas.match import MoveRequest
from ...core import config

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/create", 
            summary="Create a new Tic-Tac-Toe match",
            description="Creates a new Tic-Tac-Toe match and returns the match ID.",
            response_model=dict,
            status_code=status.HTTP_200_OK)
async def createMatch(db: Session = Depends(getDB)):
    try:
        matchCreated = createMatchDB(db)
        if isinstance(matchCreated, dict) and "error" in matchCreated:
            logger.error(f"Error creating match: {matchCreated['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": matchCreated['error']}
            )
        
        logger.debug(f"Match created with ID: {matchCreated['matchId']}")
        
        return {"matchId": matchCreated["matchId"]}
    
    except Exception as e:
        logger.error(f"Error creating match: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": f"Error creating match: {str(e)}"}
        )

@router.get("/status", 
            summary="Get the status of a Tic-Tac-Toe match",
            description="Retrieves the current status of a Tic-Tac-Toe match by its ID.",
            response_model=dict,
            status_code=status.HTTP_200_OK)
async def getMatchStatus(matchId: str, db: Session = Depends(getDB)):
    if matchId is None or matchId == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "matchId is required"}
        )

    try:
        match = getMatchById(db, matchId)
        if not match:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Match not found"}
            )
        
        logger.debug(f"Retrieved match status for ID: {matchId}")
        logger.debug(f"Match details: {match.toDict()}")

        return match.toDict()
    except Exception as e:
        logger.error(f"Error retrieving match status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )

@router.post("/move", 
            summary="Make a move in a Tic-Tac-Toe match",
            description="Allows a player to make a move in an active Tic-Tac-Toe match.",
            response_model=dict,
            status_code=status.HTTP_200_OK)
async def makeMatchMove(request: MoveRequest, db: Session = Depends(getDB)):
    if request.matchId is None or request.matchId == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "matchId is required"}
        )
    
    if request.playerId not in ["X", "O"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "playerId must be 'X' or 'O'"}
        )
    
    try:
        match = handleMatchMove(request.matchId, request.playerId, request.square, db)
        logger.debug(f"Match after making the move: {match}")

        return match
    except ValueError as ve:
        logger.warning(f"Invalid move attempt: {ve}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(ve)}
        )
    except Exception as e:
        logger.error(f"Error making move: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )
    
    
