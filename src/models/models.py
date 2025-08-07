from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm.attributes import flag_modified
from datetime import datetime, UTC
import logging

logger = logging.getLogger(__name__)
Base = declarative_base()

class Match(Base):
    __tablename__ = 'matches'
    id = Column(Integer, primary_key=True)
    board = Column(JSON, nullable=False)
    next_player = Column(String, nullable=True)
    status = Column(String, nullable=False, default="active")
    winner = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    
    def to_dict(self):
        return {
            "id": self.id,
            "board": self.board,
            "nextPlayer": self.next_player,
            "status": self.status,
            "winner": self.winner,
            "createdAt": self.created_at.isoformat(),
            "updatedAt": self.updated_at.isoformat()
        }
    
    def is_valid_move(self, row: int, col: int) -> bool:
        if row < 0 or row > 2 or col < 0 or col > 2:
            return False
        
        if self.board[row][col] != "":
            return False
        
        return True
    
    def make_move(self, player_id, square):
        if self.status != "active":
            logger.warning(f"Match {self.id} isn't active")
            raise ValueError("Match isn't active")

        if self.next_player != player_id:
            logger.warning(f"Player {player_id} tried to make a move in match {self.id} when it's not their turn")
            raise ValueError("It's not your turn")

        col = square.x - 1
        row = square.y - 1

        if not self.is_valid_move(row, col):
            logger.warning(f"Invalid move in match {self.id} by player {player_id} at square {square}")
            raise ValueError("Invalid move, try another position")

        self.board[row][col] = player_id
        flag_modified(self, "board")
        self.updated_at = datetime.now(UTC)

        self._check_game_status()

        if self.status == "active":
            self.next_player = "O" if player_id == "X" else "X"
            logger.debug(f"Match {self.id} still active, next player is now {self.next_player}")
        else:
            self.next_player = None
            logger.debug(f"Match {self.id} finished with status: {self.status}, winner: {self.winner}")

    def _is_board_full(self) -> bool:
        for row in self.board:
            for cell in row:
                if cell == "":
                    return False

        return True

    def _check_game_status(self):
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
        
        if self._is_board_full():
            self.status = "draw"
            return