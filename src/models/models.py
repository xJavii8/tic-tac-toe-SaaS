from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base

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
    
    def to_dict(self):
        return {
            "id": self.id,
            "board": self.board,
            "nextPlayer": self.nextPlayer,
            "status": self.status,
            "winner": self.winner,
            "createdAt": self.createdAt.isoformat(),
            "updatedAt": self.updatedAt.isoformat()
        }