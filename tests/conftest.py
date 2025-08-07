import pytest
from fastapi.testclient import TestClient
from src.main import app

@pytest.fixture
def client():
    """TestClient for integration testing"""
    return TestClient(app)

class TestHelpers:
    @staticmethod
    def create_match(client):
        response = client.post("/create")
        assert response.status_code == 200
        return str(response.json()["matchId"])
    
    @staticmethod
    def make_move(client, match_id, player, x, y):
        response = client.post("/move", json={
            "matchId": match_id,
            "playerId": player,
            "square": {"x": x, "y": y}
        })
        assert response.status_code == 200
        return response.json()
    
    @staticmethod
    def get_status(client, match_id):
        response = client.get(f"/status?matchId={match_id}")
        assert response.status_code == 200
        return response.json()
    
    @staticmethod
    def verify_game_finished(client, match_id, winner):
        status = TestHelpers.get_status(client, match_id)
        assert status["status"] == "finished"
        assert status["winner"] == winner
        assert status["nextPlayer"] is None
    
    @staticmethod
    def verify_game_draw(client, match_id):
        status = TestHelpers.get_status(client, match_id)
        assert status["status"] == "draw"
        assert status["winner"] is None
        assert status["nextPlayer"] is None
