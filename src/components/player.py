import os
import pygame

from src.components.game_elements import PlayerProjectile
from src.config import *


class Player:
    # Cache de classe pour les images (chargées une seule fois)
    _images_cache = None
    _images_flipped_cache = None

    def __init__(self, start_x, ground_y):
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "elements")

        # Charger les images une seule fois pour toutes les instances
        if Player._images_cache is None:
            Player._images_cache = [
                pygame.image.load(os.path.join(base_path, "player1.png")).convert_alpha(),
                pygame.image.load(os.path.join(base_path, "player2.png")).convert_alpha(),
                pygame.image.load(os.path.join(base_path, "player3.png")).convert_alpha()
            ]
            Player._images_flipped_cache = [
                pygame.transform.flip(img, True, False) for img in Player._images_cache
            ]

        self.images = Player._images_cache
        self.images_flipped = Player._images_flipped_cache

        self.rect = self.images[0].get_rect(bottomleft=(start_x, ground_y))
        self.old_bottom = self.rect.bottom

        # Animation
        self.animation_index = 0
        self.current_image = self.images[0]
        self.animation_timer = 0
        self.animation_delay = 8
        self.last_direction = 1

        # Touches
        self.pressed_keys = []
        self.space_pressed = False

        # Physique
        self.velocity_y = 0
        self.on_ground = False
        self.is_jumping = False
        self.old_top = self.rect.top

        # Échelle
        self.climbing = False  # True = joueur accroché à une échelle

        # Coeurs
        self.hearts = 3

        # IDs des briques traversées actuellement par dessous (phase de montée)
        self._active_pass_through_bricks = set()
        self._pass_through_band_bottom = None
        self._pass_through_band_epsilon = 4

        # crousty pouvoir
        self.base_vitesse = MOVE_SPEED
        self.vitesse = self.base_vitesse

        self.speed_timer = 0
        self.power_timer = 0
        self.last_shot_time = 0
        self.projectiles = []
        self.facing_right = True

    def handle_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_d, pygame.K_RIGHT, pygame.K_q, pygame.K_LEFT]:
                if event.key not in self.pressed_keys:
                    self.pressed_keys.append(event.key)
            if event.key == pygame.K_SPACE:
                self.space_pressed = True
        elif event.type == pygame.KEYUP:
            if event.key in self.pressed_keys:
                self.pressed_keys.remove(event.key)
            if event.key == pygame.K_SPACE:
                self.space_pressed = False

    def update(self, solid_rects=None, ladder_rects=None, ground_rect=None, top_platforms=None, bricks_below_ids=None):
        self.old_top = self.rect.top
        # TODO : OPTIMISATION passer toutes les listes possibles en sets (set o(1) liste o(n)
        if solid_rects is None:
            solid_rects = []
        if ladder_rects is None:
            ladder_rects = []
        if top_platforms is None:
            top_platforms = []
        if bricks_below_ids is None:
            bricks_below_ids = set()

        keys = pygame.key.get_pressed()
        wants_up = keys[pygame.K_z] or keys[pygame.K_UP]
        wants_down = keys[pygame.K_s] or keys[pygame.K_DOWN]

        all_solids = list(solid_rects)
        if ground_rect:
            all_solids.append(ground_rect)

        # Solides sans les top_platforms (utilisés pendant la descente d'échelle)
        solids_no_top = [s for s in all_solids if s not in top_platforms]

        current_ladder = self._get_current_ladder(ladder_rects)
        on_ladder = current_ladder is not None
        ladder_to_descend = self._get_ladder_to_descend(ladder_rects)

        # ----------------------------------------------------------------
        # LOGIQUE ESCALADE
        # ----------------------------------------------------------------
        if self.climbing:
            if not on_ladder:
                self.climbing = False
            else:
                self.is_jumping = False
                self.velocity_y = 0

                if wants_up:
                    self.rect.y -= 3
                elif wants_down:
                    # En descente, ignorer les top_platforms pour ne pas être bloqué
                    test = self.rect.move(0, 3)
                    blocked = any(test.colliderect(s) for s in solids_no_top)
                    if not blocked:
                        self.rect.y += 3
                # Aucune touche → figé

        elif on_ladder and wants_up:
            self.climbing = True
            self.velocity_y = 0
            self.is_jumping = False
            self.rect.y -= 3

        elif ladder_to_descend is not None and wants_down and self.on_ground:
            # Descente depuis le top_platform : on entre dans l'échelle en ignorant le top_platform
            self.climbing = True
            self.velocity_y = 0
            self.is_jumping = False
            self.rect.y += 4  # Passer sous le top_platform

        # ----------------------------------------------------------------
        # SAUT
        # ----------------------------------------------------------------
        if self.space_pressed and self.on_ground and not self.climbing:
            self.velocity_y = JUMP_VELOCITY
            self.is_jumping = True
            self.on_ground = False

        # ----------------------------------------------------------------
        # GRAVITÉ
        # ----------------------------------------------------------------
        if not self.climbing:
            self.velocity_y += GRAVITY_ACCEL
            self.rect.y += int(self.velocity_y)

        # ----------------------------------------------------------------
        # COLLISIONS VERTICALES
        # Pendant la descente d'échelle, ignorer les top_platforms
        # ----------------------------------------------------------------
        collision_solids = solids_no_top if (self.climbing and wants_down) else all_solids

        if self.velocity_y >= 0:
            self._active_pass_through_bricks.clear()
            self._pass_through_band_bottom = None

        self.on_ground = False
        active_pass_through = set()
        for solid in collision_solids:
            if self.rect.colliderect(solid):
                # Si le joueur monte et que ce solid est un Brick par dessous, on traverse
                solid_id = id(solid)
                if self.velocity_y < 0 and solid_id in bricks_below_ids:
                    came_from_below = self.old_top >= (solid.bottom - 2)
                    if came_from_below:
                        # Verrouille la bande Y de la rangée traversée (briques adjacentes).
                        self._pass_through_band_bottom = solid.bottom

                    same_row_band = (
                            self._pass_through_band_bottom is not None
                            and abs(solid.bottom - self._pass_through_band_bottom) <= self._pass_through_band_epsilon
                    )
                    already_passing = solid_id in self._active_pass_through_bricks
                    if came_from_below or already_passing or same_row_band:
                        active_pass_through.add(solid_id)
                        continue

                if self.velocity_y >= 0 and self.rect.bottom - int(self.velocity_y) <= solid.top + 6:
                    self.rect.bottom = solid.top
                    self.velocity_y = 0
                    self.on_ground = True
                    self.is_jumping = False
                elif self.velocity_y < 0:
                    self.rect.top = solid.bottom
                    self.velocity_y = 0

        # Conserve seulement les briques encore traversées pendant la montée.
        if self.velocity_y < 0 and active_pass_through:
            self._active_pass_through_bricks = active_pass_through
        else:
            self._active_pass_through_bricks.clear()
            if self.velocity_y >= 0:
                self._pass_through_band_bottom = None

        # ----------------------------------------------------------------
        # DÉPLACEMENT HORIZONTAL
        # ----------------------------------------------------------------
        if self.pressed_keys:
            key = self.pressed_keys[-1]
            if key in [pygame.K_d, pygame.K_RIGHT]:
                self._move_horizontal(1, all_solids, bricks_below_ids)
            elif key in [pygame.K_q, pygame.K_LEFT]:
                self._move_horizontal(-1, all_solids, bricks_below_ids)

        if self.rect.left < 0:
            self.rect.left = 0

        # Mise à jour des projectiles (sans collision avec le décor)
        alive_projectiles = []
        for p in self.projectiles:
            if p.update():
                alive_projectiles.append(p)
        self.projectiles = alive_projectiles

        self.update_powerups()
        self._update_animation()

    # ----------------------------------------------------------------
    # HELPERS
    # ----------------------------------------------------------------

    def _get_current_ladder(self, ladder_rects):
        """
        Retourne l'échelle que le joueur chevauche (centre X du joueur dans
        la largeur de l'échelle ET chevauchement vertical), ou None.
        """
        player_center_x = self.rect.centerx
        for lr in ladder_rects:
            # Le centre horizontal du joueur doit être dans la largeur de l'échelle
            if lr.left <= player_center_x <= lr.right:
                # Le joueur doit chevaucher verticalement l'échelle
                if self.rect.bottom > lr.top and self.rect.top < lr.bottom:
                    return lr
        return None

    def _get_ladder_to_descend(self, ladder_rects):
        """
        Retourne une échelle dont le top est juste sous les pieds du joueur
        (le joueur se tient sur son top_platform et peut initier la descente).
        """
        player_center_x = self.rect.centerx
        for lr in ladder_rects:
            if lr.left <= player_center_x <= lr.right:
                if abs(self.rect.bottom - lr.top) <= 8:
                    return lr
        return None

    def _move_horizontal(self, direction, all_solids, bricks_below_ids):
        self.rect.x += self.vitesse * direction
        self.last_direction = direction

        # Mise à jour de l'orientation pour le tir ---
        if direction == 1:
            self.facing_right = True
        elif direction == -1:
            self.facing_right = False

        for solid in all_solids:
            if not self.rect.colliderect(solid):
                continue

            # Pendant une traversée active par dessous, on ignore la correction
            # horizontale sur les Brick pour éviter le TP latéral entre briques collées.
            if (
                    self.velocity_y < 0
                    and id(solid) in bricks_below_ids
                    and self._pass_through_band_bottom is not None
                    and abs(solid.bottom - self._pass_through_band_bottom) <= self._pass_through_band_epsilon
            ):
                continue

            if direction == 1:
                self.rect.right = solid.left
            else:
                self.rect.left = solid.right

        if self.rect.left < 0:
            self.rect.left = 0

        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 3
            img = self.images[self.animation_index]
            self.current_image = img if direction == 1 else self.images_flipped[self.animation_index]

    def _update_animation(self):
        pass  # L'image reste sur la dernière frame (dynamique)

    def get_hearts(self):
        return self.hearts

    def set_hearts(self, value):
        self.hearts = value

    def add_hearts(self, value):
        # L'écran de game over est affiché à partir de level1,
        # car il ne semble pas possible de changer de scène à partir de cette class.
        if self.hearts > 0:
            self.hearts += value

    def bounce(self, velocity=None):
        """Applique un rebond vers le haut (après avoir tué un ennemi en sautant dessus)."""
        if velocity is None:
            velocity = JUMP_VELOCITY * 0.75  # Rebond légèrement moins puissant qu'un saut normal
        self.velocity_y = velocity
        self.on_ground = False
        self.is_jumping = True

    def set_old_bottom(self):
        self.old_bottom = self.rect.bottom

    def draw(self, screen, offset_x=0, offset_y=0):
        temp_rect = self.rect.move(-offset_x, -offset_y)
        screen.blit(self.current_image, temp_rect)

        for p in self.projectiles:
            p.draw(screen, offset_x, offset_y)

    def activate_speed(self, duration_sec):
        self.vitesse = self.base_vitesse * 2
        self.speed_timer = duration_sec * 60

    def activate_power(self, duration_sec):
        self.power_timer = duration_sec * 60

    def update_powerups(self):
        # OPTIM: Accès direct aux attributs (définis dans __init__)
        if self.speed_timer > 0:
            self.speed_timer -= 1
            if self.speed_timer <= 0:
                self.vitesse = self.base_vitesse

        # Gestion du Power (tir)
        # OPTIM: Accès direct aux attributs (définis dans __init__)
        if self.power_timer > 0:
            self.power_timer -= 1
            self.shoot()

    def shoot(self):
        now = pygame.time.get_ticks()
        can_shoot = self.last_shot_time == 0 or (now - self.last_shot_time) >= 1500
        if not can_shoot:
            return

        self.last_shot_time = now
        direction = 1 if self.facing_right else -1

        # Spawn le projectile 50 px devant le joueur
        spawn_x = self.rect.centerx + (50 * direction)
        spawn_y = self.rect.centery

        new_p = PlayerProjectile(
            spawn_x,
            spawn_y,
            direction
        )
        self.projectiles.append(new_p)
