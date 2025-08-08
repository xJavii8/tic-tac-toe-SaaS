from .conftest import TestHelpers

class TestIntegration:
    def test_startup(self, client):
        """Test API startup and basic info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Tic-Tac-Toe SaaS"
        assert "endpoints" in data
    
    def test_create_match_and_get_status(self, client):
        """Test match creation and initial status"""
        match_id = TestHelpers.create_match(client)
        status = TestHelpers.get_status(client, match_id)
        assert status["status"] == "active"
        assert status["nextPlayer"] == "X"
    
    def test_win_x(self, client):
        """Test X wins with vertical line (column 1)"""
        match_id = TestHelpers.create_match(client)
        
        # Game sequence: X wins first column
        moves = [
            ("X", 1, 1), ("O", 2, 1),
            ("X", 1, 2), ("O", 3, 1),
            ("X", 1, 3)
        ]
        
        for i, (player, x, y) in enumerate(moves):
            result = TestHelpers.make_move(client, match_id, player, x, y)
            
            # Check if this is the winning move
            if i == len(moves) - 1:
                assert result["status"] == "finished"
                assert result["winner"] == "X"
                assert result["nextPlayer"] is None
            else:
                next_player = "O" if player == "X" else "X"
                assert result["nextPlayer"] == next_player
        
        # Verify final state and board
        TestHelpers.verify_game_finished(client, match_id, "X")
        status = TestHelpers.get_status(client, match_id)
        assert status["board"][0][0] == "X"  # (1,1)
        assert status["board"][1][0] == "X"  # (1,2)
        assert status["board"][2][0] == "X"  # (1,3)
    
    def test_win_o(self, client):
        """Test O wins with main diagonal"""
        match_id = TestHelpers.create_match(client)
        
        # Game sequence: O wins main diagonal (1,1) -> (2,2) -> (3,3)
        moves = [
            ("X", 2, 1), ("O", 1, 1),
            ("X", 3, 1), ("O", 2, 2),
            ("X", 1, 2), ("O", 3, 3)
        ]
        
        for i, (player, x, y) in enumerate(moves):
            result = TestHelpers.make_move(client, match_id, player, x, y)
            
            # Check if this is the winning move
            if i == len(moves) - 1:
                assert result["status"] == "finished"
                assert result["winner"] == "O"
                assert result["nextPlayer"] is None
            else:
                next_player = "O" if player == "X" else "X"
                assert result["nextPlayer"] == next_player
        
        # Verify final state and diagonal
        TestHelpers.verify_game_finished(client, match_id, "O")
        status = TestHelpers.get_status(client, match_id)
        assert status["board"][0][0] == "O"  # (1,1)
        assert status["board"][1][1] == "O"  # (2,2)
        assert status["board"][2][2] == "O"  # (3,3)
    
    def test_draw(self, client):
        """Test game that ends in a draw"""
        match_id = TestHelpers.create_match(client)
        
        # Game sequence resulting in draw:
        # X | O | O
        # O | X | X  
        # X | X | O
        moves = [
            ("X", 1, 1), ("O", 2, 1), ("X", 2, 2), ("O", 3, 1), ("X", 3, 2),
            ("O", 1, 2), ("X", 1, 3), ("O", 3, 3), ("X", 2, 3)
        ]
        
        for i, (player, x, y) in enumerate(moves):
            result = TestHelpers.make_move(client, match_id, player, x, y)
            
            # Check if this is the final move (draw)
            if i == len(moves) - 1:
                assert result["status"] == "draw"
                assert result["winner"] is None
                assert result["nextPlayer"] is None
            else:
                assert result["status"] == "active"
                next_player = "O" if player == "X" else "X"
                assert result["nextPlayer"] == next_player
        
        # Verify final state and full board
        TestHelpers.verify_game_draw(client, match_id)
        status = TestHelpers.get_status(client, match_id)
        board = status["board"]
        for row in board:
            for cell in row:
                assert cell in ["X", "O"]

class TestErrorHandling:
    def test_invalid_match_id(self, client):
        """Test API response for non-existent match"""
        # Test GET /status with invalid match ID
        response = client.get("/status?matchId=999999")
        assert response.status_code == 404
        body = response.json()
        assert "detail" in body
        assert "error" in body["detail"]
        assert "not found" in body["detail"]["error"].lower()
        
        # Test POST /move with invalid match ID
        move_response = client.post("/move", json={
            "matchId": "999999",
            "playerId": "X",
            "square": {"x": 1, "y": 1}
        })
        assert move_response.status_code == 404
        move_body = move_response.json()
        assert "detail" in move_body
        assert "error" in move_body["detail"]
        assert "not found" in move_body["detail"]["error"].lower()

    def test_invalid_move(self, client):
        """Test invalid move handling"""
        match_id = TestHelpers.create_match(client)

        # Invalid move (out of bounds)
        invalid_move = {
            "matchId": match_id,
            "playerId": "X",
            "square": {"x": 4, "y": 16} 
        }
        response = client.post("/move", json=invalid_move)
        assert response.status_code == 400
    
    def test_invalid_player(self, client):
        """Test invalid player handling"""
        match_id = TestHelpers.create_match(client)
        
        # Invalid player ID
        invalid_player = {
            "matchId": match_id,
            "playerId": "Z",
            "square": {"x": 1, "y": 1}
        }
        response = client.post("/move", json=invalid_player)
        assert response.status_code == 400

    def test_invalid_turn(self, client):
        """Test invalid turn handling"""
        match_id = TestHelpers.create_match(client)
        
        # Invalid turn (O tries to move first)
        invalid_player = {
            "matchId": match_id,
            "playerId": "O",
            "square": {"x": 1, "y": 1}
        }
        response = client.post("/move", json=invalid_player)
        assert response.status_code == 400
