from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy.orm import Session
from ...core.db import get_db, create_match_db, get_match_by_id
from ...services.match_service import handle_match_move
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
async def create_match(db: Session = Depends(get_db)):
    try:
        match = create_match_db(db)
        if isinstance(match, dict) and "error" in match:
            logger.error(f"Error creating match: {match['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": match['error']}
            )
        
        logger.debug(f"Match created with ID: {match['matchId']}")
        
        return {"matchId": match["matchId"]}
    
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
async def get_match_status(match_id: int = Query(..., alias="matchId"), db: Session = Depends(get_db)):
    if match_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "matchId is required"}
        )

    try:
        match = get_match_by_id(db, match_id)
        if not match:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Match not found"}
            )
        
        logger.debug(f"Match with ID {match_id} details: {match.to_dict()}")

        return match.to_dict()
    except HTTPException as he:
        logger.warning(f"HTTP error retrieving match status: {he.detail}")
        raise he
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
async def make_match_move(request: MoveRequest, db: Session = Depends(get_db)):
    if request.match_id is None or request.match_id == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "matchId is required"}
        )
    
    if request.player_id not in ["X", "O"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "playerId must be 'X' or 'O'"}
        )
    
    try:
        match = handle_match_move(request.match_id, request.player_id, request.square, db)
        return match
    except HTTPException as he:
        logger.warning(f"HTTP error: {he.detail}")
        raise he
    except ValueError as ve:
        error_message = str(ve)
        if "not found" in error_message.lower():
            logger.warning(ve)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": str(ve)}
            )
        else:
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
    
    
