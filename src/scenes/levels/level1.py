import os
import pygame
from src.scenes.scene import Scene
from src.entities.player import Player


class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        # Définir la longueur du niveau
        self.level_width = 3000

        # Paramètres de positionnement par défaut
        screen_height = pygame.display.get_surface().get_height()

        # Charger les éléments de fond
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds",
                         "ground.png")).convert_alpha()

        # Chargement des éléments de gameplay
        self.ladder_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "ladder.png")).convert_alpha()
        self.obstacle_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "block_unbreakable.png")).convert_alpha()
        self.brick_img1 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "brickV1.png")).convert_alpha()
        self.brick_img2 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "brickV1.png")).convert_alpha()
        self.luckyCrousty = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "luckyCrousty.png")).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Initialisation du personnage avec sa position de départ
        self.player = Player(start_x=50, ground_y=self.ground_rect.top)

        # Définit le décalage de la caméra
        self.camera_offset_x = 0

    def draw(self, screen):

        # Affichage du décor
        screen.blit(self.background_img, self.background_rect)

        ground_width = self.ground.get_width()
        for x in range(0, self.level_width, ground_width):
            temp_ground_rect = self.ground_rect.copy()
            temp_ground_rect.x = x - self.camera_offset_x

            screen.blit(self.ground, temp_ground_rect)

        # Affichage du joueur
        self.player.draw(screen, self.camera_offset_x)

        # Affichage des éléments parent (ex: Bouton Dev Mode)
        super().draw(screen)

    def handle_events(self, event):
        super().handle_events(event)
        # On délègue les événements de déplacement à l'entité Player
        self.player.handle_events(event)

    def update(self):
        # On met à jour la logique du joueur
        self.player.update()
        if self.player.rect.right > self.level_width:
            self.player.rect.right = self.level_width
        # Mise a jour du mouvement de la caméra
        self.camera_offset_x = max(0,
                                   min(self.player.rect.centerx - (self.game.screen_width / 2), self.level_width - self.game.screen_width)
                                   )

