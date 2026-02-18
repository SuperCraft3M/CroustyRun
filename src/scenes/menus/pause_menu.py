import pygame
from src.scenes.scene import Scene

class PauseMenu(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 74)
        self.text = self.font.render("Resume", True, (255, 255, 255))
        self.text_rect = self.text.get_rect(center=(self.game.screen_width / 2, self.game.screen_height / 2))
        self.previous_scene = None

    def enter(self):
        self.previous_scene = self.game.current_scene_name

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.text_rect.collidepoint(event.pos):
                self.game.change_scene(self.previous_scene)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_scene(self.previous_scene)

    def draw(self, screen):
        # Dessine la scène précédente en fond
        self.game.scenes[self.previous_scene].draw(screen)

        # Dessine un overlay semi-transparent
        overlay = pygame.Surface((self.game.screen_width, self.game.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0, 0))

        # Dessine le texte du menu pause
        screen.blit(self.text, self.text_rect)
