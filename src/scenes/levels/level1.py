import os
import pygame
from src.scenes.scene import Scene

class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        # Paramètres de positionnement par défaut
        screen_height = pygame.display.get_surface().get_height()

        # Charger les éléments de fond
        self.background_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "ground.png")).convert_alpha()

        # Chargement de l'image du personnage
        self.character_img1 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "player1.png")).convert_alpha()
        self.character_img2 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "player2.png")).convert_alpha()
        self.character_img3 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "player3.png")).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Placer le personnage au sol, à gauche de l'écran
        self.character_rect = self.character_img1.get_rect(bottomleft=(50, self.ground_rect.top))

        # Après le chargement de tous les éléments, on peut initialiser l'animation du personnage
        self.animation_index = 0
        self.current_character_img = self.character_img1
        self.pressed_keys = []
        self.animation_timer = 0
        self.animation_delay = 8  # Mettre à jour l'animation toutes les 5 images
        self.last_direction = 1  # 1 pour droite, -1 pour gauche

    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)
        # Affiche le personnage avec l'image actuelle
        screen.blit(self.current_character_img, self.character_rect)
        super().draw(screen)

    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_d, pygame.K_RIGHT, pygame.K_q, pygame.K_LEFT]:
                if event.key not in self.pressed_keys:
                    self.pressed_keys.append(event.key)
        elif event.type == pygame.KEYUP:
            if event.key in self.pressed_keys:
                self.pressed_keys.remove(event.key)

    def update(self):
        if self.pressed_keys:
            key = self.pressed_keys[-1]
            if key in [pygame.K_d, pygame.K_RIGHT]:
                self.move_character(1)
            elif key in [pygame.K_q, pygame.K_LEFT]:
                self.move_character(-1)
        else:
            # SI ON VEUT QUE L'ANIMATION NE SE REST PAS A L'ARRET, ON COMMENCE CE BLOC ICI
            # Personnage à l'arrêt, on réinitialise l'animation à l'image de base
            self.animation_index = 0
            self.animation_timer = 0
            img = self.character_img1  # Image de base
            if self.last_direction == -1:
                self.current_character_img = pygame.transform.flip(img, True, False)
            else:
                self.current_character_img = img
            # ET ON DECOMMENTE LE SUIVANT
            # pass


    def move_character(self, direction):
        # direction: 1 = droite, -1 = gauche
        self.character_rect.x += 5 * direction

        # Empêche le personnage de sortir de l'écran par la gauche
        if self.character_rect.left < 0:
            self.character_rect.left = 0

        self.last_direction = direction

        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 3
            img = [self.character_img1, self.character_img2, self.character_img3][self.animation_index]

            if direction == 1:
                self.current_character_img = img
            else:
                # Inverse l'image horizontalement pour la gauche
                self.current_character_img = pygame.transform.flip(img, True, False)
