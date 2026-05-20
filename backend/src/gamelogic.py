import logging
from typing import List

from src.agency import Agency
from src.winchecker import WinChecker
from src.entities import (
    GameDataModel,
    GameEventModel,
    SetupDataModel,
    CheckMoveDataclass,
    CheckRunningDataclass,
    MoveDataclass,
)


logger = logging.getLogger("global_logger")


class Connect4:
    def __init__(self) -> None:
        self.win_checker = WinChecker()

    def make_move(
        self, game_event: GameEventModel, game_data: GameDataModel, agents=None
    ) -> GameDataModel:
        actor_id, coordinates = game_event.actorId, game_event.coordinates

        turn = game_data.turn
        gameboard = game_data.gameboard
        moves = game_data.moves
        id_to_move = game_data.actorIds[turn]
        actor_digit = 1 if turn == 0 else -1
        game_running = game_data.gameRunning

        if actor_id != id_to_move:
            logger.warning(
                f"Out of turn! {actor_id} made a move but it is {id_to_move}'s turn"
            )
            game_data.error = "wrong actor"
            return game_data

        # Get computer move or parse player move
        if coordinates is None:
            if agents is None:
                logger.error("No agents provided for AI move")
                game_data.error = "server error"
                return game_data
            agent = agents[turn]
            move = agent.predict_move(gameboard)
        else:
            move = MoveDataclass(coordinates[0], coordinates[1])

        move.z = sum(1 for value in gameboard[move.x][move.y] if value != 0)

        # Validate move
        validation: CheckMoveDataclass = self._check_move(move, game_running)
        if not validation.valid:
            game_data.error = "invalid move"
            logger.warning("Invalid Move, " + validation.reason)
            return game_data

        # Apply move
        game_data.gameboard[move.x][move.y][move.z] = actor_digit
        game_data.moves.append([move.x, move.y, move.z])

        running_check = self._check_running(gameboard, moves, actor_digit, turn)

        game_data.turn = 0 if turn == 1 else 1
        game_data.gameRunning = running_check.running
        game_data.winner = running_check.winner
        game_data.lastMove = [move.x, move.y, move.z]
        game_data.error = None

        logger.info(f"{id_to_move}: {game_data.lastMove}")
        return game_data

    def initialize_game_data(self, setup_data: SetupDataModel) -> GameDataModel:
        game_data = GameDataModel(
            **setup_data.model_dump(),
            gameboard=self._initialize_gameboard(),
            moves=[],
            turn=0,
            gameRunning=True,
            winner=None,
            lastMove=None,
            error=None,
        )
        return game_data

    def _initialize_gameboard(self) -> List[List[List[int]]]:
        return [[[0 for _ in range(4)] for _ in range(4)] for _ in range(4)]

    def _check_move(self, move: MoveDataclass, game_running: bool) -> CheckMoveDataclass:
        if not game_running:
            return CheckMoveDataclass(False, "Game is already over")

        if move.z > 3:
            return CheckMoveDataclass(False, "Pole already full")

        return CheckMoveDataclass(True)

    def _check_running(
        self, gameboard, moves, actor_digit, turn
    ) -> CheckRunningDataclass:
        if self.win_checker.check_win(gameboard, actor_digit):
            return CheckRunningDataclass(running=False, winner=turn)
        elif len(moves) == 64:
            return CheckRunningDataclass(running=False, winner=None)
        else:
            return CheckRunningDataclass(running=True, winner=None)
