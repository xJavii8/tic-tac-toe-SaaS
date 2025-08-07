from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from ...core.db import getDB
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/create")
async def createMatch(db: Session = Depends(getDB)):
    pass

@router.get("/status")
async def getMatchStatus(matchId: str, db: Session = Depends(getDB)):
    pass

@router.post("/move")
async def makeMatchMove(matchId: str, playerId: str, square: dict, db: Session = Depends(getDB)):
    pass