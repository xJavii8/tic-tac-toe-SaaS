from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from ...core.db import getDB, createMatchDB, getMatchById
from ...services.matchService import handleMatchMove
import logging
from ...schemas.match import MoveRequest

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/create", status_code=status.HTTP_200_OK)
async def createMatch(db: Session = Depends(getDB)):
    try:
        matchCreated = createMatchDB(db)
        if "error" in matchCreated:
            logger.error(f"Error creating match: {matchCreated['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": matchCreated["error"]}
            )
        
        return {"matchId": matchCreated["matchId"]}
    
    except Exception as e:
        logger.error(f"Error creating match: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": f"Error creating match: {str(e)}"}
        )

@router.get("/status", status_code=status.HTTP_200_OK)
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
        return match.toDict()
    except Exception as e:
        logger.error(f"Error retrieving match status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": f"Error retrieving match status: {str(e)}"}
        )

@router.post("/move", status_code=status.HTTP_200_OK)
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
        logger.info(f"Match: {match}")
        return match
    except ValueError as ve:
        logger.error(f"Error making move: {ve}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(ve)}
        )
    except Exception as e:
        logger.error(f"Error making move: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": f"Error making move: {str(e)}"}
        )
    
    
