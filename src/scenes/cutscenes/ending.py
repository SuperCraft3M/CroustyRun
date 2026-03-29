import pygame
import os
from src.scenes.cutscenes.base_cutscene import BaseCutscene


class EndingCutscene(BaseCutscene):
    def get_jefe_images(self):
        return [
            pygame.image.load(os.path.join(self.base_path, "elements", "jefe_boss.png")).convert_alpha(),
            pygame.image.load(os.path.join(self.base_path, "elements", "jefe_happy.png")).convert_alpha()
        ]

    def get_player_start_pos(self):
        return (-200, 0)

    def get_jefe_start_pos(self):
        return (1000, 0)

    def get_next_scene(self):
        return "end_game"

    def get_messages(self):
        return [
            ("Incroyable !", "bottom_center", 2, None),
            ("La ville est redevenue un paradis.", "bottom_center", 3, None),
            ("Le ciel est bleu comme un Schtroumpf !", "bottom_center", 3, None),
            (None, None, 1, lambda: self.move_player_to(100, 3)),

            ("Tu as réussi !", "top_right", 2, lambda: self.set_jefe_animation(1)),
            ("Tu es le meilleur employé du monde !", "top_right", 3, None),
            ("Non... tu es le Héros de la Planète !", "top_right", 3, None),

            ("Tout le monde doit aider à garder une ville propre.", "top_left", 3, lambda: self.set_jefe_animation(0)),
            ("C'est beaucoup plus joli !", "top_left", 3, None),

            ("Pour fêter ça...", "top_right", 2, None),
            ("...Crousty gratuit pour tout le monde !", "top_right", 4, lambda: self.set_jefe_animation(1)),
            ("À table !", "top_right", 2, lambda: self.set_jefe_animation(0)),

            ("Grâce à toi, Zigo-Town...", "bottom_center", 3, None),
            ("...est redevenue Crousty-Ville !", "bottom_center", 3, None),
            ("Mission accomplie !", "bottom_center", 4, None)
        ]

    def set_jefe_animation(self, index):
        """Override: le jefe happy est plus grand, donc on ajuste la position Y."""
        if self.jefe_animation_index == index:
            return True

        # Ajuster la position Y quand on change d'animation
        # (jefe_happy est plus grand que jefe_boss)
        if index == 1:
            self.jefe_rect.y -= 100
        else:
            self.jefe_rect.y += 100

        self.jefe_animation_index = index
        return True
