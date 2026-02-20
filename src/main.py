import pygame
from scenes.menus.main_menu import MainMenu
from scenes.cutscenes.intro import IntroCutscene
from scenes.menus.pause_menu import PauseMenu
from scenes.levels.level1 import Level1

class Game:
    def __init__(self):
        pygame.init()
        self.screen_width = 1280
        self.screen_height = 720
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("CroustyRun")
        self.clock = pygame.time.Clock()
        self.current_scene = None
        self.scenes = {
            "main_menu": MainMenu(self),
            "intro_cutscene": IntroCutscene(self),
            "level1": Level1(self),
            "pause_menu": PauseMenu(self)
        }
        self.current_scene_name = ""
        self.change_scene("main_menu")

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                self.current_scene.handle_events(event)

            self.current_scene.update()
            self.current_scene.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(60)

    def change_scene(self, scene_name):
        if self.current_scene:
            self.current_scene.exit()
        self.current_scene_name = scene_name
        self.current_scene = self.scenes[scene_name]
        self.current_scene.enter()

if __name__ == "__main__":
    game = Game()
    game.run()
