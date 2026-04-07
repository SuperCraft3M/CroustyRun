import math
import os
import pygame
from src.config import *
from src.utils.functions import resource_path

# Chemin de base vers les assets
_ASSETS = resource_path("assets/elements")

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

    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_bin = False
    has_projectiles = False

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
            self.animation_index = (self.animation_index + 1) % 4
            img = self.images[self.animation_index]
            self.current_image = img if self.direction == -1 else self.images_flipped[self.animation_index]

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.current_image, temp_rect)


class Bin_Move:
    """Enemy Poubelle qui bouge - se déplace automatiquement et fait demi-tour sur les obstacles."""

    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_bin = False
    has_projectiles = False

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


class Bin:
    """Enemy Poubelle qui lance des objets sur le joueur - statique, ne bouge pas."""

    # OPTIM: Attribut booléen pour éviter isinstance
    is_bin = True
    has_projectiles = True

    def __init__(self, start_x, ground_y, shoot_interval_seconds=1.5):
        self.images = [
            _load("bin_1.png"),
            _load("bin_2.png")
        ]
        # Pré-calculer les images flippées
        self.images_flipped = [pygame.transform.flip(img, True, False) for img in self.images]
        self.rect = self.images[0].get_rect(bottomleft=(start_x, ground_y))

        self.projectiles = []

        # Animation
        self.animation_index = 0
        self.current_image = self.images[0]
        self.shoot_timer = 0
        # Frequence de tir propre a chaque Bin (en secondes -> frames).
        self.shoot_delay = max(1, round(float(shoot_interval_seconds) * FPS))
        self.mouth_open_timer = 0
        self.mouth_open_duration = max(1, round(0.4 * FPS))

        # Direction automatique : 1 = droite, -1 = gauche
        self.direction = -1

    def update(self, player, all_solids):

        if player.rect.x - self.rect.x < 0:
            self.direction = -1
        else:
            self.direction = 1


        if 750 > abs(player.rect.x - self.rect.x) > 125 and abs(player.rect.y - self.rect.y) < 500:
            # Lancer un projectile vers le joueur
            # (Logique de lancement à implémenter, par exemple en créant une instance de Projectile)

            # Shoot
            self.shoot_timer += 1
            if self.shoot_timer >= self.shoot_delay:
                self.shoot_timer = 0

                start_pos = (
                    self.rect.centerx + self.direction * 20,
                    self.rect.top + 20
                )

                target_pos = player.rect.center

                self.projectiles.append(
                    Projectile(start_pos=start_pos, target_pos=target_pos)
                )

                # Ouvre la bouche exactement au moment du tir.
                self.animation_index = 1
                self.mouth_open_timer = self.mouth_open_duration
        else:
            self.shoot_timer = 0

        if self.mouth_open_timer > 0:
            self.mouth_open_timer -= 1
            self.animation_index = 1
        else:
            self.animation_index = 0

        img = self.images[self.animation_index]
        self.current_image = img if self.direction == -1 else self.images_flipped[self.animation_index]

        alive_projectiles = []
        for projectile in self.projectiles:
            if projectile.update(all_solids):
                alive_projectiles.append(projectile)
        self.projectiles = alive_projectiles

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.current_image, temp_rect)

class Projectile:
    def __init__(self, start_pos, target_pos, image=None, gravity=GRAVITY_ACCEL, apex_offset=120):
        self.image = image if image is not None else _load("projectile.png")
        self.gravity = gravity

        self.x = float(start_pos[0])
        self.y = float(start_pos[1])

        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

        x0, y0 = start_pos
        xt, yt = target_pos

        # Sommet de la trajectoire : plus apex_offset est grand, plus la cloche est haute
        apex_y = min(y0, yt) - apex_offset

        up_height = max(1.0, y0 - apex_y)
        down_height = max(1.0, yt - apex_y)

        # Vitesse verticale initiale pour atteindre l'apex
        self.vy = -math.sqrt(2 * self.gravity * up_height)

        # Temps montée + descente
        t_up = math.sqrt(2 * up_height / self.gravity)
        t_down = math.sqrt(2 * down_height / self.gravity)
        t_total = max(1.0, t_up + t_down)

        # Vitesse horizontale pour atteindre la cible
        self.vx = (xt - x0) / t_total

    def update(self, solid_rects=None):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))

        # Détruire si collision avec le décor
        if solid_rects:
            for solid in solid_rects:
                if self.rect.colliderect(solid):
                    return False

        return True

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.image, temp_rect)
