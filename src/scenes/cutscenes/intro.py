import pygame
from src.scenes.scene import Scene
from src.components.textbox import TextBox

class IntroCutscene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.textbox = TextBox(game)
        self.messages = [
            ("Bienvenue à Zigo-Town !", "bottom_center"),
            ("Autrefois, l'air sentait bon la frite et le soleil brillait.", "bottom_center"),
            ("Mais aujourd'hui...", "bottom_center"),
            ("Beurk ! La pollution a tout recouvert.", "bottom_center"),
            ("Regarde-moi ça, petit employé...", "top_right"),
            ("Mes fourneaux sont couverts de suie et mes frites ont un goût de vieux pneu !", "top_right"),
            ("Je ne peux plus cuisiner dans ce pétrin !", "top_right"),
            ("Ne t'en fais pas Chef !", "top_left"),
            ("Je vais mettre mes baskets et nettoyer tout ça.", "top_left"),
            ("C’est vrai ?", "top_right"),
            ("Il faut que tu élimines toutes les ordures de la ville...", "top_right"),
            ("...le vent soufflera et chassera ce vilain nuage gris !", "top_right"),
            ("C'est le moment ! Saute, cours et attrape tous les déchets.", "bottom_center"),
            ("En route pour le premier niveau !", "bottom_center")
        ]
        self.current_message_index = 0
        self.timer = 4 * 60 # 4 secondes par message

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
        # TODO : Mettre un fond correct
        screen.fill((50, 50, 50)) # Un fond un peu plus clair pour voir la boîte

        if self.current_message_index < len(self.messages):
            text, position = self.messages[self.current_message_index]
            self.textbox.draw(screen, text, position)

        super().draw(screen)

