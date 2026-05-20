import math
import random

from copy import deepcopy
from typing import List, Optional
from abc import ABC, abstractmethod
from src.winchecker import WinChecker
from src.entities import MoveDataclass


class AgentInterface(ABC):
    name = "default"

    @abstractmethod
    def __init__(self, strength: float):
        pass

    @abstractmethod
    def predict_move(self, gameboard: List[List[List[int]]]) -> MoveDataclass:
        pass


class Node:
    def __init__(self, parent, digit, gameboard, building_action: Optional[MoveDataclass]):
        self.parent: Optional["Node"] = parent
        self.digit = digit
        self.gameboard = gameboard
        self.building_action = building_action

        self.n: int = 0
        self.w: float = 0

        self.terminal = False
        self.reward = None

        self.untried_actions = _find_possible_actions(gameboard)
        self.children: List["Node"] = []

    def recommended_action(self):
        child = max(self.children, key=lambda c: c.n)
        return child.building_action

    def max_ucb1(self, c: float):
        weights = [
            (child.w / child.n) + c * math.sqrt(2 * math.log(self.n) / child.n)
            for child in self.children
        ]
        return self.children[weights.index(max(weights))]


class MCTSAgent(AgentInterface):
    name = "mcts"

    def __init__(self, strength: float):
        min_iterations = 200
        max_iterations = 2000
        self.iterations = int(
            (max_iterations - min_iterations) * strength + min_iterations
        )
        self.c = math.sqrt(2)
        self.win_checker = WinChecker()
        self.mcts_rewards = {"win": 1, "draw": 0, "valid_move": 0}

    def predict_move(self, gameboard: List[List[List[int]]]) -> MoveDataclass:
        protago_digit, antago_digit = _get_actor_digits(gameboard)
        self._protago_digit = protago_digit
        self._antago_digit = antago_digit

        root = Node(
            parent=None,
            digit=antago_digit,
            gameboard=gameboard,
            building_action=None,
        )

        for _ in range(self.iterations):
            reward, done, node = self._select(root)
            if not done:
                reward = self._simulate(node)
            self._backpropagate(node, reward)

        return root.recommended_action()

    def _select(self, node: Node):
        while not node.untried_actions and not node.terminal:
            node = node.max_ucb1(self.c)

        if node.untried_actions and not node.terminal:
            reward, done, child = self._expand(node)
            return reward, done, child

        return node.reward, node.terminal, node

    def _expand(self, parent: Node):
        action = parent.untried_actions.pop()
        reward, done, gameboard, digit = self._simulate_step(
            parent.digit, parent.gameboard, action
        )

        child = Node(
            parent=parent,
            digit=digit,
            gameboard=gameboard,
            building_action=action,
        )

        if done:
            child.terminal = True
            child.reward = reward

        parent.children.append(child)
        return reward, done, child

    def _simulate_step(self, parent_digit, parent_gameboard, action: MoveDataclass):
        gameboard = deepcopy(parent_gameboard)
        digit = 1 if parent_digit == -1 else -1

        action.z = sum(1 for value in gameboard[action.x][action.y] if value != 0)
        gameboard[action.x][action.y][action.z] = digit

        if self.win_checker.check_win(gameboard, digit):
            reward = self.mcts_rewards["win"]
            if digit == self._antago_digit:
                reward *= -1
            return reward, True, gameboard, digit

        if not any(
            height == 0 for column in gameboard for row in column for height in row
        ):
            return self.mcts_rewards["draw"], True, gameboard, digit

        return self.mcts_rewards["valid_move"], False, gameboard, digit

    def _simulate(self, node: Node) -> float:
        gameboard = node.gameboard
        digit = node.digit

        done = False
        while not done:
            action = random.choice(_find_possible_actions(gameboard))
            reward, done, gameboard, digit = self._simulate_step(
                digit, gameboard, action
            )

        return reward

    def _backpropagate(self, node: Node, reward: float) -> None:
        if node.digit == self._antago_digit:
            reward *= -1

        while node is not None:
            node.n += 1
            node.w += reward
            node = node.parent
            reward *= -1


class Agency:
    def __init__(self):
        self.agent_dict = {"mcts": MCTSAgent}

    def select(self, actor_ids: List[str], actor_scores: List[float]):
        agents = []
        for actor_id, actor_score in zip(actor_ids, actor_scores):
            agent_class = self.agent_dict.get(actor_id)
            if agent_class:
                agents.append(agent_class(actor_score))
            else:
                agents.append(None)
        return agents


def _find_possible_actions(gameboard: List[List[List[int]]]) -> List[MoveDataclass]:
    possible_moves = []
    for row in range(4):
        for col in range(4):
            for height in range(4):
                if gameboard[row][col][height] == 0:
                    possible_moves.append(MoveDataclass(x=row, y=col, z=height))
                    break
    return possible_moves


def _get_actor_digits(gameboard):
    flat = [digit for row in gameboard for column in row for digit in column]
    delta = flat.count(1) - flat.count(-1)
    player_digit = 1 if delta == 0 else -1
    opponent_digit = -1 * player_digit
    return player_digit, opponent_digit
