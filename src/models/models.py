from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.attributes import flag_modified
from datetime import datetime, UTC

Base = declarative_base()

class Match(Base):
    __tablename__ = 'matches'
    id = Column(Integer, primary_key=True)
    board = Column(JSON, nullable=False)
    nextPlayer = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")
    winner = Column(String, nullable=True)
    createdAt = Column(DateTime, nullable=False)
    updatedAt = Column(DateTime, nullable=False)
    
    def toDict(self):
        return {
            "id": self.id,
            "board": self.board,
            "nextPlayer": self.nextPlayer,
            "status": self.status,
            "winner": self.winner,
            "createdAt": self.createdAt.isoformat(),
            "updatedAt": self.updatedAt.isoformat()
        }
    
    def isValidMove(self, row: int, col: int) -> bool:
        if row < 0 or row >= 3 or col < 0 or col >= 3:
            return False
        
        if self.board[row][col] != "":
            return False
        
        return True
    
    def makeMove(self, playerId, square):
        if self.status != "active":
            raise ValueError("Match isn't active")

        if self.nextPlayer != playerId:
            raise ValueError("It's not your turn")

        col = square.x
        row = square.y

        if not self.isValidMove(row, col):
            raise ValueError("Invalid move")

        self.board[row][col] = playerId
        flag_modified(self, "board")
        self.updatedAt = datetime.now(UTC)

        self._checkGameStatus()

        if self.status == "active":
            self.nextPlayer = "O" if playerId == "X" else "X"

    def _checkGameStatus(self):
        for i in range(3):
            if self.board[i][0] == self.board[i][1] == self.board[i][2] != "":
                self.status = "finished"
                self.winner = self.board[i][0]
                return
            if self.board[0][i] == self.board[1][i] == self.board[2][i] != "":
                self.status = "finished"
                self.winner = self.board[0][i]
                return
        
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != "":
            self.status = "finished"
            self.winner = self.board[0][0]
            return
        
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != "":
            self.status = "finished"
            self.winner = self.board[0][2]
            return
        
        if all(cell != "" for row in self.board for cell in row):
            self.status = "tie"
            self.winner = None
            return
        
        