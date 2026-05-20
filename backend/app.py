import asyncio
import logging
import time
from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from src.entities import (
    SetupDataModel,
    GameResponseModel,
    GameEventModel,
    GameDataModel,
)
from src.agency import Agency
from src.gamelogic import Connect4
from src.helper import extract_game_response

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory game session storage
game_sessions: Dict[str, GameDataModel] = {}
# Per-session agents (persisted across moves)
session_agents: Dict[str, list] = {}
# Per-session locks to prevent concurrent moves
session_locks: Dict[str, asyncio.Lock] = {}
# Track last activity for session cleanup
session_last_active: Dict[str, float] = {}

# Session TTL: 1 hour
SESSION_TTL_SECONDS = 3600

log_format = "\n%(asctime)s - %(filename)s - %(levelname)s: %(message)s\n"
logging.basicConfig(level=logging.INFO, format=log_format, datefmt="%H:%M:%S")
logger = logging.getLogger("global_logger")


def cleanup_expired_sessions():
    """Remove sessions older than TTL."""
    now = time.time()
    expired = [
        sid for sid, last in session_last_active.items()
        if now - last > SESSION_TTL_SECONDS
    ]
    for sid in expired:
        game_sessions.pop(sid, None)
        session_agents.pop(sid, None)
        session_locks.pop(sid, None)
        session_last_active.pop(sid, None)
    if expired:
        logger.info(f"Cleaned up {len(expired)} expired session(s)")


def get_session_lock(session_id: str) -> asyncio.Lock:
    if session_id not in session_locks:
        session_locks[session_id] = asyncio.Lock()
    return session_locks[session_id]


@app.post("/setupGame/")
async def setup_game(setup_data_dict: Dict) -> GameResponseModel:
    cleanup_expired_sessions()

    setup_data = SetupDataModel(**setup_data_dict)
    connect4 = Connect4()

    game_data = connect4.initialize_game_data(setup_data)
    session_id = game_data.sessionId

    # Create agents once per session and persist them
    agency = Agency()
    agents = agency.select(
        actor_ids=game_data.actorIds,
        actor_scores=game_data.actorScores,
    )

    game_sessions[session_id] = game_data
    session_agents[session_id] = agents
    session_locks[session_id] = asyncio.Lock()
    session_last_active[session_id] = time.time()

    logger.info(f"Game session created: {session_id}")
    return extract_game_response(game_data)


@app.post("/makeMove/")
async def make_move(game_event_dict: Dict) -> GameResponseModel:
    game_event = GameEventModel(**game_event_dict)
    session_id = game_event.sessionId

    if session_id not in game_sessions:
        raise HTTPException(status_code=404, detail="Game session does not exist")

    # Validate coordinates bounds
    if game_event.coordinates is not None:
        if len(game_event.coordinates) != 2:
            raise HTTPException(status_code=400, detail="Coordinates must be [x, y]")
        x, y = game_event.coordinates
        if not (0 <= x <= 3 and 0 <= y <= 3):
            raise HTTPException(status_code=400, detail="Coordinates out of bounds (0-3)")

    lock = get_session_lock(session_id)

    async with lock:
        game_data = game_sessions[session_id]
        agents = session_agents.get(session_id)
        connect4 = Connect4()
        new_game_data = connect4.make_move(game_event, game_data, agents=agents)
        game_sessions[session_id] = new_game_data
        session_last_active[session_id] = time.time()

    return extract_game_response(new_game_data)
