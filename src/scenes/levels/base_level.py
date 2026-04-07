import os
import random
import time

from src.config import isDevMode
from src.scenes.scene import Scene
from src.components.game_elements import (
    build_ground_collision_rects,
    build_ladder_rects,
    build_solid_rects,
    build_top_platforms,
)
from src.utils.functions import (
    pygame,
    show_time,
    resource_path,
)

# OPTIM: Cache global pour les images de niveau
_level_image_cache = {}


def _load_level_image(path, convert_alpha=True):
    """Charge une image avec cache pour éviter les appels répétés à pygame.image.load"""
    if path not in _level_image_cache:
        if convert_alpha:
            _level_image_cache[path] = pygame.image.load(path).convert_alpha()
        else:
            _level_image_cache[path] = pygame.image.load(path).convert()
    return _level_image_cache[path]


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
        self.has_touched_brick = False  # Track si le joueur a touché une brick/obstacle

        # Son de marche sur le ground
        self.ground_walk_sound = pygame.mixer.Sound(resource_path("assets/sounds/ground.mp3"))
        self.is_ground_sound_playing = False
        self.ground_sound_grace_frames = 0  # Frames de grâce avant d'arrêter le son

        # Son de saut
        self.jump_sound = pygame.mixer.Sound(resource_path("assets/sounds/jump.mp3"))
        self.player_was_on_ground = True  # Pour détecter le début du saut

        # Son de perte de vie
        self.oof_sound = pygame.mixer.Sound(resource_path("assets/sounds/oof.mp3"))

        # Son quand il reste 1 vie
        self.aie_sound = pygame.mixer.Sound(resource_path("assets/sounds/aie.mp3"))

        # Son de marche sur métal (MobilePlatform)
        self.metal_walk_sound = pygame.mixer.Sound(resource_path("assets/sounds/walk_metal.mp3"))
        self.is_metal_sound_playing = False
        self.metal_sound_grace_frames = 0

        # Son de mort d'ennemi
        self.kill_enemy_sound = pygame.mixer.Sound(resource_path("assets/sounds/kill_enemy.mp3"))

        # Son de tir ennemi (Bin)
        self.shoot_enemy_sound = pygame.mixer.Sound(resource_path("assets/sounds/shoot_enemies.mp3"))

        # Son d'activation du LuckyCrousty
        self.crousty_box_sound = pygame.mixer.Sound(resource_path("assets/sounds/crousty_box.mp3"))

        # Son de chute dans le vide
        self.fall_void_sound = pygame.mixer.Sound(resource_path("assets/sounds/fall_void.mp3"))

        # Sons aléatoires pendant le niveau (joués toutes les 30 secondes)
        self.random_sounds = [
            pygame.mixer.Sound(resource_path("assets/sounds/vite.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/too_easy.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/tellement_immediat.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/one_left.mp3")),
        ]
        self.last_random_sound_time = None  # Initialisé dans enter()

        # OPTIM: Utilise le cache d'images
        self.alive_heart_img = _load_level_image(resource_path("assets/elements/hearts/alive_heart.png"))
        self.dead_heart_img = _load_level_image(resource_path("assets/elements/hearts/dead_heart.png"))

        # Délai avant game over
        self.game_over_delay_active = False
        self.game_over_delay_timer = 0

        # OPTIM: Utilise le cache d'images
        self.crousty_power_icon = _load_level_image(resource_path("assets/elements/crousty_power.png"))
        self.crousty_vitesse_icon = _load_level_image(resource_path("assets/elements/crousty_vitesse.png"))

        # Camion/BinTruck de fin de niveau et scène suivante
        self.camion = None  # Ancien camion (deprecated)
        self.bin_truck = None  # Nouveau camion poubelle
        self.next_scene = None  # Nom de la scène suivante (cutscene)

        # Charger les images de fond (background et city)
        self.backgrounds_path = resource_path("assets/backgrounds")
        self._load_background_images()

    def _load_background_images(self):
        """Charge les images de fond (background et city) selon le niveau de pollution."""
        pollution = self.get_pollution_level()

        # Mapping des noms de fichiers selon le niveau de pollution
        background_files = {
            "polluted": "background_polluted.png",
            "midPolluted": "background_midPolluted.png",
            "clean": "background_clean.png"
        }
        city_files = {
            "polluted": "polluted.png",
            "midPolluted": "midPolluted.png",
            "clean": "clean.png"
        }

        # OPTIM: Charger le background avec cache
        bg_file = background_files.get(pollution, "background_polluted.png")
        self.background_img = _load_level_image(
            os.path.join(self.backgrounds_path, bg_file), convert_alpha=False)
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))

        # OPTIM: Charger la city avec cache
        city_file = city_files.get(pollution, "polluted.png")
        self.city_img = _load_level_image(
            os.path.join(self.backgrounds_path, city_file))

        # OPTIM: Charger l'underground avec cache
        self.underground_img = _load_level_image(
            os.path.join(self.backgrounds_path, "underground.png"))

    def get_pollution_level(self):
        """Retourne le niveau de pollution du niveau. À surcharger dans les sous-classes."""
        return "polluted"

    def get_city_base_y(self):
        """Retourne la position Y de base pour la city.
        Par défaut, 164 pixels depuis le bas (hauteur du ground_mid_1)."""
        return 164

    def setup_level_common(self):
        """Construit les listes dérivées à appeler en fin de __init__ du niveau."""
        # OPTIM: Utilise l'attribut booléen au lieu de isinstance (accès direct)
        self.bricks_below_ids = {
            id(el.rect) for el in self.elements if el.is_brick
        }
        self.solid_rects = build_ground_collision_rects(self.ground_sections) + build_solid_rects(self.elements)

        # Ajouter le camion/bin_truck aux solides s'il existe
        if self.camion:
            self.solid_rects.append(self.camion.rect)
        if self.bin_truck:
            self.solid_rects.append(self.bin_truck.rect)

        self.ladder_rects = build_ladder_rects(self.elements)
        self.top_platforms = build_top_platforms(self.elements)

    def _draw_city(self, screen, screen_w, screen_h):
        """Dessine la city et l'underground qui se répètent à l'infini en arrière-plan."""
        if not hasattr(self, 'city_img'):
            return

        city_width = self.city_img.get_width()
        city_height = self.city_img.get_height()

        # Position Y de la city : au-dessus du ground (164px de hauteur par défaut)
        # En pygame, Y=0 est en haut, donc on calcule depuis level_height
        ground_height = self.get_city_base_y()  # 164 par défaut
        # La city se place juste au-dessus du ground, donc à level_height - ground_height - city_height
        city_world_y = self.level_height - ground_height - city_height
        city_screen_y = city_world_y - self.camera_offset_y

        # Calculer la première position X visible
        start_x = -(self.camera_offset_x % city_width)

        # Dessiner la city en boucle pour couvrir tout l'écran
        x = start_x
        while x < screen_w:
            screen.blit(self.city_img, (x, city_screen_y))
            x += city_width

        # Dessiner l'underground sous la city (répété à l'infini)
        if hasattr(self, 'underground_img'):
            underground_width = self.underground_img.get_width()
            underground_height = self.underground_img.get_height()

            # L'underground commence juste en dessous de la city
            underground_world_y = city_world_y + city_height
            underground_screen_y = underground_world_y - self.camera_offset_y

            # Calculer la première position X visible pour l'underground
            start_x_underground = -(self.camera_offset_x % underground_width)

            # Dessiner l'underground verticalement jusqu'au bas de l'écran
            y = underground_screen_y
            while y < screen_h:
                x = start_x_underground
                while x < screen_w:
                    screen.blit(self.underground_img, (x, y))
                    x += underground_width
                y += underground_height

    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)

        screen_w = screen.get_width()
        screen_h = screen.get_height()
        view_rect = pygame.Rect(self.camera_offset_x, self.camera_offset_y, screen_w, screen_h)

        # Dessiner la city et l'underground qui se répètent à l'infini
        self._draw_city(screen, screen_w, screen_h)

        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="mid")
        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="overlay")

        # OPTIM: Utilise les attributs booléens au lieu de isinstance (accès direct)
        for el in self.elements:
            if el.is_mobile_platform:
                el.draw(screen, self.camera_offset_x, self.camera_offset_y, self.player.rect, self)
            else:
                el.draw(screen, self.camera_offset_x, self.camera_offset_y)

        # Dessiner le camion/bin_truck de fin de niveau
        if self.camion:
            self.camion.draw(screen, self.camera_offset_x, self.camera_offset_y)
        if self.bin_truck:
            self.bin_truck.draw(screen, self.camera_offset_x, self.camera_offset_y)

        if self.isEnemyCollision:
            self.time_blinking += 1
            if self.time_blinking % 14 < 7:
                self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)
        else:
            self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)

        for enemy in self.enemies:
            if view_rect.colliderect(enemy.rect):
                enemy.draw(screen, self.camera_offset_x, self.camera_offset_y)

            # OPTIM: Utilise l'attribut booléen au lieu de hasattr (accès direct)
            if enemy.has_projectiles:
                for projectile in enemy.projectiles:
                    if view_rect.colliderect(projectile.rect):
                        projectile.draw(screen, self.camera_offset_x, self.camera_offset_y)

        show_time(screen, self.game.timer, self.font)
        super().draw(screen)

        self._draw_hearts(screen)
        self._draw_active_powerups(screen)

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
            # Mort complète : tous les cœurs sont gris
            screen.blit(self.dead_heart_img, (30, 30))
            screen.blit(self.dead_heart_img, (90, 30))
            screen.blit(self.dead_heart_img, (150, 30))

    def _draw_active_powerups(self, screen):
        """Affiche les icônes des pouvoirs actifs en bas à droite de l'écran."""
        screen_w = screen.get_width()
        screen_h = screen.get_height()

        margin = 20  # Marge depuis le bord de l'écran
        icon_spacing = 10  # Espacement entre les icônes

        icons_to_draw = []

        # OPTIM: Accès direct aux attributs du joueur (définis dans Player.__init__)
        if self.player.power_timer > 0:
            icons_to_draw.append(self.crousty_power_icon)

        # OPTIM: Accès direct aux attributs du joueur (définis dans Player.__init__)
        if self.player.speed_timer > 0:
            icons_to_draw.append(self.crousty_vitesse_icon)

        # Dessiner les icônes de droite à gauche en bas à droite
        x_offset = margin
        for icon in icons_to_draw:
            icon_w = icon.get_width()
            icon_h = icon.get_height()
            x_pos = screen_w - x_offset - icon_w
            y_pos = screen_h - margin - icon_h
            screen.blit(icon, (x_pos, y_pos))
            x_offset += icon_w + icon_spacing


    def enter(self):
        if not self.game.timer.running:
            self.game.timer.start()
        # Initialiser le timer pour les sons aléatoires (premier son après 30 secondes)
        if self.last_random_sound_time is None:
            self.last_random_sound_time = time.time()

    def exit(self):
        if self.game.timer.running:
            self.game.timer.pause()
        # Arrêter le son de marche quand on quitte le niveau
        if self.is_ground_sound_playing:
            self.ground_walk_sound.stop()
            self.is_ground_sound_playing = False
        # Arrêter le son de marche sur métal quand on quitte le niveau
        if self.is_metal_sound_playing:
            self.metal_walk_sound.stop()
            self.is_metal_sound_playing = False

    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.player.pressed_keys.clear()
            self.player.space_pressed = False
            self.game.change_scene("pause_menu")
            return
        self.player.handle_events(event)

    def update(self):
        # OPTIM: Utilise les attributs booléens au lieu de isinstance (accès direct)
        for el in self.elements:
            if el.is_lucky_crousty:
                continue  # LuckyCrousty est géré séparément avec level_scene
            # OPTIM: Utilise has_update au lieu de hasattr pour éviter les appels dynamiques
            if el.has_update:
                el.update()

        self.player.update(
            solid_rects=self.solid_rects,
            ladder_rects=self.ladder_rects,
            ground_rect=None,
            top_platforms=self.top_platforms,
            bricks_below_ids=self.bricks_below_ids,
        )

        # Mettre à jour le son de marche sur le ground
        self._update_ground_walk_sound()

        # Jouer un son aléatoire toutes les 30 secondes
        current_time = time.time()
        if current_time - self.last_random_sound_time >= 30:
            random.choice(self.random_sounds).play()
            self.last_random_sound_time = current_time

        # Jouer le son de saut quand le joueur saute
        if self.player_was_on_ground and not self.player.on_ground and self.player.is_jumping:
            self.jump_sound.play()
        self.player_was_on_ground = self.player.on_ground

        if self.track_last_ground_position and self.player.on_ground:
            # Ne sauvegarder la position que si le joueur est sur un sol fixe (GroundSection)
            # et non sur une plateforme mobile
            if self._is_player_on_fixed_ground():
                temps_actuel = time.time()
                if temps_actuel - self.last_position_save_time >= self.position_save_interval_seconds:
                    self.last_ground_position = (self.player.rect.centerx, self.player.rect.centery)
                    self.last_position_save_time = temps_actuel

        # OPTIM: Utilise les attributs booléens au lieu de isinstance (accès direct)
        for el in self.elements:
            if el.is_lucky_crousty and not el.activated:
                # Check collision classique
                horiz = (self.player.rect.left < el.rect.right and self.player.rect.right > el.rect.left)
                vert = (self.player.old_top > el.rect.bottom and self.player.rect.top <= el.rect.bottom)
                if horiz and vert:
                    el.activated = True
                    self.crousty_box_sound.play()
                    # On force l'update immédiatement pour créer l'item
                    el.update(self)

                    # 2. UPDATE GÉNÉRAL (Mouvement et Items)
        # OPTIM: Utilise les attributs booléens au lieu de isinstance (accès direct)
        for el in self.elements[:]:
            if el.is_crousty_item:
                el.update()
                el.check_player_collision(self.player, self)
            elif el.is_mobile_platform:
                el.animation_rotation()
            # On ajoute l'update pour LuckyCrousty SI il vient d'être activé mais n'a pas encore spawn
            elif el.is_lucky_crousty:
                if el.activated and not el.has_spawned:
                    el.update(self)
            elif el.is_spike:
                touch_top = (self.player.rect.bottom == el.rect.top)
                overlap_x = (self.player.rect.right > el.rect.left) and (self.player.rect.left < el.rect.right)
                if touch_top and overlap_x:
                    if not self.isEnemyCollision:
                        self.isEnemyCollision = True
                        self._player_lose_heart()
                        self.time_collide_enemies = time.time()
                        self.player.bounce(velocity=-15)
            elif el.has_update:
                el.update()


        while not (time.time() < self.time_collide_enemies + 3) and self.isEnemyCollision:
            self.isEnemyCollision = False
            self.time_collide_enemies = 0
            self.time_blinking = 0

        for i in range(len(self.enemies) - 1, -1, -1):
            enemy = self.enemies[i]

            # OPTIM: Utilise l'attribut booléen au lieu de isinstance (accès direct)
            if enemy.is_bin:
                # Tracker le nombre de projectiles avant l'update pour détecter un nouveau tir
                projectiles_before = len(enemy.projectiles)
                enemy.update(self.player, self.solid_rects)
                # Si un nouveau projectile a été ajouté, jouer le son de tir
                if len(enemy.projectiles) > projectiles_before:
                    self.shoot_enemy_sound.play()
            else:
                enemy.update(self.solid_rects)

            # OPTIM: Utilise l'attribut booléen au lieu de hasattr (accès direct)
            if enemy.has_projectiles:
                for p_i in range(len(enemy.projectiles) - 1, -1, -1):
                    projectile = enemy.projectiles[p_i]
                    if self.player.rect.colliderect(projectile.rect):
                        enemy.projectiles.pop(p_i)
                        # Perdre une vie seulement si pas en invincibilité
                        if not self.isEnemyCollision:
                            self.isEnemyCollision = True
                            self._player_lose_heart()
                            self.time_collide_enemies = time.time()

            if self.player.rect.colliderect(enemy.rect):
                # Tuer l'ennemi en sautant dessus
                if self.player.rect.bottom >= enemy.rect.top and self.player.old_bottom <= enemy.rect.top:
                    self.enemies.pop(i)
                    self.kill_enemy_sound.play()
                    self.player.bounce()
                else:
                    # Collision latérale : toujours tuer l'ennemi
                    self.enemies_collided.append(enemy)
                    self.enemies.pop(i)
                    # Perdre une vie seulement si pas en invincibilité
                    if not self.isEnemyCollision:
                        self.time_collide_enemies = time.time()
                        self.isEnemyCollision = True
                        self._player_lose_heart()

        # Gestion des collisions des projectiles du joueur
        for p_i in range(len(self.player.projectiles) - 1, -1, -1):
            player_proj = self.player.projectiles[p_i]
            proj_destroyed = False

            # Collision avec les solides (décor)
            for solid in self.solid_rects:
                if player_proj.rect.colliderect(solid):
                    proj_destroyed = True
                    break

            # Collision avec les ennemis
            if not proj_destroyed:
                for e_i in range(len(self.enemies) - 1, -1, -1):
                    enemy = self.enemies[e_i]
                    if player_proj.rect.colliderect(enemy.rect):
                        # Tuer l'ennemi
                        self.enemies.pop(e_i)
                        self.kill_enemy_sound.play()
                        proj_destroyed = True
                        break

            # Collision avec les projectiles des Bin
            if not proj_destroyed:
                for enemy in self.enemies:
                    # OPTIM: Utilise l'attribut booléen au lieu de hasattr (accès direct)
                    if enemy.has_projectiles:
                        for ep_i in range(len(enemy.projectiles) - 1, -1, -1):
                            enemy_proj = enemy.projectiles[ep_i]
                            if player_proj.rect.colliderect(enemy_proj.rect):
                                # Détruire les deux projectiles
                                enemy.projectiles.pop(ep_i)
                                proj_destroyed = True
                                break
                    if proj_destroyed:
                        break

            # Supprimer le projectile du joueur si détruit
            if proj_destroyed:
                self.player.projectiles.pop(p_i)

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
            # Si il reste 1 vie, jouer uniquement le son "aie", sinon le son de chute
            if self.player.get_hearts() == 1:
                self.aie_sound.play()
            else:
                self.fall_void_sound.play()
            self.isEnemyCollision = True
            self.time_collide_enemies = time.time()
            if self.last_ground_position is not None:
                pos_x, pos_y = self.last_ground_position
                self.player.rect.centerx = pos_x
                self.player.rect.centery = pos_y

        # TODO : vérifier que ca marche car je crois pas que ca fonctionne
        # J'ai bien l'air de penser que ça fonctionne parfaitement (Wassity)
        if self.auto_game_over_enabled and self.player.get_hearts() <= 0:
            # Démarrer le délai avant game over si pas encore actif
            if not self.game_over_delay_active:
                self.game_over_delay_active = True
                self.game_over_delay_timer = 0

            # Attendre un peu avant de lancer le game over (pour voir les cœurs gris)
            self.game_over_delay_timer += 1
            if self.game_over_delay_timer > 10:  # 0.15 seconde de délai
                if not isDevMode:
                    self.game.change_scene("game_over")
                else:
                    pass

        # Vérifier si le joueur touche le côté gauche du camion/bin_truck de fin de niveau
        end_vehicle = self.bin_truck or self.camion  # Priorité au bin_truck
        if end_vehicle:
            # Le joueur est proche du côté gauche du véhicule (avec une marge de quelques pixels)
            # car le véhicule est solide et repousse le joueur
            touching_left_side = (
                self.player.rect.right >= end_vehicle.rect.left - 5 and
                self.player.rect.right <= end_vehicle.rect.left + 10 and
                self.player.rect.bottom > end_vehicle.rect.top and
                self.player.rect.top < end_vehicle.rect.bottom
            )
            if touching_left_side:
                if self.game.timer.running:
                    self.game.timer.pause()
                self.on_level_complete()
        # Fallback : si pas de véhicule, utiliser l'ancienne logique (bord droit du niveau)
        elif not end_vehicle and self.player.rect.right >= self.level_width:
            if self.game.timer.running:
                self.game.timer.pause()
            self.on_level_complete()

    def on_level_complete(self):
        """Hook: action supplémentaire à la fin du niveau. Change vers la cutscene suivante."""
        if self.next_scene:
            self.game.change_scene(self.next_scene)
        return

    def _is_player_falling_out(self):
        limite_chute = self.camera_offset_y + self.game.screen_height + self.fall_margin_pixels
        return self.player.rect.top > limite_chute

    def _is_player_on_fixed_ground(self):
        """Vérifie si le joueur est sur un sol fixe (GroundSection, Cloud obstacle, ou Brick/Obstacle après la première brick)."""
        player_feet = pygame.Rect(
            self.player.rect.left,
            self.player.rect.bottom,
            self.player.rect.width,
            5  # Petite zone sous les pieds du joueur
        )

        # Vérifier si le joueur touche une GroundSection
        for section in self.ground_sections:
            ground_rect = section.get_collision_rect()
            if player_feet.colliderect(ground_rect):
                return True

        # OPTIM: Utilise les attributs booléens au lieu de isinstance (accès direct)
        # Vérifier si le joueur touche un Cloud obstacle (sol fixe valide pour respawn)
        for el in self.elements:
            if el.is_cloud and el.is_obstacle:
                if player_feet.colliderect(el.rect):
                    return True

        # Vérifier si le joueur touche une Brick ou un Obstacle
        for el in self.elements:
            if el.is_brick or el.is_obstacle:
                if player_feet.colliderect(el.rect):
                    # Marquer qu'on a touché une brick/obstacle
                    self.has_touched_brick = True
                    return True

        return False

    def _is_player_on_ground_section(self):
        """Vérifie si le joueur est uniquement sur un GroundSection (pas sur une plateforme/brick)."""
        # Zone sous les pieds du joueur (plus grande pour éviter les faux négatifs)
        player_feet = pygame.Rect(
            self.player.rect.left,
            self.player.rect.bottom - 5,
            self.player.rect.width,
            15
        )

        for section in self.ground_sections:
            ground_rect = section.get_collision_rect()
            if player_feet.colliderect(ground_rect):
                return True

        return False

    def _is_player_on_mobile_platform(self):
        """Vérifie si le joueur est sur une MobilePlatform ou un Obstacle."""
        player_feet = pygame.Rect(
            self.player.rect.left,
            self.player.rect.bottom - 5,
            self.player.rect.width,
            15
        )

        for el in self.elements:
            # OPTIM: Utilise des attributs booléens au lieu de isinstance (accès direct)
            if el.is_mobile_platform or el.is_obstacle:
                if player_feet.colliderect(el.rect):
                    return True

        return False

    def _is_player_walking(self):
        """Vérifie si le joueur est en train de marcher (touche de déplacement pressée)."""
        keys = pygame.key.get_pressed()
        return (keys[pygame.K_d] or keys[pygame.K_RIGHT] or
                keys[pygame.K_q] or keys[pygame.K_LEFT] or
                keys[pygame.K_a])  # K_a pour QWERTY

    def _update_ground_walk_sound(self):
        """Met à jour le son de marche sur le ground et sur les MobilePlatform."""
        # Vérifier si le joueur marche sur un GroundSection ou une MobilePlatform
        on_ground_section = self._is_player_on_ground_section()
        on_mobile_platform = self._is_player_on_mobile_platform()
        is_walking = self._is_player_walking()

        should_play_ground = on_ground_section and is_walking and not on_mobile_platform
        should_play_metal = on_mobile_platform and is_walking

        # Gestion du son de marche sur le ground
        if should_play_ground:
            # Réinitialiser les frames de grâce
            self.ground_sound_grace_frames = 5  # 5 frames de grâce
            if not self.is_ground_sound_playing:
                self.ground_walk_sound.play(-1)  # -1 = loop infini
                self.is_ground_sound_playing = True
        else:
            # Décrémenter les frames de grâce
            if self.ground_sound_grace_frames > 0:
                self.ground_sound_grace_frames -= 1
            elif self.is_ground_sound_playing:
                self.ground_walk_sound.stop()
                self.is_ground_sound_playing = False

        # Gestion du son de marche sur métal (MobilePlatform)
        if should_play_metal:
            self.metal_sound_grace_frames = 5
            if not self.is_metal_sound_playing:
                self.metal_walk_sound.play(-1)
                self.is_metal_sound_playing = True
        else:
            if self.metal_sound_grace_frames > 0:
                self.metal_sound_grace_frames -= 1
            elif self.is_metal_sound_playing:
                self.metal_walk_sound.stop()
                self.is_metal_sound_playing = False

    def _player_lose_heart(self):
        """Fait perdre une vie au joueur et joue le son approprié."""
        self.player.add_hearts(-1)
        # Si il reste 1 vie, jouer le son "aie"
        if self.player.get_hearts() == 1:
            self.aie_sound.play()
        else:
            self.oof_sound.play()

