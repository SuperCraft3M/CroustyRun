import os
import time

import pygame.mixer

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
        self.start_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_play.png")).convert_alpha()
        self.infos_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_ranking.png")).convert_alpha()
        self.quit_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_leave.png")).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Positions des boutons
        self.quit_button_rect = self.quit_button_img.get_rect(midbottom=(center_x, self.game.screen_height - 50))
        self.options_button_rect = self.infos_button_img.get_rect(midbottom=(center_x, self.quit_button_rect.top - 20))
        self.start_button_rect = self.start_button_img.get_rect(midbottom=(center_x, self.options_button_rect.top - 20))

        # Précharger le son de clic
        self.click_sound = pygame.mixer.Sound(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "sounds", "click.mp3"))


    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.start_button_rect.collidepoint(event.pos):
                self.click_sound.play()

                self.game.timer.accumulated_time = 0
                self.game.timer.running = False

                for scene_name, scene_instance in self.game.scenes.items():
                    if "level" in scene_name or "cutscene" in scene_name:
                        self.game.scenes[scene_name] = scene_instance.__class__(self.game)
                self.game.change_scene("intro_cutscene")

            elif self.options_button_rect.collidepoint(event.pos):
                self.click_sound.play()
                self.game.change_scene("leaderboard")
            elif self.quit_button_rect.collidepoint(event.pos):
                self.click_sound.play()
                time.sleep(0.3)  # Attendre que le son soit joué
                quit_game()


    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        screen.blit(self.start_button_img, self.start_button_rect)
        screen.blit(self.infos_button_img, self.options_button_rect)
        screen.blit(self.quit_button_img, self.quit_button_rect)
        super().draw(screen)
