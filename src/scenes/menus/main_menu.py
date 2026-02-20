import pygame
import os
from src.scenes.scene import Scene

class MainMenu(Scene):
    def __init__(self, game):
        super().__init__(game)
        # Charger l'image du bouton
        self.start_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_start_menu.jpg")).convert()
        self.infos_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_start_menu.jpg")).convert()
        self.quit_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_start_menu.jpg")).convert()

        # Redimensionner les images
        button_width = 300
        button_height = 100
        self.start_button_img = pygame.transform.scale(self.start_button_img, (button_width, button_height))
        self.infos_button_img = pygame.transform.scale(self.infos_button_img, (button_width, button_height))
        self.quit_button_img = pygame.transform.scale(self.quit_button_img, (button_width, button_height))

        # Positions des boutons
        center_x = self.game.screen_width / 2
        self.start_button_rect = self.start_button_img.get_rect(center=(center_x, self.game.screen_height / 2 - 120))
        self.options_button_rect = self.infos_button_img.get_rect(center=(center_x, self.game.screen_height / 2))
        self.quit_button_rect = self.quit_button_img.get_rect(center=(center_x, self.game.screen_height / 2 + 120))


    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.start_button_rect.collidepoint(event.pos):
                self.game.change_scene("intro_cutscene")
            elif self.options_button_rect.collidepoint(event.pos):
                # self.game.change_scene("options_menu") # TODO: Implement options scene
                print("Options button clicked")
            elif self.quit_button_rect.collidepoint(event.pos):
                self.game.quit()


    def draw(self, screen):
        screen.fill((0, 0, 0))
        screen.blit(self.start_button_img, self.start_button_rect)
        screen.blit(self.infos_button_img, self.options_button_rect)
        screen.blit(self.quit_button_img, self.quit_button_rect)
