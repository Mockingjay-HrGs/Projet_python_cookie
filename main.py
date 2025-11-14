
import pygame, sys
from core.menu import MenuScreen, CreditsScreen
from core.game import GameScreen
from core.state import GameState
from core.save import SaveManager

class App:
    def __init__(self, width=1280, height=720):
        pygame.init()
        pygame.display.set_caption("Cookie Clicker - Pygame")
        self.size = (width, height)
        self.screen = pygame.display.set_mode(self.size)
        self.clock = pygame.time.Clock()
        self.running = True

        self.save_manager = SaveManager("save.json")
        self.state = GameState()

        # screens
        self.menu_screen = MenuScreen(self)
        self.credits_screen = CreditsScreen(self)
        self.game_screen = GameScreen(self, self.state, self.save_manager)
        self.current = self.menu_screen

    def set_screen(self, screen):
        self.current = screen

    def new_game(self):
        self.state = GameState()
        self.game_screen = GameScreen(self, self.state, self.save_manager)
        self.set_screen(self.game_screen)

    def load_game(self):
        self.state = self.save_manager.load()
        self.game_screen = GameScreen(self, self.state, self.save_manager)
        self.set_screen(self.game_screen)

    def quit(self):
        self.running = False

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0  # seconds
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.current.handle_event(event)
            self.current.update(dt)
            self.current.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit(0)

if __name__ == "__main__":
    App().run()
