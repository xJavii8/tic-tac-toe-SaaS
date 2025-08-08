from pydantic import BaseModel, Field

class SquarePosition(BaseModel):
    x: int
    y: int

class MoveRequest(BaseModel):
    match_id: int = Field(alias="matchId")
    player_id: str = Field(alias="playerId")
    square: SquarePosition