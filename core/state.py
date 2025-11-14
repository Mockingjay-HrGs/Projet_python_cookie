
from dataclasses import dataclass, asdict
from typing import Dict
from models.building import Building

@dataclass
class ClickUpgrade:
    level: int = 0
    base_cost: float = 50.0
    cost_factor: float = 1.7
    increment: float = 1.0  # + cookies per click per level

    def next_cost(self) -> float:
        return self.base_cost * (self.cost_factor ** self.level)

@dataclass
class BuildingUpgrade:
    # multiplicateur par bâtiment
    level_by_building: Dict[str, int]
    base_cost: float = 100.0
    cost_factor: float = 1.8
    multiplier_per_level: float = 1.25

    def next_cost(self, building_name: str) -> float:
        lvl = self.level_by_building.get(building_name, 0)
        return self.base_cost * (self.cost_factor ** lvl)

@dataclass
class GlobalUpgrade:
    level: int = 0
    base_cost: float = 200.0
    cost_factor: float = 2.0
    multiplier_per_level: float = 1.10  # +10% par niveau

    def next_cost(self) -> float:
        return self.base_cost * (self.cost_factor ** self.level)

class GameState:
    def __init__(self):
        # état principal
        self.cookies: float = 0.0
        self.click_power: float = 1.0
        self.global_multiplier: float = 1.0

        # bâtiments
        self.buildings: Dict[str, Building] = {
            "Grand-mère": Building("Grand-mère", base_cost=15, base_cps=0.1),
            "Ferme": Building("Ferme", base_cost=100, base_cps=1.0),
            "Usine": Building("Usine", base_cost=1000, base_cps=8.0),
        }

        # upgrades
        self.click_upgrade = ClickUpgrade()
        self.building_upgrade = BuildingUpgrade(level_by_building={k:0 for k in self.buildings})
        self.global_upgrade = GlobalUpgrade()

    # logique de production
    def total_cps(self) -> float:
        cps = 0.0
        for b in self.buildings.values():
            cps += b.cps()
        return cps * self.global_multiplier

    def apply_passive(self, dt: float):
        self.cookies += self.total_cps() * dt

    def click(self):
        self.cookies += self.click_power

    # achats
    def can_afford(self, cost: float) -> bool:
        return self.cookies >= cost

    def buy_building(self, name: str) -> bool:
        b = self.buildings[name]
        cost = b.cost_next()
        if self.can_afford(cost):
            self.cookies -= cost
            b.count += 1
            return True
        return False

    def buy_click_upgrade(self) -> bool:
        cost = self.click_upgrade.next_cost()
        if self.can_afford(cost):
            self.cookies -= cost
            self.click_upgrade.level += 1
            self.click_power += self.click_upgrade.increment
            return True
        return False

    def buy_building_upgrade(self, name: str) -> bool:
        cost = self.building_upgrade.next_cost(name)
        if self.can_afford(cost):
            self.cookies -= cost
            lvl = self.building_upgrade.level_by_building.get(name, 0) + 1
            self.building_upgrade.level_by_building[name] = lvl
            # applique le multiplicateur
            self.buildings[name].multiplier = (self.building_upgrade.multiplier_per_level ** lvl)
            return True
        return False

    def buy_global_upgrade(self) -> bool:
        cost = self.global_upgrade.next_cost()
        if self.can_afford(cost):
            self.cookies -= cost
            self.global_upgrade.level += 1
            self.global_multiplier = (self.global_upgrade.multiplier_per_level ** self.global_upgrade.level)
            return True
        return False

    # persistance
    def to_dict(self) -> dict:
        return {
            "cookies": self.cookies,
            "click_power": self.click_power,
            "global_multiplier": self.global_multiplier,
            "buildings": {k: b.to_dict() for k, b in self.buildings.items()},
            "click_upgrade": asdict(self.click_upgrade),
            "building_upgrade": {
                "level_by_building": dict(self.building_upgrade.level_by_building),
                "base_cost": self.building_upgrade.base_cost,
                "cost_factor": self.building_upgrade.cost_factor,
                "multiplier_per_level": self.building_upgrade.multiplier_per_level,
            },
            "global_upgrade": asdict(self.global_upgrade),
        }

    @staticmethod
    def from_dict(d: dict) -> "GameState":
        s = GameState()
        s.cookies = d.get("cookies", 0.0)
        s.click_power = d.get("click_power", 1.0)
        s.global_multiplier = d.get("global_multiplier", 1.0)
        # buildings
        s.buildings = {k: Building.from_dict(v) for k, v in d["buildings"].items()}
        # upgrades
        cu = d.get("click_upgrade", {})
        s.click_upgrade.level = cu.get("level", 0)
        s.click_upgrade.base_cost = cu.get("base_cost", s.click_upgrade.base_cost)
        s.click_upgrade.cost_factor = cu.get("cost_factor", s.click_upgrade.cost_factor)
        s.click_upgrade.increment = cu.get("increment", s.click_upgrade.increment)

        bu = d.get("building_upgrade", {})
        s.building_upgrade.level_by_building = bu.get("level_by_building", {k:0 for k in s.buildings})
        s.building_upgrade.base_cost = bu.get("base_cost", s.building_upgrade.base_cost)
        s.building_upgrade.cost_factor = bu.get("cost_factor", s.building_upgrade.cost_factor)
        s.building_upgrade.multiplier_per_level = bu.get("multiplier_per_level", s.building_upgrade.multiplier_per_level)

        gu = d.get("global_upgrade", {})
        s.global_upgrade.level = gu.get("level", 0)
        s.global_upgrade.base_cost = gu.get("base_cost", s.global_upgrade.base_cost)
        s.global_upgrade.cost_factor = gu.get("cost_factor", s.global_upgrade.cost_factor)
        s.global_upgrade.multiplier_per_level = gu.get("multiplier_per_level", s.global_upgrade.multiplier_per_level)

        # recalc building multipliers from levels
        for name, lvl in s.building_upgrade.level_by_building.items():
            if name in s.buildings:
                s.buildings[name].multiplier = (s.building_upgrade.multiplier_per_level ** lvl)
        # recalc global multiplier
        s.global_multiplier = (s.global_upgrade.multiplier_per_level ** s.global_upgrade.level)
        return s
