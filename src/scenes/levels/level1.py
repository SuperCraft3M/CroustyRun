from src.scenes.scene import Scene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *
import time

class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        self.level_width = 6000
        self.level_height = 3000

        # --- Fond ---
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))

        # --- Sol dynamique : liste de sections (start_x, end_x, variante) ---
        # Pour changer de sol : ajouter un nouveau dict avec un start_x différent
        # La section s'étend jusqu'au end_x suivant. La variante définit la hauteur du sol
        self.ground_sections = build_ground_sections(self.level_height, [
            dict(start_x=0,    end_x=1500, variant=1, has_left=False, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=1500, end_x=2500, variant=2, has_left=True,  has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=2500, end_x=3500, variant=3, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=4200, end_x=6000, variant=2, has_left=True, has_left_omen=False, has_right=False, has_right_omen=False),
        ])

        # Coordonnée Y du sol de la première section (pour placer les éléments)
        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        self.elements = [
            Ladder(x=300, bottom_y=ground1_y,           is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 50,      is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 100, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 150, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 200, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 250, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 300,     is_top=True),
            Obstacle(x=500, bottom_y=ground1_y),
            Obstacle(x=1000, bottom_y=ground1_y),
            Brick(x=600, bottom_y=ground1_y - 100, version=1),
            Brick(x=765, bottom_y=ground1_y - 135, version=1),
            Brick(x=810, bottom_y=ground1_y - 135, version=2),
            Brick(x=855, bottom_y=ground1_y - 135, version=1),
            Brick(x=900, bottom_y=ground1_y - 135, version=2),
            LuckyCrousty(x=1100, bottom_y=ground1_y - 200),
            Obstacle(x=1650, bottom_y=ground2_y),
            Obstacle(x=2200, bottom_y=ground2_y),
        ]

        self.bricks_below_ids = {
            id(el.rect) for el in self.elements if isinstance(el, Brick)
        }

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=750, bottom_y=ground1_y - 50,type_mouvement="horizontal", cible=1900),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)


        # --- Listes de collision construites automatiquement ---
        self.solid_rects = build_ground_collision_rects(self.ground_sections) + build_solid_rects(self.elements)
        self.ladder_rects = build_ladder_rects(self.elements)
        self.top_platforms = build_top_platforms(self.elements)

        # --- Joueur ---
        self.player = Player(start_x=50, ground_y=ground1_y)

        # --- Ennemis ---
        self.enemies = [
            Fish(start_x=800, ground_y=ground1_y),
            Bin_Move(start_x=1800, ground_y=ground2_y),
            Bin(start_x=2500, ground_y=ground2_y, shoot_interval_seconds=1.5),
        ]
        self.enemies_collided = []

        # --- Caméra ---
        self.camera_offset_x = 0
        self.camera_offset_y = 0

        # --- Gestion du Temps ---
        self.time_collide_enemies = 0
        self.time_blinking = 0

        # --- Gestion des Collisions ---
        self.isEnemyCollision = False

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (50, ground1_y)  # Position de départ par défaut
        self.last_position_save_time = time.time()  # Timer pour sauvegarder toutes les 1 seconde

    def draw(self, screen):
        # Fond
        screen.blit(self.background_img, self.background_rect)

        # Zone visible à l'écran (pour le culling)
        screen_w = screen.get_width()
        screen_h = screen.get_height()
        view_rect = pygame.Rect(self.camera_offset_x, self.camera_offset_y, screen_w, screen_h)

        # Sol : d'abord tous les mid (arrière-plan), puis tous les overlays (premier plan)
        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="mid")
        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="overlay")

        # Éléments de gameplay (culling : ne dessiner que les visibles)

        for el in self.elements:
            if isinstance(el, MobilePlatform):
                el.draw(screen, self.camera_offset_x, self.camera_offset_y, self.player.rect, self)
            else:
                el.draw(screen, self.camera_offset_x, self.camera_offset_y)

        # Joueur
        if self.isEnemyCollision:
            self.time_blinking += 1
            if self.time_blinking % 14 < 7:
                self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)
        else:
            self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)

        # Ennemis (culling)
        for enemy in self.enemies:
            if view_rect.colliderect(enemy.rect):
                enemy.draw(screen, self.camera_offset_x, self.camera_offset_y)

            # Projectiles d'ennemis (si présents)
            if hasattr(enemy, "projectiles"):
                for projectile in enemy.projectiles:
                    if view_rect.colliderect(projectile.rect):
                        projectile.draw(screen, self.camera_offset_x, self.camera_offset_y)

        # Afficher le timer
        show_time(screen, self.game.timer, self.font)

        # === BARRE DE PROGRESSION ===
        # Dimensions de la barre
        barre_x = 0
        barre_y = 0  # Tout en haut de l'écran
        barre_largeur = screen.get_width()
        barre_hauteur = 8  # Hauteur fine

        # Calculer le pourcentage de progression (position du joueur par rapport au niveau)
        pourcentage = self.player.rect.centerx / self.level_width
        # S'assurer que le pourcentage reste entre 0 et 1
        pourcentage = max(0, min(1, pourcentage))

        # Rectangle de fond (barre vide - gris foncé)
        fond_rect = pygame.Rect(barre_x, barre_y, barre_largeur, barre_hauteur)
        pygame.draw.rect(screen, (40, 40, 40), fond_rect)

        # Rectangle de progression (barre remplie - vert qui devient jaune puis rouge)
        progression_largeur = barre_largeur * pourcentage
        if progression_largeur > 0:  # Ne dessiner que s'il y a progression
            progression_rect = pygame.Rect(barre_x, barre_y, progression_largeur, barre_hauteur)
            # Couleur qui change selon la progression
            if pourcentage < 0.33:
                couleur = (200, 100, 0)
            elif pourcentage < 0.66:
                couleur = (200, 200, 0)
            else:
                couleur = (0, 200, 0)
            pygame.draw.rect(screen, couleur, progression_rect)

        # Contour de la barre (bordure blanche)
        pygame.draw.rect(screen, (255, 255, 255), fond_rect, 2)

        # Bouton Dev Mode
        super().draw(screen)

    def enter(self):
        # Relancer le timer seulement s'il n'est pas déjà en cours
        # (le pause_menu gère le redémarrage lui-même)
        if not self.game.timer.running:
            self.game.timer.start()

    def exit(self):
        # Mettre le timer en pause (ne pas réinitialiser, car on peut aller en pause)
        if self.game.timer.running:
            self.game.timer.pause()

    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            # Réinitialiser les inputs du joueur pour éviter les touches bloquées
            self.player.pressed_keys.clear()
            self.player.space_pressed = False
            self.game.change_scene("pause_menu")
            return
        self.player.handle_events(event)

    def update(self):
        # Mise à jour des plateformes mobiles
        for el in self.elements:
            if hasattr(el, 'update') and callable(el.update):
                el.update()

        self.player.update(
            solid_rects=self.solid_rects,
            ladder_rects=self.ladder_rects,
            ground_rect=None,
            top_platforms=self.top_platforms,
            bricks_below_ids=self.bricks_below_ids
        )

        # Sauvegarder la position toutes les 1 secondes SI le joueur est au sol
        temps_actuel = time.time()
        if temps_actuel - self.last_position_save_time >= 1 and self.player.on_ground:  # 2 secondes ET au sol
            self.last_ground_position = (self.player.rect.centerx, self.player.rect.centery)
            self.last_position_save_time = temps_actuel

        # Détection : joueur frappe le bas d'un LuckyCrousty
        for el in self.elements:
            if isinstance(el, LuckyCrousty) and not el.activated:
                horiz = (self.player.rect.left < el.rect.right and self.player.rect.right > el.rect.left)
                vert = (self.player.old_top > el.rect.bottom and self.player.rect.top <= el.rect.bottom)
                if horiz and vert:
                    el.activated = True
                    
        # Invincibilité lors des 3 secondes après la collision
        while not (time.time() < self.time_collide_enemies + 3) and self.isEnemyCollision:
            self.isEnemyCollision = False
            self.time_collide_enemies = 0
            self.time_blinking = 0

        # Mise à jour des ennemis et collisions
        for i in range(len(self.enemies) - 1, -1, -1):
            enemy = self.enemies[i]

            if isinstance(enemy, Bin):
                enemy.update(self.player, self.solid_rects)
            else:
                enemy.update(self.solid_rects)

            # Collisions projectile -> joueur
            if hasattr(enemy, "projectiles"):
                for p_i in range(len(enemy.projectiles) - 1, -1, -1):
                    projectile = enemy.projectiles[p_i]
                    if self.player.rect.colliderect(projectile.rect) and not self.isEnemyCollision:
                        self.isEnemyCollision = True
                        self.player.add_hearts(-1)
                        self.time_collide_enemies = time.time()
                        enemy.projectiles.pop(p_i)

            if self.player.rect.colliderect(enemy.rect) and not self.isEnemyCollision:
                if self.player.rect.bottom >= enemy.rect.top and self.player.old_bottom <= enemy.rect.top:
                    self.enemies.pop(i)
                    self.player.bounce()
                else:
                    self.isEnemyCollision = True
                    self.player.add_hearts(-1)
                    self.enemies_collided.append(enemy)
                    self.enemies.pop(i)
                    self.time_collide_enemies = time.time()

        self.player.set_old_bottom()

        # Limites du niveau
        if self.player.rect.right > self.level_width:
            self.player.rect.right = self.level_width

        # Caméra (MISE À JOUR AVANT LA DÉTECTION DE CHUTE)
        self.camera_offset_x = max(
            0,
            min(
                self.player.rect.centerx - (self.game.screen_width / 2),
                self.level_width - self.game.screen_width
            )
        )
        self.camera_offset_y = max(
            0,
            min(
                self.player.rect.centery - (self.game.screen_height / 2),
                self.level_height - self.game.screen_height
            )
        )

        # Détection de chute dans le vide
        if self.chute_vide() and not self.isEnemyCollision:
            self.player.add_hearts(-1)

            # Activer l'invincibilité
            self.isEnemyCollision = True
            self.time_collide_enemies = time.time()

            # Téléporter immédiatement à la dernière position au sol
            pos_x, pos_y = self.derniere_position()
            self.player.rect.centerx = pos_x
            self.player.rect.centery = pos_y

            # Vérifier game over
            #if self.player.get_hearts() <= 0:
               # self.game.change_scene("game_over")

        # Fin du niveau : le joueur atteint le bord droit
        if self.player.rect.right >= self.level_width:
            if self.game.timer.running:
                self.game.timer.pause()

    def derniere_position(self):
        return self.last_ground_position

    def chute_vide(self):
        limite_chute = self.camera_offset_y + self.game.screen_height + 100  # +100 pixels de marge
        return self.player.rect.top > limite_chute


