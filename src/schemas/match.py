from pydantic import BaseModel

class SquarePosition(BaseModel):
    x: int
    y: int

class MoveRequest(BaseModel):
    matchId: str
    playerId: str
    square: SquarePosition