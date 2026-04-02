import os
import pygame
from src.scenes.scene import Scene

class GameOverMenu(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.title_font = pygame.font.Font(None, 120)
        self.subtitle_font = pygame.font.Font(None, 45)
        self.screenshot = None

        self.overlay = pygame.Surface((self.game.screen_width, self.game.screen_height))
        self.overlay.fill((0, 0, 0))
        self.overlay.set_alpha(180)

        base_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements")
        self.resume_button_img = pygame.image.load(os.path.join(base_path, "button_resume.png")).convert_alpha()
        self.leave_button_img = pygame.image.load(os.path.join(base_path, "button_leave.png")).convert_alpha()

        center_x = self.game.screen_width / 2
        center_y = self.game.screen_height / 2 + 50
        self.resume_button_rect = self.resume_button_img.get_rect(midbottom=(center_x, center_y))
        self.leave_button_rect = self.leave_button_img.get_rect(midtop=(center_x, center_y + 15))

        self.title_text = self.title_font.render("You got Croustied", True, (255, 50, 50)) # Indicatif d'où je dois changer la couleur
        self.title_rect = self.title_text.get_rect(centerx=center_x, bottom=center_y - 160)
        self.subtitle_text = self.subtitle_font.render("Vous avez échoué à dépolluer Zigo-Town", True, (200, 200, 200))
        self.subtitle_rect = self.subtitle_text.get_rect(centerx=center_x, bottom=center_y - 120)

    def enter(self):
        if self.game.timer.running:
            self.game.timer.pause()

        screenshot = self.game.screen.copy()
        small = pygame.transform.scale(screenshot, (self.game.screen_width // 6, self.game.screen_height // 6))
        self.screenshot = pygame.transform.smoothscale(small, (self.game.screen_width, self.game.screen_height))

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.resume_button_rect.collidepoint(event.pos):
                self._restart_game()
            elif self.leave_button_rect.collidepoint(event.pos):
                self._go_to_main_menu()

    def update(self):
        pass

    def _restart_game(self):
        self.game.timer.running = False

        level_name = self.game.previous_scene_name
        if level_name in self.game.scenes:
            self.game.scenes[level_name] = self.game.scenes[level_name].__class__(self.game)
        else:
            level_name = "level1"
            self.game.scenes[level_name] = self.game.scenes[level_name].__class__(self.game)

        self.game.change_scene(level_name)

    def _go_to_main_menu(self):
        from src.scenes.menus.main_menu import MainMenu
        self.game.timer.accumulated_time = 0
        self.game.timer.running = False

        self.game.scenes["main_menu"] = MainMenu(self.game)
        self.game.change_scene("main_menu")

    def draw(self, screen):
        if self.screenshot:
            screen.blit(self.screenshot, (0, 0))
        else:
            screen.fill((0, 0, 0))

        screen.blit(self.overlay, (0, 0))
        screen.blit(self.title_text, self.title_rect)
        screen.blit(self.subtitle_text, self.subtitle_rect)
        screen.blit(self.resume_button_img, self.resume_button_rect)
        screen.blit(self.leave_button_img, self.leave_button_rect)