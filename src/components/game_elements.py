import os
import pygame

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


class Ladder:
    """Échelle : le joueur peut monter (Z/↑) et descendre (S/↓).
    is_top=True  → génère un top_platform solide au sommet (échelle la plus haute).
    is_top=False → pas de top_platform (sections intermédiaires traversables).
    """

    def __init__(self, x, bottom_y, is_top=False):
        self.image = _load("ladder.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))
        self.is_top = is_top
        # Plateforme solide au sommet uniquement pour l'échelle la plus haute
        if is_top:
            self.top_platform = pygame.Rect(self.rect.left, self.rect.top, self.rect.width, 5)
        else:
            self.top_platform = None

    def draw(self, screen, camera_offset_x=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y))


class Obstacle:
    """Bloc indestructible : solide sur tous les côtés."""

    def __init__(self, x, bottom_y):
        self.image = _load("block_unbreakable.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y))


class Brick:
    """Brique de plateforme (version 1 ou 2)."""

    def __init__(self, x, bottom_y, version=1):
        filename = "brickV1.png" if version == 1 else "brickV2.png"
        self.image = _load(filename)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y))


class LuckyCrousty:
    """Bloc lucky Crousty : solide, peut être utilisé comme plateforme."""

    def __init__(self, x, bottom_y):
        self.image = _load("luckyCrousty.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y))


def build_solid_rects(elements):
    """
    Retourne la liste de tous les rects solides.
    Les Ladder ne sont PAS solides (traversables) sauf leur top_platform si is_top=True.
    """
    rects = []
    for el in elements:
        if isinstance(el, Ladder):
            if el.top_platform is not None:
                rects.append(el.top_platform)
        else:
            rects.append(el.rect)
    return rects


def build_top_platforms(elements):
    """Retourne la liste des top_platform des échelles (pour les exclure lors de la descente)."""
    return [el.top_platform for el in elements if isinstance(el, Ladder) and el.top_platform is not None]


def build_ladder_rects(elements):
    """Retourne la liste des rects d'échelles (pour la détection de climbing)."""
    return [el.rect for el in elements if isinstance(el, Ladder)]

class MobilePlatform:
    def __init__(self, all_solids, x, bottom_y, type_mouvement, cible):
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")
        self.images = [
            pygame.image.load(os.path.join(base_path, "MobilePlatform_V1.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "MobilePlatform_V2.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "MobilePlatform_V3.png")).convert_alpha()
        ]

        self.rect = self.images[0].get_rect(bottomleft=(x, bottom_y))

        # Animation
        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 9

        # Mouvement
        self.all_solids = all_solids
        self.vitesse = 2
        self.type_mouvement = type_mouvement

        # On définit des limites par rapport à la position de départ
        self.start_x = x
        self.start_y = bottom_y
        self.cible = cible

    def animation_rotation(self):
            self.animation_timer += 1
            if self.animation_timer >= self.animation_delay:
                self.animation_timer = 0
                self.animation_index = (self.animation_index + 1) % 3
                self.current_image = self.images[self.animation_index]

    def mouvement_vertical(self):
        collision_mur = False
        self.rect.y += self.vitesse
        borne_haute = min(self.start_y, self.cible)
        borne_basse = max(self.start_y, self.cible)
        for solid in self.all_solids:
            if self.rect.colliderect(solid):
                collision_mur = True
                break
        if self.rect.top <= borne_haute or self.rect.bottom >= borne_basse or collision_mur == True:
            self.vitesse *= -1

    def mouvement_horizontal(self):
        collision_mur = False
        self.rect.x += self.vitesse
        borne_gauche = min(self.start_x, self.cible)
        borne_droite = max(self.start_x, self.cible)

        for solid in self.all_solids:
            if self.rect.colliderect(solid):
                collision_mur = True
                break
        if self.rect.left <= borne_gauche or self.rect.right >= borne_droite or collision_mur == True:
            self.vitesse *= -1

    def draw(self, screen, offset_x=0):
        self.animation_rotation()
        if self.type_mouvement == "horizontal":
            self.mouvement_horizontal()
        elif self.type_mouvement == "vertical":
            self.mouvement_vertical()
        temp_rect = self.rect.move(-offset_x, 0)
        screen.blit(self.current_image, temp_rect)

