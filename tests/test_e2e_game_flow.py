"""
End-to-end integration tests for the 3D Connect4 game flow.
Runs against a live backend server on localhost:8080.
Tests the critical paths that must work for the game to be playable.
"""

import json
import sys
import urllib.request
import urllib.error

BASE_URL = "http://localhost:8080"


def api_call(endpoint, data):
    """Make a POST request to the backend API."""
    req = urllib.request.Request(
        f"{BASE_URL}{endpoint}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_full_game_flow():
    """Test a complete game: setup, multiple player moves, AI responses."""
    print("TEST: Full game flow...")

    # Setup
    status, data = api_call("/setupGame/", {
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "e2e-full-game",
    })
    assert status == 200, f"Setup failed: {status}"
    assert data["turn"] == 0
    assert data["gameRunning"] is True
    assert data["error"] is None
    print("  Setup OK")

    # Player makes 3 moves, AI responds each time
    player_positions = [[0, 0], [1, 1], [2, 2]]
    for i, pos in enumerate(player_positions):
        # Player move
        status, data = api_call("/makeMove/", {
            "actorId": "player",
            "coordinates": pos,
            "sessionId": "e2e-full-game",
        })
        assert status == 200, f"Player move {i} failed: {status}"
        assert data["lastMove"][:2] == pos, f"Unexpected lastMove: {data['lastMove']}"
        assert data["error"] is None
        assert data["turn"] == 1  # Now AI's turn

        if not data["gameRunning"]:
            print(f"  Game ended after player move {i} (win)")
            return

        # AI move
        status, data = api_call("/makeMove/", {
            "actorId": "mcts",
            "coordinates": None,
            "sessionId": "e2e-full-game",
        })
        assert status == 200, f"AI move {i} failed: {status}"
        assert data["lastMove"] is not None
        assert len(data["lastMove"]) == 3
        assert data["error"] is None
        assert data["turn"] == 0  # Back to player

        if not data["gameRunning"]:
            print(f"  Game ended after AI move {i}")
            return

        print(f"  Move pair {i+1} OK: player={pos} ai={data['lastMove']}")

    print("  PASS")


def test_session_isolation():
    """Test that two concurrent sessions don't interfere."""
    print("TEST: Session isolation...")

    # Create two sessions
    for sid in ["e2e-session-A", "e2e-session-B"]:
        status, _ = api_call("/setupGame/", {
            "gamemode": "singleplayer",
            "actorIds": ["player", "mcts"],
            "actorNames": ["Player", "Agent"],
            "actorScores": [0, 0.5],
            "sessionId": sid,
        })
        assert status == 200

    # Player moves in session A
    status, data_a = api_call("/makeMove/", {
        "actorId": "player",
        "coordinates": [0, 0],
        "sessionId": "e2e-session-A",
    })
    assert status == 200
    assert data_a["lastMove"] == [0, 0, 0]

    # Player moves in session B at a different position
    status, data_b = api_call("/makeMove/", {
        "actorId": "player",
        "coordinates": [3, 3],
        "sessionId": "e2e-session-B",
    })
    assert status == 200
    assert data_b["lastMove"] == [3, 3, 0]

    # AI moves in session A
    status, data_a2 = api_call("/makeMove/", {
        "actorId": "mcts",
        "coordinates": None,
        "sessionId": "e2e-session-A",
    })
    assert status == 200
    assert data_a2["error"] is None
    assert data_a2["turn"] == 0

    # AI moves in session B
    status, data_b2 = api_call("/makeMove/", {
        "actorId": "mcts",
        "coordinates": None,
        "sessionId": "e2e-session-B",
    })
    assert status == 200
    assert data_b2["error"] is None
    assert data_b2["turn"] == 0

    print("  Both sessions processed independently")
    print("  PASS")


def test_wrong_actor_rejected():
    """Test that playing out of turn is rejected."""
    print("TEST: Wrong actor rejection...")

    api_call("/setupGame/", {
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "e2e-wrong-actor",
    })

    # AI tries to move on player's turn
    status, data = api_call("/makeMove/", {
        "actorId": "mcts",
        "coordinates": None,
        "sessionId": "e2e-wrong-actor",
    })
    assert status == 200
    assert data["error"] == "wrong actor"
    print("  PASS")


def test_invalid_coordinates_rejected():
    """Test that out-of-bounds coordinates are rejected."""
    print("TEST: Invalid coordinates rejection...")

    api_call("/setupGame/", {
        "gamemode": "singleplayer",
        "actorIds": ["player", "mcts"],
        "actorNames": ["Player", "Agent"],
        "actorScores": [0, 0.1],
        "sessionId": "e2e-bad-coords",
    })

    # Coordinates out of range
    status, data = api_call("/makeMove/", {
        "actorId": "player",
        "coordinates": [9, 9],
        "sessionId": "e2e-bad-coords",
    })
    assert status == 400
    print("  PASS")


def test_nonexistent_session_rejected():
    """Test that moves on missing sessions return 404."""
    print("TEST: Nonexistent session rejection...")

    status, data = api_call("/makeMove/", {
        "actorId": "player",
        "coordinates": [0, 0],
        "sessionId": "e2e-does-not-exist",
    })
    assert status == 404
    print("  PASS")


def test_win_detection():
    """Test that winning by vertical 4-in-a-row is detected."""
    print("TEST: Win detection (vertical)...")

    api_call("/setupGame/", {
        "gamemode": "singleplayer",
        "actorIds": ["p1", "p2"],
        "actorNames": ["P1", "P2"],
        "actorScores": [0, 0],
        "sessionId": "e2e-win-test",
    })

    # Stack 4 on pole [0,0] for p1, with p2 playing [1,1]
    for i in range(3):
        api_call("/makeMove/", {
            "actorId": "p1",
            "coordinates": [0, 0],
            "sessionId": "e2e-win-test",
        })
        api_call("/makeMove/", {
            "actorId": "p2",
            "coordinates": [1, 1],
            "sessionId": "e2e-win-test",
        })

    # Winning move
    status, data = api_call("/makeMove/", {
        "actorId": "p1",
        "coordinates": [0, 0],
        "sessionId": "e2e-win-test",
    })
    assert status == 200
    assert data["gameRunning"] is False
    assert data["winner"] == 0
    print("  PASS")


def test_game_over_no_more_moves():
    """Test that moves after game over are rejected."""
    print("TEST: No moves after game over...")

    api_call("/setupGame/", {
        "gamemode": "singleplayer",
        "actorIds": ["p1", "p2"],
        "actorNames": ["P1", "P2"],
        "actorScores": [0, 0],
        "sessionId": "e2e-post-game",
    })

    # Quick vertical win for p1
    for i in range(3):
        api_call("/makeMove/", {
            "actorId": "p1",
            "coordinates": [0, 0],
            "sessionId": "e2e-post-game",
        })
        api_call("/makeMove/", {
            "actorId": "p2",
            "coordinates": [1, 1],
            "sessionId": "e2e-post-game",
        })

    api_call("/makeMove/", {
        "actorId": "p1",
        "coordinates": [0, 0],
        "sessionId": "e2e-post-game",
    })

    # Try to move after game over (it's p2's turn technically)
    status, data = api_call("/makeMove/", {
        "actorId": "p2",
        "coordinates": [2, 2],
        "sessionId": "e2e-post-game",
    })
    assert status == 200
    assert data["error"] == "invalid move"
    print("  PASS")


if __name__ == "__main__":
    tests = [
        test_full_game_flow,
        test_session_isolation,
        test_wrong_actor_rejected,
        test_invalid_coordinates_rejected,
        test_nonexistent_session_rejected,
        test_win_detection,
        test_game_over_no_more_moves,
    ]

    failed = 0
    for test in tests:
        try:
            test()
        except AssertionError as e:
            print(f"  FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"  ERROR: {e}")
            failed += 1

    print(f"\n{'='*40}")
    print(f"Results: {len(tests) - failed}/{len(tests)} passed")

    if failed:
        print(f"FAILED: {failed} test(s)")
        sys.exit(1)
    else:
        print("ALL TESTS PASSED")
        sys.exit(0)
