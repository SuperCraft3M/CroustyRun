from src.utils.functions import *

class Scene:
    def __init__(self, game):
        self.game = game
        self.font = pygame.font.Font(None, 36)
        self.dev_mode_rect = None
        self._dev_mode_text = self.font.render("DEVMODE", True, (255, 0, 0))

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.dev_mode_rect and self.dev_mode_rect.collidepoint(event.pos):
                self.game.change_scene("devModeScene")

    def update(self):
        pass

    def draw(self, screen):
        self.dev_mode_rect = draw_dev_mode_button(screen, self.font)

    def enter(self):
        pass

    def exit(self):
        pass
