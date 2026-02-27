import os
import pygame
from src.scenes.scene import Scene
from src.config import *

class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        # Paramètres de positionnement par défaut
        screen_height = pygame.display.get_surface().get_height()

        # Charger les éléments de fond
        self.background_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "ground.png")).convert_alpha()

        # Chargement de l'image du personnage
        self.character_img1 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "player1.png")).convert_alpha()
        self.character_img2 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "player2.png")).convert_alpha()
        self.character_img3 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "player3.png")).convert_alpha()

        # Chargement des éléments de gameplay
        self.ladder_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "ladder.png")).convert_alpha()
        self.obstacle_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "block_unbreakable.png")).convert_alpha()
        self.brick_img1 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "brickV1.png")).convert_alpha()
        self.brick_img2 = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "brickV1.png")).convert_alpha()
        self.luckyCrousty = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "luckyCrousty.png")).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Placer le personnage au sol, à gauche de l'écran
        self.character_rect = self.character_img1.get_rect(bottomleft=(50, self.ground_rect.top))

        # Placer les éléments de gameplay
        self.ladder_rect = self.ladder_img.get_rect(bottomleft=(300, self.ground_rect.top))
        self.ladder_rect2 = self.ladder_img.get_rect(bottomleft=(300, self.ground_rect.top - 50))
        self.ladder_rect3 = self.ladder_img.get_rect(bottomleft=(300, self.ground_rect.top - 100))
        self.obstacle_rect = self.obstacle_img.get_rect(bottomleft=(500, self.ground_rect.top))
        self.brick_rect1 = self.brick_img1.get_rect(bottomleft=(700, self.ground_rect.top - 100))  # Placé en hauteur
        self.brick_rect2 = self.brick_img2.get_rect(bottomleft=(900, self.ground_rect.top - 150))  # Placé en hauteur
        self.luckyCrousty_rect = self.luckyCrousty.get_rect(bottomleft=(1100, self.ground_rect.top - 200))  # Placé en hauteur

        # Créer une plateforme solide au sommet de la plus haute échelle
        self.top_ladder_platform = pygame.Rect(self.ladder_rect3.left, self.ladder_rect3.top, self.ladder_rect3.width, 5)

        # Liste des obstacles solides
        self.solid_obstacles = [self.obstacle_rect, self.brick_rect1, self.brick_rect2, self.luckyCrousty_rect, self.top_ladder_platform]
        # Liste des échelles
        self.ladders = [self.ladder_rect, self.ladder_rect2, self.ladder_rect3]

        # Après le chargement de tous les éléments, on peut initialiser l'animation du personnage
        self.animation_index = 0
        self.current_character_img = self.character_img1
        self.pressed_keys = []
        self.animation_timer = 0
        self.animation_delay = 8  # Mettre à jour l'animation toutes les 5 images
        self.last_direction = 1  # 1 pour droite, -1 pour gauche

        # Variables pour le saut
        self.is_jumping = False
        self.jump_velocity = 0
        self.gravity = GRAVITY
        self.jump_start_y = 0
        self.is_on_ground = False
        self.is_climbing = False


    def draw(self, screen):
        # Affiche les élements de fond
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        # Affiche les éléments de gameplay
        screen.blit(self.ladder_img, self.ladder_rect)
        screen.blit(self.ladder_img, self.ladder_rect2)
        screen.blit(self.ladder_img, self.ladder_rect3)
        screen.blit(self.obstacle_img, self.obstacle_rect)
        screen.blit(self.brick_img1, self.brick_rect1)
        screen.blit(self.brick_img2, self.brick_rect2)
        screen.blit(self.luckyCrousty, self.luckyCrousty_rect)

        # Affiche le personnage avec l'image actuelle
        screen.blit(self.current_character_img, self.character_rect)

        super().draw(screen)

    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_d, pygame.K_RIGHT, pygame.K_q, pygame.K_LEFT, pygame.K_z, pygame.K_UP, pygame.K_s, pygame.K_DOWN]:
                if event.key not in self.pressed_keys:
                    self.pressed_keys.append(event.key)
            if event.key in [pygame.K_SPACE]:
                if event.key not in self.pressed_keys:
                    self.pressed_keys.append(event.key)
        elif event.type == pygame.KEYUP:
            if event.key in self.pressed_keys:
                self.pressed_keys.remove(event.key)

    def update(self):
        # --- Gestion des échelles ---
        on_ladder = any(self.character_rect.colliderect(ladder) for ladder in self.ladders)
        climb_up = pygame.K_z in self.pressed_keys or pygame.K_UP in self.pressed_keys
        climb_down = pygame.K_s in self.pressed_keys or pygame.K_DOWN in self.pressed_keys

        # Pour descendre d'une plateforme d'échelle, on vérifie si le joueur est dessus et appuie vers le bas
        ground_check_rect = self.character_rect.copy()
        ground_check_rect.y += 1
        is_on_top_platform = ground_check_rect.colliderect(self.top_ladder_platform)

        # Activer/désactiver le mode escalade
        if (on_ladder or (is_on_top_platform and climb_down)) and (climb_up or climb_down):
            self.is_climbing = True
        elif not on_ladder:
            self.is_climbing = False

        # Si on est en mode escalade
        if self.is_climbing:
            self.is_jumping = False
            self.jump_velocity = 0
            if climb_up:
                self.character_rect.y -= 5
            elif climb_down:
                self.character_rect.y += 5
        else:
            # --- Physique et gravité (si on ne monte pas à une échelle) ---
            self.jump_velocity += self.gravity / 60
            self.character_rect.y += self.jump_velocity

            self.is_on_ground = False

            # Collisions verticales avec obstacles
            for obstacle in self.solid_obstacles:
                if self.character_rect.colliderect(obstacle):
                    if self.jump_velocity > 0:  # Le personnage tombe
                        self.character_rect.bottom = obstacle.top
                        self.is_jumping = False
                        self.jump_velocity = 0
                        self.is_on_ground = True
                    elif self.jump_velocity < 0:  # Le personnage monte
                        self.character_rect.top = obstacle.bottom
                        self.jump_velocity = 0

            # Collision avec le sol
            if self.character_rect.bottom >= self.ground_rect.top:
                self.character_rect.bottom = self.ground_rect.top
                self.is_jumping = False
                self.jump_velocity = 0
                self.is_on_ground = True

        # --- Entrées utilisateur (Mouvement et Saut) ---
        # Gérer le saut (on ne peut sauter que si on est sur une surface et pas sur une échelle)
        if pygame.K_SPACE in self.pressed_keys and self.is_on_ground and not self.is_climbing:
            self.jump()

        # Gérer le mouvement en se basant sur la dernière touche de direction enfoncée
        movement_key_pressed = False
        for key in reversed(self.pressed_keys):
            if key in [pygame.K_d, pygame.K_RIGHT]:
                self.move_character(1)
                movement_key_pressed = True
                break
            elif key in [pygame.K_q, pygame.K_LEFT]:
                self.move_character(-1)
                movement_key_pressed = True
                break

        if not movement_key_pressed:
            # SI ON VEUT QUE L'ANIMATION NE SE REST PAS A L'ARRET, ON COMMENCE CE BLOC ICI
            # Personnage à l'arrêt, on réinitialise l'animation à l'image de base
            self.animation_index = 0
            self.animation_timer = 0
            img = self.character_img1  # Image de base
            if self.last_direction == -1:
                self.current_character_img = pygame.transform.flip(img, True, False)
            else:
                self.current_character_img = img
            # ET ON DECOMMENTE LE SUIVANT
            # pass


    def move_character(self, direction):
        # direction: 1 = droite, -1 = gauche
        new_x = self.character_rect.x + 5 * direction
        new_rect = self.character_rect.copy()
        new_rect.x = new_x

        # Vérifier les collisions avec les obstacles solides
        for obstacle in self.solid_obstacles:
            if new_rect.colliderect(obstacle):
                # Si collision, ajuster la position du personnage pour qu'il soit juste à côté de l'obstacle
                if direction == 1:  # Se déplace vers la droite
                    self.character_rect.right = obstacle.left
                elif direction == -1:  # Se déplace vers la gauche
                    self.character_rect.left = obstacle.right
                return  # Arrêter le mouvement

        self.character_rect.x = new_x

        # Empêche le personnage de sortir de l'écran par la gauche
        if self.character_rect.left < 0:
            self.character_rect.left = 0

        self.last_direction = direction

        self.animation_timer += 1
        if self.animation_timer >= self.animation_delay:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 3
            img = [self.character_img1, self.character_img2, self.character_img3][self.animation_index]

            if direction == 1:
                self.current_character_img = img
            else:
                # Inverse l'image horizontalement pour la gauche
                self.current_character_img = pygame.transform.flip(img, True, False)


    def jump(self):
        if not self.is_climbing:
            self.is_jumping = True
            self.is_on_ground = False
            self.jump_velocity = -15  # Vélocité initiale du saut (vers le haut)
            self.jump_start_y = self.character_rect.y
