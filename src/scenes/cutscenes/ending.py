import pygame
import os
from src.scenes.cutscenes.base_cutscene import BaseCutscene, _load_cutscene_image
from src.utils.json_parser import save
from src.scenes.menus.leaderboard import add_score_async


class EndingCutscene(BaseCutscene):
    def __init__(self, game):
        super().__init__(game)
        self.score_saved = False

        # Son de saut pour quand le jefe est happy
        sounds_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "sounds")
        self.jump_sound = pygame.mixer.Sound(os.path.join(sounds_path, "jump.mp3"))

    def get_jefe_images(self):
        # OPTIM: Utilise le cache d'images
        return [
            _load_cutscene_image(self.base_path, "elements", "jefe_boss.png"),
            _load_cutscene_image(self.base_path, "elements", "jefe_happy.png")
        ]

    def get_cloud_config(self):
        return {"count": 12, "states": ["clean"]}

    def get_background_image(self):
        return "background_clean.png"

    def get_city_image(self):
        return "clean.png"

    def get_ground_image(self):
        return "ground_1/clean/ground_mid_1.png"

    def get_player_start_pos(self):
        return -200, 0

    def get_jefe_start_pos(self):
        return 1000, 0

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
            ("Mission accomplie !", "bottom_center", 4, self.save_final_score)
        ]

    def set_jefe_animation(self, index):
        """Override: le jefe happy est plus grand, donc on ajuste la position Y."""
        if self.jefe_animation_index == index:
            return True

        if index == 1:
            self.jefe_rect.y -= 100
            # Jouer le son de saut quand le jefe devient happy
            self.jump_sound.play()
        else:
            self.jefe_rect.y += 100

        self.jefe_animation_index = index
        return True

    def save_final_score(self):
        """Sauvegarde le score du joueur dans le fichier JSON et dans la BDD"""
        if self.score_saved:
            return True
        self.score_saved = True

        temps_ms = self.game.timer.time_now()
        total_sec = temps_ms // 1000
        secs = total_sec % 60
        mins = total_sec // 60
        cents = (temps_ms % 1000) // 10
        timer_str = f"{mins:02d}:{secs:02d}:{cents:02d}"

        player_name = getattr(self.game, "player_name", "Joueur")

        self.game.scores[player_name] = timer_str
        save("scores.json", self.game.scores)

        temps_en_secondes = temps_ms / 1000.0
        add_score_async(player_name, temps_en_secondes)

        return True