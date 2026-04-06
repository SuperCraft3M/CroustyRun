import pygame
from src.scenes.cutscenes.base_cutscene import BaseCutscene, _load_cutscene_image


class AfterLvl1Cutscene(BaseCutscene):
    def __init__(self, game):
        super().__init__(game)

    def get_jefe_images(self):
        # OPTIM: Utilise le cache d'images
        return [
            pygame.transform.flip(
                _load_cutscene_image(self.base_path, "elements", "jefe_side.png"),
                True, False
            ),
            _load_cutscene_image(self.base_path, "elements", "jefe_thinking.png")
        ]

    def get_cloud_config(self):
        return {"count": 50, "states": [("polluted" if i % 2 == 0 else "midPolluted") for i in range(50)]}

    def get_background_image(self):
        return "background_midPolluted.png"

    def get_city_image(self):
        return "midPolluted.png"

    def get_ground_image(self):
        return "ground_1/midPolluted/ground_mid_1.png"

    def get_player_start_pos(self):
        return -100, 0

    def get_jefe_start_pos(self):
        return 1000, 0

    def get_next_scene(self):
        return "level2"

    def get_messages(self):
        return [
            (None, None, 3, lambda: self.move_player_to(100, 3)),
            ("Oh tu as réussi le premier niveau !", "top_right", 3, None),
            ("Bravo ! Grâce à ton courage, le quartier du parc respire à nouveau.", "bottom_center", 5, lambda: self.set_jefe_animation(1)),
            ("Incroyable !", "top_right", 2, None),
            ("Je peux enfin voir le bout de mon nez !", "top_right", 3.5, None),
            ("J'espère que tu n'es pas trop fatigué", "top_right", 3.5, None),
            ("Regardez Chef, les fleurs recommencent à pousser dehors !", "top_left", 4, None),
            (None, None, 2, None),
            ("C'est beau...", "top_right", 2, None),
            ("...mais attention !", "top_right", 2, None),
            ("Le quartier de la grande Usine est encore totalement bloqué par des montagnes de plastique.", "top_right", 5, None),
            (None, None, 2, None),
            ("La mission n'est pas finie.", "bottom_center", 3, None),
            ("Prépare-toi les plateformes sont glissantes là-bas !", "bottom_center", 5, lambda: self.move_player_to(1400, 3))
        ]
