from pydantic import BaseModel
from typing import List, Optional, Any
from dataclasses import dataclass, field


@dataclass
class CheckMoveDataclass:
    valid: bool
    reason: Optional[str] = None


@dataclass
class CheckRunningDataclass:
    running: bool
    winner: Optional[int]


@dataclass
class MoveDataclass:
    x: int
    y: int
    z: Optional[int] = field(default=None)


class SetupDataModel(BaseModel):
    gamemode: str
    actorIds: List[str]
    actorNames: List[str]
    actorScores: List[float]
    sessionId: str


class GameEventModel(BaseModel):
    actorId: str
    coordinates: Optional[List[int]]
    sessionId: str


class GameResponseModel(BaseModel):
    turn: int
    gameRunning: bool
    winner: Optional[int]
    lastMove: Optional[List[int]]
    error: Optional[str]


class GameDataModel(SetupDataModel, GameResponseModel):
    gameboard: List[List[List[int]]]
    moves: List[Any]

    class Config:
        arbitrary_types_allowed = True
