
import pygame
from core.ui import Button

class MenuScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("arial", 64, bold=True)
        self.font_btn = pygame.font.SysFont("arial", 28, bold=True)
        self.buttons = []
        self._build_ui()

    def _build_ui(self):
        w, h = self.app.size
        btn_w, btn_h = 320, 60
        start_y = h//2 - 2*btn_h
        gap = 20
        labels_callbacks = [
            ("Nouvelle partie", self.app.new_game),
            ("Charger une partie", self.app.load_game),
            ("Crédits", lambda: self.app.set_screen(self.app.credits_screen)),
            ("Quitter", self.app.quit),
        ]
        for i, (lbl, cb) in enumerate(labels_callbacks):
            rect = (w//2 - btn_w//2, start_y + i*(btn_h+gap), btn_w, btn_h)
            self.buttons.append(Button(rect, lbl, self.font_btn, on_click=cb))

    def handle_event(self, event):
        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((30, 30, 35))
        title = self.font_title.render("Cookie Clicker - Pygame", True, (240, 220, 200))
        title_rect = title.get_rect(center=(self.app.size[0]//2, 140))
        surface.blit(title, title_rect)
        for b in self.buttons:
            b.draw(surface)

class CreditsScreen:
    def __init__(self, app):
        self.app = app
        self.font_title = pygame.font.SysFont("arial", 48, bold=True)
        self.font_text = pygame.font.SysFont("arial", 24)
        self.font_btn = pygame.font.SysFont("arial", 24, bold=True)
        self.btn_back = Button((20, 20, 140, 44), "← Retour", self.font_btn, on_click=lambda: self.app.set_screen(self.app.menu_screen))

    def handle_event(self, event):
        self.btn_back.handle_event(event)

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((25, 25, 30))
        title = self.font_title.render("Crédits", True, (230, 230, 240))
        surface.blit(title, (50, 100))
        lines = [
            "Projet pédagogique — Cookie Clicker du pauvre",
            "Technos : Python 3, Pygame 2",
            "Architecturé en POO (SOLID-friendly)",
            "Conception : États, Écrans, UI, Modèles",
        ]
        y = 180
        for line in lines:
            surf = self.font_text.render(line, True, (220, 220, 220))
            surface.blit(surf, (50, y))
            y += 36
        self.btn_back.draw(surface)
