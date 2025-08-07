from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from ...core.db import getDB, createMatchDB, getMatchById
import logging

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

@router.get("/status")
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

@router.post("/move")
async def makeMatchMove(matchId: str, playerId: str, square: dict, db: Session = Depends(getDB)):
    pass