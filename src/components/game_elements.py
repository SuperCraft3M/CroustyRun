import math
import os
import time
import pygame
import random

from src.config import *

# Chemin de base vers les assets
_ASSETS = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")
_BG_ASSETS = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "backgrounds")

# Cache d'images pour ne charger chaque image qu'une seule fois
_image_cache = {}


def _load(filename):
    if filename not in _image_cache:
        _image_cache[filename] = pygame.image.load(
            os.path.join(_ASSETS, filename)
        ).convert_alpha()
    return _image_cache[filename]


# OPTIM: Classe de base avec tous les attributs booléens pour éviter getattr/hasattr
class GameElement:
    """Classe de base pour tous les éléments de jeu avec attributs booléens par défaut."""
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_mobile_platform = False
    is_obstacle = False
    is_cloud = False
    has_update = False  # True si la classe a une méthode update() utile

    def update(self):
        """Méthode update par défaut (no-op)."""
        pass


class Ladder(GameElement):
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

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Obstacle(GameElement):
    """Bloc indestructible : solide sur tous les côtés."""

    # OPTIM: Attribut booléen pour éviter isinstance
    is_obstacle = True

    def __init__(self, x, bottom_y):
        self.image = _load("block_unbreakable.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Brick(GameElement):
    """Brique de plateforme (version 1 ou 2)."""

    # OPTIM: Attribut booléen pour éviter isinstance
    is_brick = True

    def __init__(self, x, bottom_y, version=1):
        filename = "brickV1.png" if version == 1 else "brickV2.png"
        self.image = _load(filename)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Spike(GameElement):
    # OPTIM: Attribut booléen pour éviter isinstance
    is_spike = True

    def __init__(self, x, bottom_y):
        self.image = _load("spike.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Camion(GameElement):
    """Camion de poubelle à la fin du niveau - le joueur doit le toucher pour terminer."""

    # Hauteur cible (même que le joueur)
    TARGET_HEIGHT = 131

    def __init__(self, x, bottom_y):
        original_image = _load("camion.png")
        # Redimensionner pour que la hauteur soit égale à celle du joueur
        original_width, original_height = original_image.get_size()
        scale_ratio = self.TARGET_HEIGHT / original_height
        new_width = int(original_width * scale_ratio)
        self.image = pygame.transform.scale(original_image, (new_width, self.TARGET_HEIGHT))
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class BinTruck(GameElement):
    """Camion poubelle à la fin du niveau - le joueur doit le toucher pour passer à la scène suivante."""

    def __init__(self, x, bottom_y):
        self.image = _load("bin_truck.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class PlayerProjectile(GameElement):
    """Projectile du joueur - trajectoire parabolique en cloche (comme la Bin mais sans cible)."""
    has_update = True

    def __init__(self, x, y, direction, gravity=GRAVITY_ACCEL, apex_height=120, speed=12):
        self.image = _load("crousty_power.png")

        self.x = float(x)
        self.y = float(y)
        self.gravity = gravity

        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

        # Vitesse verticale initiale pour atteindre l'apex (comme la Bin)
        self.vy = -math.sqrt(2 * self.gravity * apex_height)

        # Vitesse horizontale constante (plus rapide)
        self.vx = speed * direction

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))

        return True

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.image, temp_rect)

class CroustyItem:
    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_crousty_item = True
    is_lucky_crousty = False
    is_spike = False
    is_mobile_platform = False
    is_brick = False
    is_obstacle = False
    is_cloud = False
    has_update = True  # CroustyItem a une méthode update utile

    def __init__(self, x, bottom_y, type_index, all_solids, vitesse=None, jump_power=-8):
        # OPTIM: Utilise le cache _load au lieu de pygame.image.load direct
        names = {1: "crousty_power.png", 2: "crousty_vitesse.png", 3: "crousty_vie.png"}
        self.image = _load(names[type_index])
        self.rect = self.image.get_rect(midbottom=(x, bottom_y))

        self.type_index = type_index
        self.all_solids = all_solids
        if vitesse is not None:
            self.vitesse = vitesse
        else:
            self.vitesse = 1.5 * random.choice([-1, 1])
        self.gravite = 0.5
        self.vel_y = jump_power

    def update(self):
        self.vel_y += self.gravite
        self.rect.y += self.vel_y

        for solid in self.all_solids:
            # OPTIM: getattr avec fallback (1 appel) au lieu de hasattr + accès (2 appels)
            target_rect = getattr(solid, 'rect', solid)
            if self.rect.colliderect(target_rect):
                if self.vel_y > 0:
                    self.rect.bottom = target_rect.top
                    self.vel_y = 0

        self.rect.x += self.vitesse

        for solid in self.all_solids:
            # OPTIM: getattr avec fallback (1 appel) au lieu de hasattr + accès (2 appels)
            target_rect = getattr(solid, 'rect', solid)
            if self.rect.colliderect(target_rect):
                if self.vitesse > 0:
                    self.rect.right = target_rect.left
                else:
                    self.rect.left = target_rect.right
                self.vitesse *= -1

    def check_player_collision(self, player, level):
        if self.rect.colliderect(player.rect):
            # 1. POWER (type_index 1)
            if self.type_index == 1:
                player.activate_power(15)

            # 2. VITESSE (type_index 2)
            elif self.type_index == 2:
                player.activate_speed(15)

            # 3. VIE (type_index 3)
            elif self.type_index == 3:
                # On ajoute une vie seulement si le joueur en a 1 ou 2
                current_hearts = player.get_hearts()
                if 0 < current_hearts < 3:
                    player.add_hearts(1)

            # Disparition de l'item
            if self in level.elements:
                level.elements.remove(self)

    def draw(self, screen, offset_x, offset_y):
        screen.blit(self.image, (self.rect.x - offset_x, self.rect.y - offset_y))

class LuckyCrousty:
    """Bloc lucky Crousty : solide, peut être utilisé comme plateforme."""

    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_lucky_crousty = True
    is_crousty_item = False
    is_spike = False
    is_mobile_platform = False
    is_brick = False
    is_obstacle = False
    is_cloud = False
    has_update = False  # update() nécessite level_scene, géré séparément

    def __init__(self, x, bottom_y, forced_type=None, item_vitesse=None, item_jump=-8):
        # OPTIM: Utilise le cache _load au lieu de pygame.image.load direct
        self.images = [
            _load("lucky_crousty_V1.png"),
            _load("lucky_crousty_V2.png"),
            _load("lucky_crousty_V3.png"),
            _load("lucky_crousty_V1.png")
        ]
        self.rect = self.images[0].get_rect(bottomleft=(x, bottom_y))
        self.has_spawned = False
        self.forced_type = forced_type
        self.item_vitesse = item_vitesse
        self.item_jump = item_jump

        # Animation
        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 10
        self.activated = False
        # OPTIM: Utilise le cache _load au lieu de pygame.image.load direct
        self.image_eteint = _load("lucky_crousty_eteint.png")
        self.image_power = _load("crousty_power.png")
        self.image_vie = _load("crousty_vie.png")
        self.image_vitesse = _load("crousty_vitesse.png")
        self.rect_power = self.image_power.get_rect(midbottom=(self.rect.centerx, self.rect.top))

    def update(self, level_scene):
        if self.activated and not self.has_spawned:
            # Choix du type
            if self.forced_type is not None:
                final_type = self.forced_type
            else:
                final_type = random.randint(1, 3)

            new_item = CroustyItem(self.rect.centerx,
                self.rect.top,
                final_type,
                level_scene.solid_rects,
                vitesse=self.item_vitesse,
                jump_power=self.item_jump)
            if hasattr(level_scene, 'elements'):
                level_scene.elements.append(new_item)
            self.has_spawned = True

    def animation_rotation(self):
        if self.activated:
            return
        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 4
            self.current_image = self.images[self.animation_index]

    def draw(self, screen, offset_x=0, offset_y=0):
        self.animation_rotation()
        temp_rect = self.rect.move(-offset_x, -offset_y)
        img = self.image_eteint if self.activated else self.current_image
        screen.blit(img, temp_rect)

class Cloud:
    """Nuage placé à des coordonnées précises.

    Paramètres:
        x: position X (gauche du nuage)
        bottom_y: position Y du bas du nuage
        version: variante du nuage (1, 2 ou 3)
        state: "clean", "midPolluted" ou "polluted"
        is_obstacle: True → le nuage est solide (collision), False → purement décoratif
    """
    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_cloud = True
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_mobile_platform = False
    has_update = False  # Cloud statique, pas de mouvement

    def __init__(self, x, bottom_y, version=1, state="clean", is_obstacle=False):
        if state == "clean":
            path = f"clouds/clean/cloud_V{version}.png"
        elif state == "midPolluted":
            path = f"clouds/midPolluted/cloud_midPolluted_v{version}.png"
        elif state == "polluted":
            path = f"clouds/polluted/cloud_polluted_v{version}.png"
        else:
            path = f"clouds/clean/cloud_V{version}.png"

        self.image = _load(path)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))
        self.is_obstacle = is_obstacle

    def update(self):
        # Nuage statique, pas de mouvement
        pass

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class RandomCloud:
    """Nuage généré aléatoirement qui se déplace horizontalement.

    Paramètres:
        x: position X initiale
        altitude: hauteur par rapport au bas du niveau
        state: "clean", "midPolluted" ou "polluted"
        speed: vitesse de déplacement horizontal
        level_height: hauteur totale du niveau
        level_width: largeur totale du niveau
        is_obstacle: True → le nuage est solide (collision), False → purement décoratif
    """
    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_cloud = True
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_mobile_platform = False
    has_update = True  # RandomCloud a une méthode update utile

    def __init__(self, x, bottom_y=None, altitude=None, state="clean", speed=1.0, level_height=3000, level_width=6000, is_obstacle=False, version=None):
        if version is None:
            version = random.randint(1, 3)
        if state == "clean":
            path = f"clouds/clean/cloud_V{version}.png"
        elif state == "midPolluted":
            path = f"clouds/midPolluted/cloud_midPolluted_v{version}.png"
        elif state == "polluted":
            path = f"clouds/polluted/cloud_polluted_v{version}.png"
        else:
            path = f"clouds/clean/cloud_V{version}.png"

        self.image = _load(path)

        # Support both bottom_y (direct position) and altitude (from bottom of level)
        if bottom_y is not None:
            self.rect = self.image.get_rect(bottomleft=(x, bottom_y))
        elif altitude is not None:
            self.rect = self.image.get_rect(bottomleft=(x, level_height - altitude))
        else:
            self.rect = self.image.get_rect(bottomleft=(x, level_height))

        self.exact_x = float(self.rect.x)
        self.speed = speed
        self.original_speed = speed
        self.min_speed = self.original_speed * 0.5
        self.max_speed = self.original_speed * 1.5

        self.level_width = level_width
        self.is_obstacle = is_obstacle

    def update(self):
        # Variation aléatoire de la vitesse pour que les nuages paraissent plus réalistes et plus smooth
        variation = random.uniform(-0.05, 0.05)
        self.speed += variation

        if self.speed < self.min_speed:
            self.speed = self.min_speed
        elif self.speed > self.max_speed:
            self.speed = self.max_speed

        self.exact_x += self.speed
        self.rect.x = int(self.exact_x)

        # Réapparition du nuage de l'autre coté lorsqu'il sort
        if self.speed > 0 and self.rect.left > self.level_width:
            self.rect.right = 0
            self.exact_x = float(self.rect.x)
        elif self.speed < 0 and self.rect.right < 0:
            self.rect.left = self.level_width
            self.exact_x = float(self.rect.x)

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


def generate_random_clouds(nb_clouds, min_x, max_x, min_alt, max_alt, level_height, state="clean", speed_range=(1, 2), level_width=6000, is_obstacle=False):
    """
    Génère une liste de nuages placés aléatoirement dans les limites données.
    Utilise RandomCloud pour des nuages qui bougent.
    """
    clouds = []
    for i in range(nb_clouds):
        random_x = random.randint(min_x, max_x)
        random_alt = random.randint(min_alt, max_alt)
        random_speed = random.uniform(speed_range[0], speed_range[1])

        cloud = RandomCloud(
            x=random_x,
            altitude=random_alt,
            level_height=level_height,
            state=state,
            speed=random_speed,
            level_width=level_width,
            is_obstacle=is_obstacle
        )

        clouds.append(cloud)

    return clouds



def build_solid_rects(elements):
    """
    Retourne la liste de tous les rects solides.
    Les Ladder ne sont PAS solides (traversables) sauf leur top_platform si is_top=True.
    Les Cloud et RandomCloud ne sont solides que si is_obstacle=True.
    """
    rects = []
    for el in elements:
        if isinstance(el, Ladder):
            if el.top_platform is not None:
                rects.append(el.top_platform)
        elif isinstance(el, (Cloud, RandomCloud)):
            if el.is_obstacle:
                rects.append(el.rect)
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
    # OPTIM: Attributs booléens pour éviter isinstance/hasattr
    is_mobile_platform = True
    is_obstacle = False
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_cloud = False
    has_update = False  # MobilePlatform n'a pas de méthode update standard

    def __init__(self, all_solids, x, bottom_y, type_mouvement, cible):
        self.images = [
            _load("MobilePlatform_V1.png"),
            _load("MobilePlatform_V2.png"),
            _load("MobilePlatform_V3.png")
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
            if solid is not self.rect and self.rect.colliderect(solid):
                collision_mur = True
                break
        if self.rect.bottom <= borne_haute or self.rect.bottom >= borne_basse or collision_mur:
            self.rect.y -= self.vitesse
            self.vitesse *= -1

    def mouvement_horizontal(self, player_rect=None, level=None):
        collision_mur = False
        self.rect.x += self.vitesse
        borne_gauche = min(self.start_x, self.cible)
        borne_droite = max(self.start_x, self.cible)

        for solid in self.all_solids:
            # OPTIM: getattr avec fallback (1 appel) au lieu de hasattr + accès (2 appels)
            target_rect = getattr(solid, 'rect', solid)
            if target_rect is not self.rect and self.rect.colliderect(target_rect):
                collision_mur = True
                break
        if self.rect.left <= borne_gauche or self.rect.right >= borne_droite or collision_mur:
            self.rect.x -= self.vitesse
            self.vitesse *= -1

        if player_rect is not None and self.rect.colliderect(player_rect):
            overlap_x = min(self.rect.right, player_rect.right) - max(self.rect.left, player_rect.left)
            overlap_y = min(self.rect.bottom, player_rect.bottom) - max(self.rect.top, player_rect.top)
            if overlap_x < overlap_y:
                if player_rect.centerx > self.rect.centerx:
                    player_rect.left = self.rect.right
                else:
                    player_rect.right = self.rect.left
                # Une fois poussé par la plateforme, on vérifie si le perso touche un mur
                for solid in self.all_solids:
                    # OPTIM: getattr avec fallback (1 appel) au lieu de hasattr + accès (2 appels)
                    target_rect = getattr(solid, 'rect', solid)
                    if target_rect is not self.rect and player_rect.colliderect(target_rect):
                        player_rect.bottom = self.rect.top - 15
                        if level is not None and not level.isEnemyCollision:
                            level.isEnemyCollision = True
                            level.player.add_hearts(-1)
                            level.time_collide_enemies = time.time()
                        break

    def draw(self, screen, offset_x=0, offset_y=0, player_rect=None, level=None):
        self.animation_rotation()
        if self.type_mouvement == "horizontal":
            self.mouvement_horizontal(player_rect, level)
        elif self.type_mouvement == "vertical":
            self.mouvement_vertical()
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.current_image, temp_rect)


#  SOL DYNAMIQUE

# Hauteur visible (collision) de chaque variante de sol
GROUND_HEIGHTS = {1: 165, 2: 303, 3: 441}

def _load_bg(path):
    """Charge depuis le dossier backgrounds (avec cache)."""
    key = ("bg", path)
    if key not in _image_cache:
        _image_cache[key] = pygame.image.load(
            os.path.join(_BG_ASSETS, path)
        ).convert_alpha()
    return _image_cache[key]


class GroundSection:
    """
    Représente une tranche de sol d'une variante donnée
    """

    def __init__(self, start_x, end_x, variant, level_height, polluted="clean", has_left=True,
                 has_left_omen=False, has_right=True, has_right_omen=False, bottom_y=None):
        self.start_x = start_x
        self.end_x = end_x
        self.variant = variant
        self.level_height = level_height
        self.polluted = polluted
        self.has_left = has_left
        self.has_left_omen = has_left_omen
        self.has_right = has_right
        self.has_right_omen = has_right_omen

        v = str(variant)
        p = str(self.polluted)
        folder = f"ground_{v}"+os.sep+p+os.sep

        # Chargement des tuiles
        self.img_left = _load_bg(folder + f"ground_left_{v}.png")
        self.img_right = _load_bg(folder + f"ground_right_{v}.png")
        self.img_mid = _load_bg(folder + f"ground_mid_{v}.png")
        self.img_left_omen = _load_bg(folder + f"ground_left_omen_{v}.png")
        self.img_right_omen = _load_bg(folder + f"ground_right_omen_{v}.png")

        self.ground_height = GROUND_HEIGHTS[variant]
        # Coordonnée Y du haut du sol
        # Si bottom_y est spécifié, on l'utilise pour calculer top_y
        # Sinon, on ancre le sol en bas du niveau (comportement par défaut)
        if bottom_y is not None:
            self.top_y = bottom_y - self.ground_height
        else:
            self.top_y = level_height - self.ground_height

        # Recalibre end_x sur la largeur réelle (N tuiles mid entières)
        self.end_x = self._compute_real_end_x()

        # Rect de collision sur la largeur réelle
        self.rect = pygame.Rect(start_x, self.top_y, self.end_x - start_x, self.ground_height)

        # Pré-calcul des tuiles à dessiner
        self._build_tiles()

    @property
    def ground_y(self):
        """Retourne le Y du dessus du sol (équivalent de ground_rect.top)."""
        return self.top_y

    def _compute_real_end_x(self):
        """Calcule le end_x réel : assez de tuiles mid pour couvrir toute la zone demandée, sans dépasser."""
        mid_w = self.img_mid.get_width()
        requested = self.end_x - self.start_x
        n = max(1, math.ceil(requested / mid_w))
        return self.start_x + n * mid_w

    def _build_tiles(self):
        self._mid_tiles     = []
        self._overlay_tiles = []

        mid_w       = self.img_mid.get_width()
        right_w     = self.img_right.get_width()
        left_omen_w = self.img_left_omen.get_width()

        # Mid : remplit [start_x, end_x] (recalibré, donc pile exact)
        x = self.start_x
        while x < self.end_x:
            self._mid_tiles.append((self.img_mid, x))
            x += mid_w

        # Bordures (overlay par-dessus les mid)
        if self.has_left:
            self._overlay_tiles.append((self.img_left, self.start_x - 11))
        if self.has_right:
            # Aligne le bord droit sur la même jonction X que right_omen
            self._overlay_tiles.append((self.img_right, self.end_x))

        # Omens (overlay aux jonctions)
        if self.has_left_omen:
            self._overlay_tiles.append((self.img_left_omen, self.start_x - left_omen_w))
        if self.has_right_omen:
            self._overlay_tiles.append((self.img_right_omen, self.end_x))

    # rendu
    def draw(self, screen, camera_offset_x=0, camera_offset_y=0, layer="all"):
        """Dessine les tuiles du sol
        mid = uniquement les tuiles mid (arrière-plan)
        overlay = uniquement les bordures et omens (premier plan)
        all = tout (ancien comportement)
        """
        screen_w = screen.get_width()
        screen_h = screen.get_height()
        draw_y = self.top_y - camera_offset_y

        # Culling vertical : ne pas dessiner si le sol est entièrement hors écran
        if draw_y > screen_h or draw_y + self.ground_height < 0:
            return

        if layer in ("mid", "all"):
            for img, lx in self._mid_tiles:
                draw_x = lx - camera_offset_x
                # Culling horizontal
                if draw_x + img.get_width() > 0 and draw_x < screen_w:
                    screen.blit(img, (draw_x, draw_y))
        if layer in ("overlay", "all"):
            for img, lx in self._overlay_tiles:
                draw_x = lx - camera_offset_x
                if draw_x + img.get_width() > 0 and draw_x < screen_w:
                    screen.blit(img, (draw_x, draw_y))

    # collision
    def get_collision_rect(self):
        return self.rect


def build_ground_collision_rects(ground_sections):
    """Retourne la liste des rects de collision de toutes les sections de sol"""
    return [s.get_collision_rect() for s in ground_sections]


def build_ground_sections(level_height, specs):
    sections = []

    # Seuil de différence de Y pour considérer deux sols comme indépendants
    Y_THRESHOLD = 50  # pixels

    for i, spec in enumerate(specs):
        start_x = spec["start_x"]
        end_x   = spec["end_x"]
        width   = end_x - start_x
        current_bottom_y = spec.get("bottom_y", level_height)

        # Chercher si une section précédente au même niveau Y chevauche horizontalement
        # On ne modifie start_x que si les sols sont au même niveau (ou proche)
        for prev_section in reversed(sections):
            prev_bottom_y = prev_section.top_y + prev_section.ground_height

            # Vérifier si les sols sont au même niveau Y (à Y_THRESHOLD près)
            if abs(current_bottom_y - prev_bottom_y) <= Y_THRESHOLD:
                # Même niveau, vérifier le chevauchement horizontal
                if start_x < prev_section.end_x and end_x > prev_section.start_x:
                    # Il y a chevauchement, ajuster start_x
                    if start_x <= prev_section.end_x:
                        start_x = prev_section.end_x
                        end_x = start_x + width
                    break  # On a trouvé une section au même niveau, pas besoin de chercher plus

        section = GroundSection(
            start_x        = start_x,
            end_x          = end_x,
            variant        = spec["variant"],
            level_height=level_height,
            polluted=spec.get("polluted",       "clean"),
            has_left       = spec.get("has_left",       True),
            has_left_omen  = spec.get("has_left_omen",  False),
            has_right      = spec.get("has_right",      True),
            has_right_omen = spec.get("has_right_omen", False),
            bottom_y       = spec.get("bottom_y",       None),
        )
        sections.append(section)

    return sections
