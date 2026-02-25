import os

from src.config import isDevMode
from src.scenes.scene import Scene
from src.utils.functions import *

class MainMenu(Scene):
    def __init__(self, game):
        super().__init__(game)

        # Initialisation de la police
        self.font = pygame.font.Font(None, 36)

        # Paramètres de positionnement par défaut
        center_x = self.game.screen_width / 2
        screen_height = pygame.display.get_surface().get_height()

        # Charger les éléments de fond
        self.background_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "ground.png")).convert_alpha()

        # Charger l'image du
        # convert_alpha() est utilisé pour les images avec transparence, comme les boutons, afin de préserver les zones transparentes [CONSOMME PLUS DE PROCESSEUR]
        self.start_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_start_menu.png")).convert_alpha()
        self.infos_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_start_menu.png")).convert_alpha()
        self.quit_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_start_menu.png")).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Positions des boutons
        self.quit_button_rect = self.quit_button_img.get_rect(midbottom=(center_x, self.game.screen_height - 50))
        self.options_button_rect = self.infos_button_img.get_rect(midbottom=(center_x, self.quit_button_rect.top - 20))
        self.start_button_rect = self.start_button_img.get_rect(midbottom=(center_x, self.options_button_rect.top - 20))


        # Elements du DEVMODE
        if isDevMode:
            self.dev_mode_text = self.font.render("DEVMODE", True, (255, 0, 0))
            self.dev_mode_rect = self.dev_mode_text.get_rect(topright=(self.game.screen_width - 10, 10))


    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.start_button_rect.collidepoint(event.pos):
                self.game.change_scene("intro_cutscene")
            elif self.options_button_rect.collidepoint(event.pos):
                # self.game.change_scene("options_menu") # TODO: Implement options scene
                print("Options button clicked")
            elif self.quit_button_rect.collidepoint(event.pos):
                quit_game()
            # DEVMODE : Scene de choix automatique de la scene
            elif self.dev_mode_rect.collidepoint(event.pos):
                self.game.change_scene("devModeScene")


    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        screen.blit(self.start_button_img, self.start_button_rect)
        screen.blit(self.infos_button_img, self.options_button_rect)
        screen.blit(self.quit_button_img, self.quit_button_rect)

        if isDevMode:
            screen.blit(self.dev_mode_text, self.dev_mode_rect)
