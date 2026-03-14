import os
import pygame
from src.config import *

# Chemin de base vers les assets
_ASSETS = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")

# Cache d'images pour ne charger chaque image qu'une seule fois
_image_cache = {}


def _load(filename):
    if filename not in _image_cache:
        _image_cache[filename] = pygame.image.load(
            os.path.join(_ASSETS, filename)
        ).convert_alpha()
    return _image_cache[filename]


class Fish:
    """Enemy Poisson - se déplace automatiquement et fait demi-tour sur les obstacles."""

    def __init__(self, start_x, ground_y):
        self.images = [
            _load("fish_1.png"),
            _load("fish_2.png"),
            _load("fish_3.png"),
            _load("fish_1.png")
        ]
        # Pré-calculer les images flippées
        self.images_flipped = [pygame.transform.flip(img, True, False) for img in self.images]
        self.rect = self.images[0].get_rect(bottomleft=(start_x, ground_y))

        # Animation
        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 10

        # Direction automatique : 1 = droite, -1 = gauche
        self.direction = 1

    def update(self, all_solids):
        """Déplace l'ennemi automatiquement et fait demi-tour sur collision latérale."""
        self.rect.x += FISH_SPEED * self.direction

        # Collision latérale : demi-tour
        for solid in all_solids:
            if self.rect.colliderect(solid):
                if self.direction == 1:
                    self.rect.right = solid.left
                    self.direction = -1
                else:
                    self.rect.left = solid.right
                    self.direction = 1

        # Bord gauche du niveau
        if self.rect.left <= 0:
            self.rect.left = 0
            self.direction = 1

        # Animation
        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 3
            img = self.images[self.animation_index]
            self.current_image = img if self.direction == -1 else self.images_flipped[self.animation_index]

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.current_image, temp_rect)


class Bin_Move:
    """Enemy Poubelle qui bouge - se déplace automatiquement et fait demi-tour sur les obstacles."""

    def __init__(self, start_x, ground_y):
        self.images = [
            _load("bin_move_1.png"),
            _load("bin_move_2.png"),
            _load("bin_move_3.png")
        ]
        # Pré-calculer les images flippées
        self.images_flipped = [pygame.transform.flip(img, True, False) for img in self.images]
        self.rect = self.images[0].get_rect(bottomleft=(start_x, ground_y))

        # Animation
        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 10

        # Direction automatique : 1 = droite, -1 = gauche
        self.direction = -1

    def update(self, all_solids):
        """Déplace l'ennemi automatiquement et fait demi-tour sur collision latérale."""
        self.rect.x += BIN_MOVE_SPEED * self.direction

        # Collision latérale : demi-tour
        for solid in all_solids:
            if self.rect.colliderect(solid):
                if self.direction == 1:
                    self.rect.right = solid.left
                    self.direction = -1
                else:
                    self.rect.left = solid.right
                    self.direction = 1

        # Bord gauche du niveau
        if self.rect.left <= 0:
            self.rect.left = 0
            self.direction = 1

        # Animation
        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 3
            img = self.images[self.animation_index]
            self.current_image = img if self.direction == -1 else self.images_flipped[self.animation_index]

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.current_image, temp_rect)
