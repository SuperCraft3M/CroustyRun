import math
import os
import time
import pygame
import random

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

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Obstacle:
    """Bloc indestructible : solide sur tous les côtés."""

    def __init__(self, x, bottom_y):
        self.image = _load("block_unbreakable.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Brick:
    """Brique de plateforme (version 1 ou 2)."""

    def __init__(self, x, bottom_y, version=1):
        filename = "brickV1.png" if version == 1 else "brickV2.png"
        self.image = _load(filename)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class PlayerProjectile:
    def __init__(self, x, y, direction):
        self.image = _load("crousty_power.png")
        self.rect = self.image.get_rect(center=(x, y))

        # Utilisation de flottants pour la précision
        self.pos_x = float(x)
        self.pos_y = float(y)

        # Physique de la cloche (comme l'ennemi Bin)
        self.vx = 10.0 * direction  # Vitesse horizontale
        self.vy = -12.0  # Impulsion vers le haut (négatif)
        self.gravity = 0.6  # Force de gravité
        self.active = True

    def update(self, solid_rects):
        # 1. Appliquer la gravité
        self.vy += self.gravity

        # 2. Déplacer
        self.pos_x += self.vx
        self.pos_y += self.vy

        # 3. Mettre à jour le rect (entier)
        self.rect.x = round(self.pos_x)
        self.rect.y = round(self.pos_y)

        # 4. Collision avec le décor
        for solid in solid_rects:
            target_rect = solid.rect if hasattr(solid, 'rect') else solid
            if self.rect.colliderect(target_rect):
                return False  # Détruire le projectile

        # 5. Sortie d'écran
        if self.rect.y > 2000 or self.rect.x < -1000 or self.rect.x > 10000:
            return False

        return True

    def draw(self, screen, camera_offset_x, camera_offset_y):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))

class CroustyItem:
    def __init__(self, x, bottom_y, type_index, all_solids, vitesse=None, jump_power=-8):
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")
        names = {1: "crousty_power.png", 2: "crousty_vitesse.png", 3: "crousty_vie.png"}

        self.image = pygame.image.load(os.path.join(base_path, names[type_index])).convert_alpha()
        self.rect = self.image.get_rect(midbottom=(x, bottom_y))

        self.type_index = type_index
        self.all_solids = all_solids
        if vitesse is not None:
            self.vitesse = vitesse
        else:
            self.vitesse = 3 * random.choice([-1, 1])
        self.gravite = 0.5
        self.vel_y = jump_power

    def update(self):
        self.vel_y += self.gravite
        self.rect.y += self.vel_y

        for solid in self.all_solids:
            target_rect = solid.rect if hasattr(solid, 'rect') else solid
            if self.rect.colliderect(target_rect):
                if self.vel_y > 0:
                    self.rect.bottom = target_rect.top
                    self.vel_y = 0

        self.rect.x += self.vitesse

        for solid in self.all_solids:
            target_rect = solid.rect if hasattr(solid, 'rect') else solid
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

    def __init__(self, x, bottom_y, forced_type=None, item_vitesse=None, item_jump=-8):
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")
        self.images = [
            pygame.image.load(os.path.join(base_path, "lucky_crousty_V1.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "lucky_crousty_V2.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "lucky_crousty_V3.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "lucky_crousty_V1.png")).convert_alpha()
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
        self.image_eteint = pygame.image.load(os.path.join(base_path, "lucky_crousty_eteint.png")).convert_alpha()
        self.image_power = pygame.image.load(os.path.join(base_path, "crousty_power.png")).convert_alpha()
        self.image_vie = pygame.image.load(os.path.join(base_path, "crousty_vie.png")).convert_alpha()
        self.image_vitesse = pygame.image.load(os.path.join(base_path, "crousty_vitesse.png")).convert_alpha()
        self.rect_power = self.image_power.get_rect(midbottom=(self.rect.centerx, self.rect.top))

    def update(self, level_scene):
        if self.activated and not self.has_spawned:
            # Choix du type
            if self.forced_type is not None:
                final_type = self.forced_type
            else:
                final_type = random.randint(1, 3)

            # On crée l'objet physique et on l'ajoute aux éléments du niveau
            # On lui passe level_scene.solid_rects pour ses collisions
            new_item = CroustyItem(self.rect.centerx,
                self.rect.top,
                final_type,
                level_scene.solid_rects,
                vitesse=self.item_vitesse,
                jump_power=self.item_jump)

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
        # Affiche l'image éteinte si activé, sinon l'animation normale
        img = self.image_eteint if self.activated else self.current_image
        screen.blit(img, temp_rect)

class Cloud:
    """Nuage décoratif ou obstacle.
    is_obstacle=True  → le nuage est solide (collision)
    is_obstacle=False → le nuage est purement décoratif (pas de collision)
    """

    def __init__(self, x, bottom_y, version=1, is_obstacle=False):
        filename = f"cloud_V{version}.png"
        self.image = _load(filename)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))
        self.is_obstacle = is_obstacle

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


def build_solid_rects(elements):
    """
    Retourne la liste de tous les rects solides.
    Les Ladder ne sont PAS solides (traversables) sauf leur top_platform si is_top=True.
    Les Cloud ne sont solides que si is_obstacle=True.
    """
    rects = []
    for el in elements:
        if isinstance(el, Ladder):
            if el.top_platform is not None:
                rects.append(el.top_platform)
        elif isinstance(el, Cloud):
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
            target_rect = solid.rect if hasattr(solid, 'rect') else solid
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
                    target_rect = solid.rect if hasattr(solid, 'rect') else solid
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
                 has_left_omen=False, has_right=True, has_right_omen=False):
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
        folder = f"ground_{v}\\{p}\\"

        # Chargement des tuiles
        self.img_left = _load_bg(folder + f"ground_left_{v}.png")
        self.img_right = _load_bg(folder + f"ground_right_{v}.png")
        self.img_mid = _load_bg(folder + f"ground_mid_{v}.png")
        self.img_left_omen = _load_bg(folder + f"ground_left_omen_{v}.png")
        self.img_right_omen = _load_bg(folder + f"ground_right_omen_{v}.png")

        self.ground_height = GROUND_HEIGHTS[variant]
        # Coordonnée Y du haut du sol (ancré en bas du niveau)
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

    for i, spec in enumerate(specs):
        start_x = spec["start_x"]
        end_x   = spec["end_x"]
        width   = end_x - start_x

        if i > 0:
            prev_section = sections[i - 1]
            if start_x <= prev_section.end_x:
                start_x = prev_section.end_x
                end_x   = start_x + width

        section = GroundSection(
            start_x        = start_x,
            end_x          = end_x,
            variant        = spec["variant"],
            level_height   = level_height,
            polluted       = spec.get("polluted",       "clean"),
            has_left       = spec.get("has_left",       True),
            has_left_omen  = spec.get("has_left_omen",  False),
            has_right      = spec.get("has_right",      True),
            has_right_omen = spec.get("has_right_omen", False),
        )
        sections.append(section)

    return sections
