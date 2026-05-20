from typing import List

from src.entities import GameResponseModel


def extract_game_response(game_data) -> GameResponseModel:
    game_data_dict = game_data.model_dump()
    game_response = {
        key: val
        for key, val in game_data_dict.items()
        if key in GameResponseModel.model_fields.keys()
    }
    return GameResponseModel(**game_response)
