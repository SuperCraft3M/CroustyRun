import pygame
from src.scenes.scene import Scene

class MainMenu(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 74)
        self.text = self.font.render("Start Game", True, (255, 255, 255))
        self.text_rect = self.text.get_rect(center=(self.game.screen_width / 2, self.game.screen_height / 2))

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.text_rect.collidepoint(event.pos):
                self.game.change_scene("intro_cutscene")

    def draw(self, screen):
        screen.fill((0, 0, 0))
        screen.blit(self.text, self.text_rect)

