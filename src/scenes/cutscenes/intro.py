import pygame
import os
from src.scenes.scene import Scene
from src.components.textbox import TextBox

class IntroCutscene(Scene):
    def __init__(self, game):
        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets")
        super().__init__(game)
        self.textbox = TextBox(game)
        screen_height = pygame.display.get_surface().get_height()

        # Format: (message, position, timer_en_secondes)
        self.messages = [
            ("Bienvenue à Zigo-Town !", "bottom_center", 3),
            ("Autrefois, l’air sentait bon la frite et le soleil brillait.", "bottom_center", 4),
            ("Mais aujourd’hui...", "bottom_center", 2),
            ("Beurk ! La pollution a tout recouvert.", "bottom_center", 3),
            (None, None, 2),
            ("Regarde-moi ça, petit employé...", "top_right", 3),
            ("Mes fourneaux sont couverts de saleté et mes frites ont un goût de poisson !", "top_right", 5),
            ("Je ne peux plus cuisiner dans cette déchetterie !", "top_right", 4),
            (None, None, 1.5),
            ("Ne t’en fais pas, Chef !", "top_left", 3),
            ("Je vais mettre mes chaussures et nettoyer tout ça.", "top_left", 4),
            ("C’est vrai ?!?", "top_right", 2),
            (None, None, 2),
            ("Dans ce cas, il faut que tu élimines toutes les ordures de la ville...", "top_right", 5),
            ("...comme ça, le vent soufflera et chassera ce vilain nuage de saleté !", "top_right", 4),
            ("C’est le moment ! Saute, cours et attrape tous les déchets.", "bottom_center", 4),
            ("En route pour le premier niveau !", "bottom_center", 3)
        ]
        self.current_message_index = 0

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

        self.jefeImg = [
            pygame.image.load(os.path.join(base_path, "elements", "jefe_intro_crying.png")).convert_alpha(),
            pygame.image.load(os.path.join(base_path, "elements", "jefe_intro_sit.png")).convert_alpha()
        ]

        # Position des éléments de fond
        self.background_rect = self.backgroundImg.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Position des personnages
        self.player0_rect = self.playerImg[0].get_rect(bottomleft=(100, self.ground_rect.top))
        self.jefe0_rect = self.jefeImg[0].get_rect(bottomleft=(1000, self.ground_rect.top))

        self._init_timer()

    def _init_timer(self):
        """Initialise le timer pour le message actuel"""
        if self.current_message_index < len(self.messages):
            timer_seconds = self.messages[self.current_message_index][2]
            self.timer = timer_seconds * 60  # Convertir en frames (60 FPS)
        else:
            self.timer = 0

    def handle_events(self, event):
        super().handle_events(event)
        # Passer au message suivant avec un clic de souris
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.next_message()

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.next_message()

    def next_message(self):
        self.current_message_index += 1
        if self.current_message_index >= len(self.messages):
            self.game.change_scene("level1")
        else:
            self._init_timer()

    def draw(self, screen):
        # TODO : Mettre un fond correct
        screen.blit(self.backgroundImg, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        screen.blit(self.playerImg[0], self.player0_rect)
        screen.blit(self.jefeImg[0], self.jefe0_rect)

        if self.current_message_index < len(self.messages):
            text, position, _ = self.messages[self.current_message_index]
            # Si le texte est vide ou None, ne rien afficher (pause).
            if text:
                # Déterminer le rect du personnage selon la position
                if position == "top_left":
                    character_rect = self.player0_rect
                elif position == "top_right":
                    character_rect = self.jefe0_rect
                else:
                    character_rect = None
                self.textbox.draw(screen, text, position, character_rect)

        super().draw(screen)
