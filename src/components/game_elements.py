import math
import os
import time
import pygame
import random

from src.config import *
from src.utils.functions import resource_path

_ASSETS = resource_path("assets/elements")
_BG_ASSETS = resource_path("assets/backgrounds")

_image_cache = {}


def _load(filename):
    if filename not in _image_cache:
        _image_cache[filename] = pygame.image.load(
            os.path.join(_ASSETS, filename)
        ).convert_alpha()
    return _image_cache[filename]


class GameElement:
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_mobile_platform = False
    is_obstacle = False
    is_cloud = False
    has_update = False

    def update(self):
        pass


class Ladder(GameElement):
    def __init__(self, x, bottom_y, is_top=False):
        self.image = _load("ladder.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))
        self.is_top = is_top
        if is_top:
            self.top_platform = pygame.Rect(self.rect.left, self.rect.top, self.rect.width, 5)
        else:
            self.top_platform = None

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Obstacle(GameElement):
    is_obstacle = True

    def __init__(self, x, bottom_y):
        self.image = _load("block_unbreakable.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Brick(GameElement):
    is_brick = True

    def __init__(self, x, bottom_y, version=1):
        filename = "brickV1.png" if version == 1 else "brickV2.png"
        self.image = _load(filename)
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Spike(GameElement):
    is_spike = True

    def __init__(self, x, bottom_y):
        self.image = _load("spike.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class Camion(GameElement):
    TARGET_HEIGHT = 131

    def __init__(self, x, bottom_y):
        original_image = _load("camion.png")
        original_width, original_height = original_image.get_size()
        scale_ratio = self.TARGET_HEIGHT / original_height
        new_width = int(original_width * scale_ratio)
        self.image = pygame.transform.scale(original_image, (new_width, self.TARGET_HEIGHT))
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class BinTruck(GameElement):
    def __init__(self, x, bottom_y):
        self.image = _load("bin_truck.png")
        self.rect = self.image.get_rect(bottomleft=(x, bottom_y))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class PlayerProjectile(GameElement):
    has_update = True

    def __init__(self, x, y, direction, gravity=GRAVITY_ACCEL, apex_height=120, speed=12):
        self.image = _load("crousty_power.png")

        self.x = float(x)
        self.y = float(y)
        self.gravity = gravity

        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

        self.vy = -math.sqrt(2 * self.gravity * apex_height)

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
    is_crousty_item = True
    is_lucky_crousty = False
    is_spike = False
    is_mobile_platform = False
    is_brick = False
    is_obstacle = False
    is_cloud = False
    has_update = True

    def __init__(self, x, bottom_y, type_index, all_solids, vitesse=None, jump_power=-8):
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
            target_rect = getattr(solid, 'rect', solid)
            if self.rect.colliderect(target_rect):
                if self.vel_y > 0:
                    self.rect.bottom = target_rect.top
                    self.vel_y = 0

        self.rect.x += self.vitesse

        for solid in self.all_solids:
            target_rect = getattr(solid, 'rect', solid)
            if self.rect.colliderect(target_rect):
                if self.vitesse > 0:
                    self.rect.right = target_rect.left
                else:
                    self.rect.left = target_rect.right
                self.vitesse *= -1

    def check_player_collision(self, player, level):
        if self.rect.colliderect(player.rect):
            if self.type_index == 1:
                player.activate_power(15)

            elif self.type_index == 2:
                player.activate_speed(15)

            elif self.type_index == 3:
                current_hearts = player.get_hearts()
                if 0 < current_hearts < 3:
                    player.add_hearts(1)

            if self in level.elements:
                level.elements.remove(self)

    def draw(self, screen, offset_x, offset_y):
        screen.blit(self.image, (self.rect.x - offset_x, self.rect.y - offset_y))

class LuckyCrousty:

    is_lucky_crousty = True
    is_crousty_item = False
    is_spike = False
    is_mobile_platform = False
    is_brick = False
    is_obstacle = False
    is_cloud = False
    has_update = False

    def __init__(self, x, bottom_y, forced_type=None, item_vitesse=None, item_jump=-8):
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

        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 10
        self.activated = False
        self.image_eteint = _load("lucky_crousty_eteint.png")
        self.image_power = _load("crousty_power.png")
        self.image_vie = _load("crousty_vie.png")
        self.image_vitesse = _load("crousty_vitesse.png")
        self.rect_power = self.image_power.get_rect(midbottom=(self.rect.centerx, self.rect.top))

    def update(self, level_scene):
        if self.activated and not self.has_spawned:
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
    is_cloud = True
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_mobile_platform = False
    has_update = False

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
        pass

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


class RandomCloud:
    is_cloud = True
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_mobile_platform = False
    has_update = True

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
        variation = random.uniform(-0.05, 0.05)
        self.speed += variation

        if self.speed < self.min_speed:
            self.speed = self.min_speed
        elif self.speed > self.max_speed:
            self.speed = self.max_speed

        self.exact_x += self.speed
        self.rect.x = int(self.exact_x)

        if self.speed > 0 and self.rect.left > self.level_width:
            self.rect.right = 0
            self.exact_x = float(self.rect.x)
        elif self.speed < 0 and self.rect.right < 0:
            self.rect.left = self.level_width
            self.exact_x = float(self.rect.x)

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0):
        screen.blit(self.image, (self.rect.x - camera_offset_x, self.rect.y - camera_offset_y))


def generate_random_clouds(nb_clouds, min_x, max_x, min_alt, max_alt, level_height, state="clean", speed_range=(1, 2), level_width=6000, is_obstacle=False):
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
    return [el.top_platform for el in elements if isinstance(el, Ladder) and el.top_platform is not None]


def build_ladder_rects(elements):
    return [el.rect for el in elements if isinstance(el, Ladder)]

class MobilePlatform:
    is_mobile_platform = True
    is_obstacle = False
    is_brick = False
    is_spike = False
    is_lucky_crousty = False
    is_crousty_item = False
    is_cloud = False
    has_update = False

    def __init__(self, all_solids, x, bottom_y, type_mouvement, cible):
        self.images = [
            _load("MobilePlatform_V1.png"),
            _load("MobilePlatform_V2.png"),
            _load("MobilePlatform_V3.png")
        ]

        self.rect = self.images[0].get_rect(bottomleft=(x, bottom_y))

        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 9

        self.all_solids = all_solids
        self.vitesse = 2
        self.type_mouvement = type_mouvement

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
                for solid in self.all_solids:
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


GROUND_HEIGHTS = {1: 165, 2: 303, 3: 441}

def _load_bg(path):
    key = ("bg", path)
    if key not in _image_cache:
        _image_cache[key] = pygame.image.load(
            os.path.join(_BG_ASSETS, path)
        ).convert_alpha()
    return _image_cache[key]


class GroundSection:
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

        self.img_left = _load_bg(folder + f"ground_left_{v}.png")
        self.img_right = _load_bg(folder + f"ground_right_{v}.png")
        self.img_mid = _load_bg(folder + f"ground_mid_{v}.png")
        self.img_left_omen = _load_bg(folder + f"ground_left_omen_{v}.png")
        self.img_right_omen = _load_bg(folder + f"ground_right_omen_{v}.png")

        self.ground_height = GROUND_HEIGHTS[variant]
        if bottom_y is not None:
            self.top_y = bottom_y - self.ground_height
        else:
            self.top_y = level_height - self.ground_height

        self.end_x = self._compute_real_end_x()

        self.rect = pygame.Rect(start_x, self.top_y, self.end_x - start_x, self.ground_height)

        self._build_tiles()

    @property
    def ground_y(self):
        return self.top_y

    def _compute_real_end_x(self):
        mid_w = self.img_mid.get_width()
        requested = self.end_x - self.start_x
        n = max(1, math.ceil(requested / mid_w))
        return self.start_x + n * mid_w

    def _build_tiles(self):
        self._mid_tiles     = []
        self._overlay_tiles = []

        mid_w       = self.img_mid.get_width()
        left_omen_w = self.img_left_omen.get_width()

        x = self.start_x
        while x < self.end_x:
            self._mid_tiles.append((self.img_mid, x))
            x += mid_w

        if self.has_left:
            self._overlay_tiles.append((self.img_left, self.start_x - 11))
        if self.has_right:
            self._overlay_tiles.append((self.img_right, self.end_x))

        if self.has_left_omen:
            self._overlay_tiles.append((self.img_left_omen, self.start_x - left_omen_w))
        if self.has_right_omen:
            self._overlay_tiles.append((self.img_right_omen, self.end_x))

    def draw(self, screen, camera_offset_x=0, camera_offset_y=0, layer="all"):
        screen_w = screen.get_width()
        screen_h = screen.get_height()
        draw_y = self.top_y - camera_offset_y

        if draw_y > screen_h or draw_y + self.ground_height < 0:
            return

        if layer in ("mid", "all"):
            for img, lx in self._mid_tiles:
                draw_x = lx - camera_offset_x
                if draw_x + img.get_width() > 0 and draw_x < screen_w:
                    screen.blit(img, (draw_x, draw_y))
        if layer in ("overlay", "all"):
            for img, lx in self._overlay_tiles:
                draw_x = lx - camera_offset_x
                if draw_x + img.get_width() > 0 and draw_x < screen_w:
                    screen.blit(img, (draw_x, draw_y))

    def get_collision_rect(self):
        return self.rect


def build_ground_collision_rects(ground_sections):
    return [s.get_collision_rect() for s in ground_sections]


def build_ground_sections(level_height, specs):
    sections = []

    Y_THRESHOLD = 50

    for i, spec in enumerate(specs):
        start_x = spec["start_x"]
        end_x   = spec["end_x"]
        width   = end_x - start_x
        current_bottom_y = spec.get("bottom_y", level_height)

        for prev_section in reversed(sections):
            prev_bottom_y = prev_section.top_y + prev_section.ground_height

            if abs(current_bottom_y - prev_bottom_y) <= Y_THRESHOLD:
                if start_x < prev_section.end_x and end_x > prev_section.start_x:
                    if start_x <= prev_section.end_x:
                        start_x = prev_section.end_x
                        end_x = start_x + width
                    break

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
