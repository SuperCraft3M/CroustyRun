import ctypes  # Uniquement utile pour communiquer avec Windows pour l'icône de la barre des tâches
import cProfile
import pstats
from codecarbon import EmissionsTracker

from src.config import isDevMode
from src.scenes.cutscenes.afterLvl1 import AfterLvl1Cutscene
from src.scenes.cutscenes.afterLvl2 import AfterLvl2Cutscene
from src.scenes.cutscenes.ending import EndingCutscene
from src.scenes.menus.dev_mode_scene import DevModeScene
from src.scenes.menus.leaderboard import Leaderboard
from src.scenes.menus.main_menu import MainMenu
from src.scenes.cutscenes.intro import IntroCutscene
from src.scenes.menus.pause_menu import PauseMenu
from src.scenes.levels.level1 import Level1
from src.scenes.levels.level2 import Level2
from src.scenes.levels.level3 import Level3
from src.scenes.menus.game_over_menu import GameOverMenu
from src.scenes.menus.end_game import EndGame
from src.utils.functions import *
from src.utils.json_parser import *


class Game:
    def __init__(self):
        # BLOC UNIQUE POUR L'ICÔNE DE LA BARRE DES TÂCHES SUR WINDOWS
        if sys.platform == "win32":
            try:
                # On définit un identifiant unique pour ton jeu
                myappid = 'lesBoss.croustyrun.v1'
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
            except Exception:
                pass
        # ------------------------------------

        pygame.init()
        self.screen_width = 1280
        self.screen_height = 720
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("CroustyRun")

        # Chargement de l'icone dans la window en haut
        icon_path = resource_path("assets/elements/luckyCrousty.png")
        pygame.display.set_icon(pygame.image.load(icon_path).convert_alpha())

        self.clock = pygame.time.Clock()
        self.timer = Timer()
        self.current_scene = None
        self.scenes = {}  # On ajoute l'attribut avant de l'instancier pour éviter les erreurs de référence circulaire
        self.scenes = {
            # ATTENTION : Si c'est un niveau toujours écrire "level" dans son nom et si c'est une cutscene toujours écrire "cutscene" sinon ça risque de casser la boucle du jeu
            "devModeScene": DevModeScene(self),
            "main_menu": MainMenu(self),
            "leaderboard": Leaderboard(self),
            "intro_cutscene": IntroCutscene(self),
            "afterLvl1_cutscene": AfterLvl1Cutscene(self),
            "afterLvl2_cutscene": AfterLvl2Cutscene(self),
            "ending_cutscene": EndingCutscene(self),
            "end_game": EndGame(self),
            "level1": Level1(self),
            "level2": Level2(self),
            "level3": Level3(self),
            "pause_menu": PauseMenu(self),
            "game_over": GameOverMenu(self),
        }
        self.current_scene_name = ""
        self.previous_scene_name = ""
        self.change_scene("main_menu")

        self.scores = load(resource_path("scores.json"))

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return  # Utilisation de return pour permettre au profiler de finir proprement
                self.current_scene.handle_events(event)

            self.current_scene.update()
            self.current_scene.draw(self.screen)
            pygame.display.flip()
            # OPTIM: tick() standard (pas tick_busy_loop qui consomme trop de CPU)
            self.clock.tick(60)

    def change_scene(self, scene_name):
        if self.current_scene:
            self.current_scene.exit()
        self.previous_scene_name = self.current_scene_name
        self.current_scene_name = scene_name
        self.current_scene = self.scenes[scene_name]
        self.current_scene.enter()


if __name__ == "__main__":
    if isDevMode:
        profiler = cProfile.Profile()
        profiler.enable()

    if isDevMode:
        tracker = EmissionsTracker()
        tracker.start()
        try:
            game = Game()
            game.run()
        finally:
            tracker.stop()
    else:
        game = Game()
        game.run()

    if isDevMode:
        profiler.disable()
        stats = pstats.Stats(profiler).sort_stats('tottime')
        stats.print_stats(20)
