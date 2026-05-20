from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_setup_game():
    """Test that a game session can be created."""
    response = client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "test-setup-1",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["turn"] == 0
    assert data["gameRunning"] is True
    assert data["winner"] is None
    assert data["lastMove"] is None
    assert data["error"] is None


def test_player_move():
    """Test that a player can make a valid move."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "test-move-1",
    })

    response = client.post("/makeMove/", json={
        "actorId": "player",
        "coordinates": [1, 2],
        "sessionId": "test-move-1",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["lastMove"] == [1, 2, 0]
    assert data["turn"] == 1
    assert data["gameRunning"] is True
    assert data["error"] is None


def test_ai_move():
    """Test that the AI can make a move after the player."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "test-ai-1",
    })

    client.post("/makeMove/", json={
        "actorId": "player",
        "coordinates": [0, 0],
        "sessionId": "test-ai-1",
    })

    response = client.post("/makeMove/", json={
        "actorId": "mcts",
        "coordinates": None,
        "sessionId": "test-ai-1",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["lastMove"] is not None
    assert len(data["lastMove"]) == 3
    assert data["turn"] == 0
    assert data["gameRunning"] is True
    assert data["error"] is None


def test_wrong_actor_rejected():
    """Test that out-of-turn moves are rejected."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "test-wrong-actor",
    })

    response = client.post("/makeMove/", json={
        "actorId": "mcts",
        "coordinates": None,
        "sessionId": "test-wrong-actor",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["error"] == "wrong actor"


def test_invalid_session():
    """Test that moves to non-existent sessions return 404."""
    response = client.post("/makeMove/", json={
        "actorId": "player",
        "coordinates": [0, 0],
        "sessionId": "nonexistent-session",
    })
    assert response.status_code == 404


def test_coordinates_out_of_bounds():
    """Test that out-of-bounds coordinates return 400."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "test-bounds",
    })

    response = client.post("/makeMove/", json={
        "actorId": "player",
        "coordinates": [5, 0],
        "sessionId": "test-bounds",
    })
    assert response.status_code == 400


def test_pole_full_rejected():
    """Test that moves on a full pole are rejected."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["player", "opponent"],
        "actorNames": ["Player", "Opponent"],
        "actorScores": [0, 0],
        "sessionId": "test-full-pole",
    })

    for i in range(4):
        actor = "player" if i % 2 == 0 else "opponent"
        response = client.post("/makeMove/", json={
            "actorId": actor,
            "coordinates": [0, 0],
            "sessionId": "test-full-pole",
        })
        assert response.json()["error"] is None

    response = client.post("/makeMove/", json={
        "actorId": "player",
        "coordinates": [0, 0],
        "sessionId": "test-full-pole",
    })
    data = response.json()
    assert data["error"] == "invalid move"


def test_win_detection():
    """Test that a vertical win is detected."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["p1", "p2"],
        "actorNames": ["P1", "P2"],
        "actorScores": [0, 0],
        "sessionId": "test-win",
    })

    for i in range(3):
        client.post("/makeMove/", json={
            "actorId": "p1",
            "coordinates": [0, 0],
            "sessionId": "test-win",
        })
        client.post("/makeMove/", json={
            "actorId": "p2",
            "coordinates": [1, 1],
            "sessionId": "test-win",
        })

    response = client.post("/makeMove/", json={
        "actorId": "p1",
        "coordinates": [0, 0],
        "sessionId": "test-win",
    })
    data = response.json()
    assert data["gameRunning"] is False
    assert data["winner"] == 0


def test_game_over_no_more_moves():
    """Test that moves after game over are rejected."""
    client.post("/setupGame/", json={
        "gamemode": "singleplayer",
        "actorIds": ["p1", "p2"],
        "actorNames": ["P1", "P2"],
        "actorScores": [0, 0],
        "sessionId": "test-post-game",
    })

    for i in range(3):
        client.post("/makeMove/", json={
            "actorId": "p1",
            "coordinates": [0, 0],
            "sessionId": "test-post-game",
        })
        client.post("/makeMove/", json={
            "actorId": "p2",
            "coordinates": [1, 1],
            "sessionId": "test-post-game",
        })

    client.post("/makeMove/", json={
        "actorId": "p1",
        "coordinates": [0, 0],
        "sessionId": "test-post-game",
    })

    response = client.post("/makeMove/", json={
        "actorId": "p2",
        "coordinates": [2, 2],
        "sessionId": "test-post-game",
    })
    data = response.json()
    assert data["error"] == "invalid move"
