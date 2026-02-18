import pygame
from src.scenes.scene import Scene

class IntroCutscene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 50)
        self.text = self.font.render("This is a cutscene.", True, (255, 255, 255))
        self.text_rect = self.text.get_rect(center=(self.game.screen_width / 2, self.game.screen_height / 2))
        self.timer = 3 * 60 # 3 secondes à 60 fps

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.game.change_scene("level1")

    def draw(self, screen):
        screen.fill((0, 0, 0))
        screen.blit(self.text, self.text_rect)

