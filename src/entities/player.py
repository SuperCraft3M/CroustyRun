import os
import pygame

class Player:
    def __init__(self, start_x, ground_y):
        # Chargement des images du personnage
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")
        self.images = [
            pygame.image.load(os.path.join(base_path, "player1.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "player2.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "player3.png")).convert_alpha()
        ]

        # Initialisation de la position
        self.rect = self.images[0].get_rect(bottomleft=(start_x, ground_y))

        # Variables d'animation et d'état
        self.animation_index = 0
        self.current_image = self.images[0]
        self.pressed_keys = []
        self.animation_timer = 0
        self.animation_delay = 8  # Mettre à jour l'animation toutes les 8 frames
        self.last_direction = 1   # 1 pour droite, -1 pour gauche

    def handle_events(self, event):
        """Gère les entrées clavier pour le joueur."""
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_d, pygame.K_RIGHT, pygame.K_q, pygame.K_LEFT]:
                if event.key not in self.pressed_keys:
                    self.pressed_keys.append(event.key)
        elif event.type == pygame.KEYUP:
            if event.key in self.pressed_keys:
                self.pressed_keys.remove(event.key)

    def update(self):
        """Met à jour l'état et l'animation du joueur."""
        if self.pressed_keys:
            key = self.pressed_keys[-1]
            if key in [pygame.K_d, pygame.K_RIGHT]:
                self.move(1)
            elif key in [pygame.K_q, pygame.K_LEFT]:
                self.move(-1)
        else:
            # Personnage à l'arrêt, on réinitialise l'animation à l'image de base
            self.animation_index = 0
            self.animation_timer = 0
            img = self.images[0]  # Image de base
            if self.last_direction == -1:
                self.current_image = pygame.transform.flip(img, True, False)
            else:
                self.current_image = img

    def move(self, direction):
        """Gère le déplacement et l'animation en marche."""
        # direction: 1 = droite, -1 = gauche
        self.rect.x += 5 * direction

        # Empêche le personnage de sortir de l'écran par la gauche
        if self.rect.left < 0:
            self.rect.left = 0

        self.last_direction = direction

        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 3
            img = self.images[self.animation_index]

            if direction == 1:
                self.current_image = img
            else:
                # Inverse l'image horizontalement pour la gauche
                self.current_image = pygame.transform.flip(img, True, False)

    def draw(self, screen, offset_x=0):
        """Dessine le joueur sur l'écran."""
        temp_rect = self.rect.move(-offset_x, 0)
        screen.blit(self.current_image, temp_rect)