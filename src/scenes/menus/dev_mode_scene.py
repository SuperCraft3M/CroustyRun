from src.config import isDevMode
from src.scenes.scene import Scene
from src.utils.functions import *

class DevModeScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)
        self.scenes_list = []

    def enter(self):
        if not isDevMode:
            self.game.change_scene("main_menu")
            return

        self.scenes_list = list(self.game.scenes.keys())
        for i, scene_name in enumerate(self.scenes_list):
            scene_text = self.font.render(scene_name, True, (255, 255, 255))
            scene_rect = scene_text.get_rect(topleft=(20, 20 + i * 40))
            setattr(self, f"{scene_name}_text", scene_text)
            setattr(self, f"{scene_name}_rect", scene_rect)

    def exit(self):
        for scene_name in self.scenes_list:
            if hasattr(self, f"{scene_name}_text"):
                delattr(self, f"{scene_name}_text")
            if hasattr(self, f"{scene_name}_rect"):
                delattr(self, f"{scene_name}_rect")

    def handle_events(self, event):
        if not isDevMode:
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            for scene in self.scenes_list:
                scene_rect = getattr(self, f"{scene}_rect")
                if scene_rect.collidepoint(event.pos):
                    self.game.change_scene(scene)
                    break

    def draw(self, screen):
        screen.fill((20, 20, 20))
        if isDevMode:
            for scene in self.scenes_list:
                if hasattr(self, f"{scene}_text") and hasattr(self, f"{scene}_rect"):
                    scene_text = getattr(self, f"{scene}_text")
                    scene_rect = getattr(self, f"{scene}_rect")
                    screen.blit(scene_text, scene_rect)
