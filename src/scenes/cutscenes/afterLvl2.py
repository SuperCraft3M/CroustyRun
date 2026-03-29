import pygame
import os
from src.scenes.scene import Scene
from src.components.textbox import TextBox


class AfterLvl2Cutscene(Scene):
    def __init__(self, game):
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets")
        super().__init__(game)
        self.textbox = TextBox(game)
        screen_height = pygame.display.get_surface().get_height()

        self.backgroundImg = pygame.image.load(
            os.path.join(os.path.dirname(__file__), base_path, "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(
            os.path.join(os.path.dirname(__file__), base_path, "backgrounds",
                         "ground.png")).convert_alpha()

        self.playerImg = [
            pygame.image.load(os.path.join(base_path, "elements", "player1.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "elements", "player2.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "elements", "player3.png")).convert_alpha()
        ]
        # Images flippées pour aller vers la gauche
        self.playerImgFlipped = [
            pygame.transform.flip(img, True, False) for img in self.playerImg
        ]

        self.jefeImg = [
            pygame.image.load(os.path.join(base_path, "elements", "jefe_side.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "elements", "jefe_thinking.png")).convert_alpha()
        ]

        # Position des éléments de fond
        self.background_rect = self.backgroundImg.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Position des personnages
        self.player_rect = self.playerImg[0].get_rect(bottomleft=(-200, self.ground_rect.top))
        self.jefe_rect = self.jefeImg[0].get_rect(bottomleft=(-100, self.ground_rect.top))

        # Animation du joueur
        self.player_animation_index = 0
        self.player_animation_timer = 0
        self.player_animation_delay = 8
        self.player_direction = 1  # 1 = droite, -1 = gauche

        # Animation du jefe
        self.jefe_animation_index = 0

        # Format: (message, position, timer_en_secondes, action_func)
        # action_func est une fonction qui retourne True quand elle est terminée
        # Elle est appelée à chaque frame tant qu’elle retourne False
        self.messages = [
            ("Tu as fait un travail incroyable !", "bottom_center", 3, None),
            ("Les oiseaux reviennent.", "bottom_center", 3, None),
            ("Les habitants recommencent à sourire.", "bottom_center", 3, None),
            ("Mais regarde là-bas...", "bottom_center", 3, lambda: self.move_jefe_to(200, 3)),
            ("Le coeur du problème est juste devant nous.", "bottom_center", 4, lambda: self.move_player_to(100, 3)),

            ("Oh non !", "top_right", 3, lambda: self.set_jefe_animation(1)),
            ("C’est la Grande Usine de Beurk !", "top_right", 3, None),
            ("C’est elle qui fabrique ce brouillard.", "top_right", 3, None),
            ("Ce brouillard pique les yeux.", "top_right", 3, None),
            ("Si on ne l'arrête pas, la pollution reviendra partout.", "top_right", 4, None),
            ("Même dans ma cuisine !", "top_right", 3, None),

            ("Elle a l'air géante...", "top_left", 3, None),
            ("Et ça glisse avec cette huile noire !", "top_left", 3, None),

            ("Ne tremble pas !", "top_right", 3, None),
            ("Tu es mon meilleur employé.", "top_right", 3, None),
            ("Tu as nettoyé le parc et la rivière.", "top_right", 4, None),
            ("Tu es devenu un vrai pro du recyclage.", "top_right", 4, None),

            ("Il faut que je fasse briller cette usine !", "top_left", 4, None),

            ("Fais attention aux robots-poubelles.", "top_right", 3, None),
            ("Évite les flaques de boue.", "top_right", 3, None),
            ("Si tu réussis, je te promets une grande fête !", "top_right", 4, None),

            ("C'est ta dernière mission.", "bottom_center", 3, None),
            ("Le sort de la ville est entre tes mains.", "bottom_center", 4, None),
            ("Bonne chance, héros !", "bottom_center", 4, lambda: self.move_player_to(1400, 4))
        ]
        self.current_message_index = 0

        # Action en cours
        self.current_action = None

        self._init_timer()

    def _init_timer(self):
        """Initialise le timer pour le message actuel"""
        if self.current_message_index < len(self.messages):
            timer_seconds = self.messages[self.current_message_index][2]
            self.timer = timer_seconds * 60  # Convertir en frames (60 FPS)
            # Initialiser l’action si présente
            if len(self.messages[self.current_message_index]) > 3:
                self.current_action = self.messages[self.current_message_index][3]
            else:
                self.current_action = None
        else:
            self.timer = 0
            self.current_action = None

    def handle_events(self, event):
        super().handle_events(event)
        # Passer au message suivant avec un clic de souris (seulement si pas d’action en cours)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if not self.current_action:
                self.next_message()

    def update(self):
        # Exécuter l’action en cours
        action_complete = True
        if self.current_action:
            result = self.current_action()
            action_complete = result if result is not None else True

        self.timer -= 1
        # Passer au message suivant si le timer est écoulé ET l’action est terminée
        if self.timer <= 0 and action_complete:
            self.next_message()

    # ============================================================
    # FONCTIONS D’ACTION UTILITAIRES
    # ============================================================

    def move_player_to(self, target_x, speed=3):
        """Fait marcher le joueur vers une position. Retourne True quand terminé."""
        if self.player_rect.x < target_x:
            self.player_direction = 1
            self.player_rect.x += speed
            if self.player_rect.x >= target_x:
                self.player_rect.x = target_x
                return True
        elif self.player_rect.x > target_x:
            self.player_direction = -1
            self.player_rect.x -= speed
            if self.player_rect.x <= target_x:
                self.player_rect.x = target_x
                return True
        else:
            return True

        # Animer le joueur
        self._animate_player()
        return False

    def move_jefe_to(self, target_x, speed=3):
        """Fait marcher le jefe vers une position. Retourne True quand terminé."""
        if self.jefe_rect.x < target_x:
            self.jefe_rect.x += speed
            if self.jefe_rect.x >= target_x:
                self.jefe_rect.x = target_x
                return True
        elif self.jefe_rect.x > target_x:
            self.jefe_rect.x -= speed
            if self.jefe_rect.x <= target_x:
                self.jefe_rect.x = target_x
                return True
        return self.jefe_rect.x == target_x

    # NON UTILISE
    def set_player_animation(self, index):
        """Change l’index d’animation du joueur."""
        self.player_animation_index = index
        return True

    def set_jefe_animation(self, index):
        """Change l’index d’animation du jefe."""
        self.jefe_animation_index = index
        return True

    def _animate_player(self):
        """Met à jour l’animation du joueur."""
        self.player_animation_timer += 1
        if self.player_animation_timer >= self.player_animation_delay:
            self.player_animation_timer = 0
            self.player_animation_index = (self.player_animation_index + 1) % 3

    # ============================================================

    def next_message(self):
        self.current_message_index += 1
        if self.current_message_index >= len(self.messages):
            self.game.change_scene("level3")
        else:
            self._init_timer()

    def draw(self, screen):
        screen.blit(self.backgroundImg, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        # Dessiner le joueur avec l’animation
        if self.player_direction == 1:
            player_img = self.playerImg[self.player_animation_index]
        else:
            player_img = self.playerImgFlipped[self.player_animation_index]
        screen.blit(player_img, self.player_rect)

        # Dessiner le jefe
        screen.blit(self.jefeImg[self.jefe_animation_index], self.jefe_rect)

        if self.current_message_index < len(self.messages):
            text, position, _, *rest = self.messages[self.current_message_index]
            # Si le texte est vide ou None, ne rien afficher (pause).
            if text:
                # Déterminer le rect du personnage selon la position
                if position == "top_left":
                    character_rect = self.player_rect
                elif position == "top_right":
                    character_rect = self.jefe_rect
                else:
                    character_rect = None
                self.textbox.draw(screen, text, position, character_rect)

        super().draw(screen)
