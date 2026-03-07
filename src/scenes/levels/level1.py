import os
import pygame
from src.scenes.scene import Scene
from src.entities.player import Player


class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        # Paramètres de positionnement par défaut
        screen_height = pygame.display.get_surface().get_height()

        # Charger les éléments de fond
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds",
                         "ground.png")).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Initialisation du personnage avec sa position de départ
        self.player = Player(start_x=50, ground_y=self.ground_rect.top)

    def draw(self, screen):
        # Affichage du décor
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        # Affichage du joueur
        self.player.draw(screen)

        # Affichage des éléments parent (ex: Bouton Dev Mode)
        super().draw(screen)

    def handle_events(self, event):
        super().handle_events(event)
        # On délègue les événements de déplacement à l'entité Player
        self.player.handle_events(event)

    def update(self):
        # On met à jour la logique du joueur
        self.player.update()