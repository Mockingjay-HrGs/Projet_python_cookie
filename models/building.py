
from dataclasses import dataclass, asdict

@dataclass
class Building:
    name: str
    base_cost: float
    base_cps: float
    count: int = 0
    cost_factor: float = 1.15
    multiplier: float = 1.0  # multiplicateur propre au bâtiment via upgrade

    def cost_next(self) -> float:
        # coût pour l'achat de la prochaine unité
        return self.base_cost * (self.cost_factor ** self.count)

    def buy(self, cookies: float) -> float:
        c = self.cost_next()
        if cookies >= c:
            self.count += 1
            return cookies - c
        return cookies

    def cps(self) -> float:
        return self.count * self.base_cps * self.multiplier

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Building":
        return Building(**d)
