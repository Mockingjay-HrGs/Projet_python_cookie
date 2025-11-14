
import pygame
from core.ui import Button
from core.state import GameState
from core.save import SaveManager

class GameScreen:
    def __init__(self, app, state: GameState, save_manager: SaveManager):
        self.app = app
        self.state = state
        self.save_manager = save_manager

        self.font_big = pygame.font.SysFont("arial", 40, bold=True)
        self.font_med = pygame.font.SysFont("arial", 22, bold=True)
        self.font_small = pygame.font.SysFont("arial", 18)

        self.cookie_center = (260, 380)
        self.cookie_radius = 120
        self.cookie_rect = pygame.Rect(self.cookie_center[0]-self.cookie_radius, self.cookie_center[1]-self.cookie_radius, self.cookie_radius*2, self.cookie_radius*2)

        self.buttons_buildings = []
        self.buttons_upgrades = []
        self.btn_back = Button((20, 20, 150, 44), "← Menu", self.font_med, on_click=lambda: self.app.set_screen(self.app.menu_screen))
        self.btn_save = Button((180, 20, 140, 44), "Sauver (S)", self.font_small, on_click=self._save)
        self.btn_load = Button((330, 20, 140, 44), "Charger (L)", self.font_small, on_click=self._load)

        self._build_shop_buttons()
        self._build_upgrade_buttons()

    def _build_shop_buttons(self):
        # Batiments à droite
        start_x = 740
        start_y = 180
        w, h = 460, 70
        gap = 16
        self.buttons_buildings.clear()
        for i, (name, b) in enumerate(self.state.buildings.items()):
            rect = (start_x, start_y + i*(h+gap), w, h)
            def make_cb(n=name):
                return lambda: self.state.buy_building(n)
            btn = Button(rect, "", self.font_med, on_click=make_cb(), align="left", padding=14)
            self.buttons_buildings.append((btn, name))

    def _build_upgrade_buttons(self):
        # Bottom row for upgrades
        start_x = 32
        start_y = 600
        h = 70
        gap = 18
        total_buttons = 2 + len(self.state.buildings)
        avail_width = self.app.size[0] - 2 * start_x - gap * (total_buttons - 1)
        w = avail_width // total_buttons
        x = start_x
        btn_click = Button((x, start_y, w, h), "", self.font_med,
                           on_click=self.state.buy_click_upgrade, align="left")
        x += w + gap

        btn_global = Button((x, start_y, w, h), "", self.font_med,
                            on_click=self.state.buy_global_upgrade, align="left")
        x += w + gap

        self.buttons_upgrades = [("click", btn_click), ("global", btn_global)]
        for name in self.state.buildings.keys():
            def make_cb(n=name):
                return lambda: self.state.buy_building_upgrade(n)

            btn = Button((x, start_y, w, h), "", self.font_med,
                         on_click=make_cb(), align="left")
            self.buttons_upgrades.append((("building", name), btn))
            x += w + gap

    def _save(self):
        self.save_manager.save(self.state)

    def _load(self):
        self.state = self.save_manager.load()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.set_screen(self.app.menu_screen)
            if event.key == pygame.K_s:
                self._save()
            if event.key == pygame.K_l:
                self._load()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._point_in_circle(event.pos, self.cookie_center, self.cookie_radius):
                self.state.click()

        self.btn_back.handle_event(event)
        self.btn_save.handle_event(event)
        self.btn_load.handle_event(event)

        for btn, _name in self.buttons_buildings:
            btn.handle_event(event)
        for _kind, btn in self.buttons_upgrades:
            btn.handle_event(event)

    def update(self, dt):
        self.state.apply_passive(dt)
        # bouton buildings
        for btn, name in self.buttons_buildings:
            b = self.state.buildings[name]
            line1 = f"{name}  x{b.count}"
            line2 = f"+{b.base_cps:.2f} cps  |  Coût: {b.cost_next():.0f}"
            btn.text = f"{line1}\n{line2}"
            btn.set_enabled(self.state.can_afford(b.cost_next()))

        # upgrades
        for kind, btn in self.buttons_upgrades:
            if kind == "click":
                cost = self.state.click_upgrade.next_cost()
                lvl = self.state.click_upgrade.level
                line1 = f"Upgrade Clic (lvl {lvl})"
                line2 = f"+{self.state.click_upgrade.increment:.0f}/clic | Coût: {cost:.0f}"
                btn.text = f"{line1}\n{line2}"
                btn.set_enabled(self.state.can_afford(cost))
            elif kind == "global":
                cost = self.state.global_upgrade.next_cost()
                lvl = self.state.global_upgrade.level
                mult = self.state.global_upgrade.multiplier_per_level
                line1 = f"Multiplicateur Global (lvl {lvl})"
                line2 = f"x{mult:.2f}/lvl | Coût: {cost:.0f}"
                btn.text = f"{line1}\n{line2}"
                btn.set_enabled(self.state.can_afford(cost))
            else:
                (_t, name) = kind
                cost = self.state.building_upgrade.next_cost(name)
                lvl = self.state.building_upgrade.level_by_building.get(name, 0)
                mult = self.state.building_upgrade.multiplier_per_level
                line1 = f"Upgrade {name} (lvl {lvl})"
                line2 = f"x{mult:.2f}/lvl | Coût: {cost:.0f}"
                btn.text = f"{line1}\n{line2}"
                btn.set_enabled(self.state.can_afford(cost))

    def draw(self, surface):
        surface.fill((35, 32, 40))
        # header
        self.btn_back.draw(surface)
        self.btn_save.draw(surface)
        self.btn_load.draw(surface)

        # cookie (left)
        pygame.draw.circle(surface, (180, 120, 60), self.cookie_center, self.cookie_radius)
        pygame.draw.circle(surface, (100, 70, 40), self.cookie_center, self.cookie_radius, width=4)
        self._draw_chips(surface)

        # stats
        cookies_txt = self.font_big.render(f"Cookies: {self.state.cookies:.0f}", True, (240, 230, 200))
        cps_txt = self.font_med.render(f"Production: {self.state.total_cps():.2f} / sec", True, (220, 210, 200))
        click_txt = self.font_small.render(f"Puissance de clic: +{self.state.click_power:.0f}", True, (200, 200, 200))
        surface.blit(cookies_txt, (40, 60))
        surface.blit(cps_txt, (40, 110))
        surface.blit(click_txt, (40, 138))

        # shop panel (right)
        pygame.draw.rect(surface, (28, 28, 34), (720, 100, 520, 500), border_radius=12)
        pygame.draw.rect(surface, (0, 0, 0), (720, 100, 520, 500), 2, border_radius=12)
        shop_title = self.font_big.render("Boutique", True, (230, 230, 240))
        surface.blit(shop_title, (740, 106))

        for btn, _name in self.buttons_buildings:
            btn.draw(surface)

        # upgrades row bg
        pygame.draw.rect(surface, (28, 28, 34), (20, 560, 1220, 120), border_radius=12)
        pygame.draw.rect(surface, (0, 0, 0), (20, 560, 1220, 120), 2, border_radius=12)
        up_title = self.font_med.render("Améliorations", True, (230,230,240))
        surface.blit(up_title, (32, 566))
        for _kind, btn in self.buttons_upgrades:
            btn.draw(surface)

    def _draw_chips(self, surface):
        offsets = [(-60, -40), (50, -50), (20, 20), (-30, 60), (70, 40), (-80, 10)]
        for ox, oy in offsets:
            pygame.draw.circle(surface, (70, 40, 20), (self.cookie_center[0]+ox, self.cookie_center[1]+oy), 10)

    @staticmethod
    def _point_in_circle(p, center, radius):
        dx = p[0]-center[0]
        dy = p[1]-center[1]
        return (dx*dx + dy*dy) <= (radius*radius)
