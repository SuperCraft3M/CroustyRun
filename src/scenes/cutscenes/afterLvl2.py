from src.scenes.cutscenes.base_cutscene import BaseCutscene, _load_cutscene_image


class AfterLvl2Cutscene(BaseCutscene):
    def __init__(self, game):
        super().__init__(game)

    def get_jefe_images(self):
        # OPTIM: Utilise le cache d'images
        return [
            _load_cutscene_image(self.base_path, "elements", "jefe_side.png"),
            _load_cutscene_image(self.base_path, "elements", "jefe_thinking.png")
        ]

    def get_cloud_config(self):
        return {"count": 30, "states": [("clean" if i % 2 == 0 else "midPolluted") for i in range(30)]}

    def get_background_image(self):
        return "background_midPolluted.png"

    def get_city_image(self):
        return "factory.png"

    def get_ground_image(self):
        return "ground_1/midPolluted/ground_mid_1.png"

    def get_player_start_pos(self):
        return -200, 0

    def get_jefe_start_pos(self):
        return -100, 0

    def get_next_scene(self):
        return "level3"

    def get_messages(self):
        return [
            ("Tu as fait un travail incroyable !", "bottom_center", 3, None),
            ("Les oiseaux reviennent.", "bottom_center", 3, None),
            ("Les habitants recommencent à sourire.", "bottom_center", 3, None),
            ("Mais regarde là-bas...", "bottom_center", 3, lambda: self.move_jefe_to(200, 3)),
            ("Le coeur du problème est juste devant nous.", "bottom_center", 4, lambda: self.move_player_to(100, 3)),

            ("Oh non !", "top_right", 3, lambda: self.set_jefe_animation(1)),
            ("C'est la Grande Usine de Beurk !", "top_right", 3, None),
            ("C'est elle qui fabrique ce brouillard.", "top_right", 3, None),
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
