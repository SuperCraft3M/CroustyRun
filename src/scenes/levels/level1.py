import pygame
from src.scenes.scene import Scene

class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 50)
        self.text = self.font.render("This is Level1", True, (255, 255, 255))
        self.text_rect = self.text.get_rect(center=(self.game.screen_width / 2, self.game.screen_height / 2))

    def draw(self, screen):
        screen.fill((0, 0, 0))
        screen.blit(self.text, self.text_rect)

