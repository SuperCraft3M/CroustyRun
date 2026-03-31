import time
import os

from src.scenes.scene import Scene
from src.components.enemy import Bin
from src.components.game_elements import (
    Brick,
    LuckyCrousty,
    CroustyItem,
    MobilePlatform,
    build_ground_collision_rects,
    build_ladder_rects,
    build_solid_rects,
    build_top_platforms,
)
from src.utils.functions import (
    pygame,
    show_time,
)

class BaseLevelScene(Scene):
    """Classe de base pour mutualiser la boucle gameplay des niveaux."""

    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)
        self.player = None

        self.camera_offset_x = 0
        self.camera_offset_y = 0
        self.time_collide_enemies = 0
        self.time_blinking = 0
        self.isEnemyCollision = False
        self.enemies_collided = []

        # Config standard pour que les fichiers de niveaux ne contiennent que du placement.
        self.show_progress_bar = False
        self.progress_bar_height = 8
        self.track_last_ground_position = False
        self.position_save_interval_seconds = 1.0
        self.last_ground_position = None
        self.last_position_save_time = time.time()
        self.fall_respawn_enabled = False
        self.fall_margin_pixels = 100
        self.auto_game_over_enabled = True

        self.pathtoassets = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "hearts")
        self.alive_heart_img = pygame.image.load(os.path.join(self.pathtoassets, "alive_heart.png")).convert_alpha()
        self.dead_heart_img = pygame.image.load(os.path.join(self.pathtoassets, "dead_heart.png")).convert_alpha()

    def setup_level_common(self):
        """Construit les listes dérivées à appeler en fin de __init__ du niveau."""
        self.bricks_below_ids = {
            id(el.rect) for el in self.elements if isinstance(el, Brick)
        }
        self.solid_rects = build_ground_collision_rects(self.ground_sections) + build_solid_rects(self.elements)
        self.ladder_rects = build_ladder_rects(self.elements)
        self.top_platforms = build_top_platforms(self.elements)

    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)

        screen_w = screen.get_width()
        screen_h = screen.get_height()
        view_rect = pygame.Rect(self.camera_offset_x, self.camera_offset_y, screen_w, screen_h)

        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="mid")
        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="overlay")

        for el in self.elements:
            if isinstance(el, MobilePlatform):
                el.draw(screen, self.camera_offset_x, self.camera_offset_y, self.player.rect, self)
            else:
                el.draw(screen, self.camera_offset_x, self.camera_offset_y)

        if self.isEnemyCollision:
            self.time_blinking += 1
            if self.time_blinking % 14 < 7:
                self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)
        else:
            self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)

        for enemy in self.enemies:
            if view_rect.colliderect(enemy.rect):
                enemy.draw(screen, self.camera_offset_x, self.camera_offset_y)

            if hasattr(enemy, "projectiles"):
                for projectile in enemy.projectiles:
                    if view_rect.colliderect(projectile.rect):
                        projectile.draw(screen, self.camera_offset_x, self.camera_offset_y)

        show_time(screen, self.game.timer, self.font)
        if self.show_progress_bar:
            self._draw_progress_bar(screen)
        super().draw(screen)

        self._draw_hearts(screen)

        # Dessiner les projectiles du joueur
        for p in self.player.projectiles:
            p.draw(screen, self.camera_offset_x, self.camera_offset_y)


    def _draw_hearts(self, screen):
        nb_hearts = self.player.get_hearts()

        if nb_hearts >= 3:
            screen.blit(self.alive_heart_img, (30, 30))
            screen.blit(self.alive_heart_img, (90, 30))
            screen.blit(self.alive_heart_img, (150, 30))
        elif nb_hearts == 2:
            screen.blit(self.alive_heart_img, (30, 30))
            screen.blit(self.alive_heart_img, (90, 30))
            screen.blit(self.dead_heart_img, (150, 30))
        elif nb_hearts == 1:
            screen.blit(self.alive_heart_img, (30, 30))
            screen.blit(self.dead_heart_img, (90, 30))
            screen.blit(self.dead_heart_img, (150, 30))
        else:
            screen.blit(self.dead_heart_img, (30, 30))
            screen.blit(self.dead_heart_img, (90, 30))
            screen.blit(self.dead_heart_img, (150, 30))

    def _draw_progress_bar(self, screen):
        barre_x = 0
        barre_y = 0
        barre_largeur = screen.get_width()
        barre_hauteur = self.progress_bar_height

        pourcentage = self.player.rect.centerx / self.level_width
        pourcentage = max(0, min(1, pourcentage))

        fond_rect = pygame.Rect(barre_x, barre_y, barre_largeur, barre_hauteur)
        pygame.draw.rect(screen, (40, 40, 40), fond_rect)

        progression_largeur = barre_largeur * pourcentage
        if progression_largeur > 0:
            progression_rect = pygame.Rect(barre_x, barre_y, progression_largeur, barre_hauteur)
            if pourcentage < 0.33:
                couleur = (200, 100, 0)
            elif pourcentage < 0.66:
                couleur = (200, 200, 0)
            else:
                couleur = (0, 200, 0)
            pygame.draw.rect(screen, couleur, progression_rect)

        pygame.draw.rect(screen, (255, 255, 255), fond_rect, 2)

    def enter(self):
        if not self.game.timer.running:
            self.game.timer.start()

    def exit(self):
        if self.game.timer.running:
            self.game.timer.pause()

    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.player.pressed_keys.clear()
            self.player.space_pressed = False
            self.game.change_scene("pause_menu")
            return
        self.player.handle_events(event)

    def update(self):
        # Mise à jour du joueur, de la caméra, etc. (code déjà présent)

        # --- BOUCLE DE MISE À JOUR DES ÉLÉMENTS ---

        #Update des powerups et projectiles du joueur
        if hasattr(self.player, 'update_powerups'):
            self.player.update_powerups()

        alive_projectiles = []
        for p in getattr(self.player, 'projectiles', []):
            # Le projectile renvoie True s'il est en vie, False s'il tape un mur
            if p.update(self.solid_rects):
                alive_projectiles.append(p)
        self.player.projectiles = alive_projectiles

        self.player.update(
            solid_rects=self.solid_rects,
            ladder_rects=self.ladder_rects,
            ground_rect=None,
            top_platforms=self.top_platforms,
            bricks_below_ids=self.bricks_below_ids,
        )

        for el in self.elements:
            if isinstance(el, LuckyCrousty) and not el.activated:
                if self.player.rect.colliderect(el.rect.inflate(0, 2)):
                    if self.player.velocity_y == 0 and self.player.rect.top == el.rect.bottom:
                        el.activated = True
                        el.update(self)

        for el in self.elements[:]:
            if isinstance(el, CroustyItem):
                el.update()
                el.check_player_collision(self.player, self)
            elif isinstance(el, MobilePlatform):
                el.animation_rotation()
            elif hasattr(el, 'update') and not isinstance(el, LuckyCrousty):
                el.update()

        if self.track_last_ground_position and self.player.on_ground:
            temps_actuel = time.time()
            if temps_actuel - self.last_position_save_time >= self.position_save_interval_seconds:
                self.last_ground_position = (self.player.rect.centerx, self.player.rect.centery)
                self.last_position_save_time = temps_actuel

        for el in self.elements:
            if isinstance(el, LuckyCrousty) and not el.activated:
                horiz = (self.player.rect.left < el.rect.right and self.player.rect.right > el.rect.left)
                vert = (self.player.old_top > el.rect.bottom and self.player.rect.top <= el.rect.bottom)
                if horiz and vert:
                    el.activated = True

        while not (time.time() < self.time_collide_enemies + 3) and self.isEnemyCollision:
            self.isEnemyCollision = False
            self.time_collide_enemies = 0
            self.time_blinking = 0

        for i in range(len(self.enemies) - 1, -1, -1):
            enemy = self.enemies[i]

            if isinstance(enemy, Bin):
                enemy.update(self.player, self.solid_rects)
            else:
                enemy.update(self.solid_rects)

            if hasattr(enemy, "projectiles"):
                for p_i in range(len(enemy.projectiles) - 1, -1, -1):
                    projectile = enemy.projectiles[p_i]
                    if self.player.rect.colliderect(projectile.rect):
                        enemy.projectiles.pop(p_i)
                        # Perdre une vie seulement si pas en invincibilité
                        if not self.isEnemyCollision:
                            self.isEnemyCollision = True
                            self.player.add_hearts(-1)
                            self.time_collide_enemies = time.time()

            if self.player.rect.colliderect(enemy.rect):
                # Tuer l'ennemi en sautant dessus
                if self.player.rect.bottom >= enemy.rect.top and self.player.old_bottom <= enemy.rect.top:
                    self.enemies.pop(i)
                    self.player.bounce()
                else:
                    # Collision latérale : toujours tuer l'ennemi
                    self.enemies_collided.append(enemy)
                    self.enemies.pop(i)
                    # Perdre une vie seulement si pas en invincibilité
                    if not self.isEnemyCollision:
                        self.time_collide_enemies = time.time()
                        self.isEnemyCollision = True
                        self.player.add_hearts(-1)

        self.player.set_old_bottom()

        if self.player.rect.right > self.level_width:
            self.player.rect.right = self.level_width

        self.camera_offset_x = max(
            0,
            min(
                self.player.rect.centerx - (self.game.screen_width / 2),
                self.level_width - self.game.screen_width,
            ),
        )
        self.camera_offset_y = max(
            0,
            min(
                self.player.rect.centery - (self.game.screen_height / 2),
                self.level_height - self.game.screen_height,
            ),
        )

        if self.fall_respawn_enabled and not self.isEnemyCollision and self._is_player_falling_out():
            self.player.add_hearts(-1)
            self.isEnemyCollision = True
            self.time_collide_enemies = time.time()
            if self.last_ground_position is not None:
                pos_x, pos_y = self.last_ground_position
                self.player.rect.centerx = pos_x
                self.player.rect.centery = pos_y

        # TODO : vérifier que ca marche car je crois pas que ca fonctionne
        if self.auto_game_over_enabled and self.player.get_hearts() <= 0:
            self.game.change_scene("game_over")

        if self.player.rect.right >= self.level_width:
            if self.game.timer.running:
                self.game.timer.pause()
            self.on_level_complete()

    def on_level_complete(self):
        """Hook: action supplémentaire à la fin du niveau."""
        return

    def _is_player_falling_out(self):
        limite_chute = self.camera_offset_y + self.game.screen_height + self.fall_margin_pixels
        return self.player.rect.top > limite_chute

