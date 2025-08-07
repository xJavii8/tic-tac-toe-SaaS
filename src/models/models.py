from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.attributes import flag_modified
from datetime import datetime, UTC
import logging

logger = logging.getLogger(__name__)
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
            logger.warning(f"Match {self.id} isn't active")
            raise ValueError("Match isn't active")

        if self.nextPlayer != playerId:
            logger.warning(f"Player {playerId} tried to make a move in match {self.id} when it's not their turn")
            raise ValueError("It's not your turn")

        col = square.x
        row = square.y

        if not self.isValidMove(row, col):
            logger.warning(f"Invalid move in match {self.id} by player {playerId} at square {square}")
            raise ValueError("Invalid move")

        self.board[row][col] = playerId
        flag_modified(self, "board")
        self.updatedAt = datetime.now(UTC)

        self._checkGameStatus()

        if self.status == "active":
            self.nextPlayer = "O" if playerId == "X" else "X"
            logger.debug(f"Match {self.id} still active, next player is now {self.nextPlayer}")
        else:
            self.nextPlayer = None
            logger.debug(f"Match {self.id} finished with status: {self.status}, winner: {self.winner}")

    def _isBoardFull(self) -> bool:
        for row in self.board:
            for cell in row:
                if cell == "":
                    return False

        return True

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
        
        if self._isBoardFull():
            self.status = "tie"
            self.winner = None
            return