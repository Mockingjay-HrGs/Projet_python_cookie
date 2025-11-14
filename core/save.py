
import json, os
from core.state import GameState

class SaveManager:
    def __init__(self, path: str = "save.json"):
        self.path = path

    def save(self, state: GameState):
        data = state.to_dict()
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self) -> GameState:
        if not os.path.exists(self.path):
            return GameState()
        with open(self.path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return GameState.from_dict(data)
