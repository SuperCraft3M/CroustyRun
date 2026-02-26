import pygame
from src.scenes.scene import Scene
from src.components.textbox import TextBox

class IntroCutscene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.textbox = TextBox(game)
        self.messages = [
            ("Bienvenue dans CroustyRun !", "bottom_center"),
            ("Ceci est un dialogue à gauche.", "top_left"),
            ("Et un autre à droite.", "top_right"),
            ("Préparez-vous à courir !", "bottom_center")
        ]
        self.current_message_index = 0
        self.timer = 3 * 60 # 3 secondes par message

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
            self.timer = 3 * 60 # Réinitialiser le timer pour le prochain message

    def draw(self, screen):
        screen.fill((50, 50, 50)) # Un fond un peu plus clair pour voir la boîte
        if self.current_message_index < len(self.messages):
            text, position = self.messages[self.current_message_index]
            self.textbox.draw(screen, text, position)

        super().draw(screen)

