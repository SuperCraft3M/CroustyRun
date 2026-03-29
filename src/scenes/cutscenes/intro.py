import pygame
import os
from src.scenes.cutscenes.base_cutscene import BaseCutscene


class IntroCutscene(BaseCutscene):
    def get_jefe_images(self):
        return [
            pygame.image.load(os.path.join(self.base_path, "elements", "jefe_intro_crying.png")).convert_alpha(),
            pygame.image.load(os.path.join(self.base_path, "elements", "jefe_intro_sit.png")).convert_alpha()
        ]

    def get_player_start_pos(self):
        return (-100, 0)

    def get_jefe_start_pos(self):
        return (1000, 0)

    def get_next_scene(self):
        return "level1"

    def get_messages(self):
        return [
            ("Bienvenue à Zigo-Town !", "bottom_center", 3, lambda: self.move_player_to(100, 3)),
            ("Autrefois, l'air sentait bon la frite et le soleil brillait.", "bottom_center", 4, None),
            ("Mais aujourd'hui...", "bottom_center", 2, None),
            ("Beurk ! La pollution a tout recouvert.", "bottom_center", 3, None),
            (None, None, 2, None),
            ("Regarde-moi ça, petit employé...", "top_right", 3, None),
            ("Mes fourneaux sont couverts de saleté et mes frites ont un goût de poisson !", "top_right", 5, None),
            ("Je ne peux plus cuisiner dans cette déchetterie !", "top_right", 4, None),
            (None, None, 2, lambda: self.move_player_to(900, 5)),
            ("Ne t'en fais pas, Chef !", "top_left", 3, None),
            ("Je vais mettre mes chaussures et nettoyer tout ça.", "top_left", 4, None),
            ("C'est vrai ?!?", "top_right", 2, lambda: self.set_jefe_animation(1)),
            (None, None, 2, None),
            ("Dans ce cas, il faut que tu élimines toutes les ordures de la ville...", "top_right", 5, None),
            ("...comme ça, le vent soufflera et chassera ce vilain nuage de saleté !", "top_right", 4, None),
            ("C'est le moment ! Saute, cours et attrape tous les déchets.", "bottom_center", 4, None),
            ("En route pour le premier niveau !", "bottom_center", 3, lambda: self.move_player_to(1400, 3))
        ]
