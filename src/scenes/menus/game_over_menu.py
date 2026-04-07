import pygame
from src.scenes.scene import Scene
from src.utils.functions import resource_path

class GameOverMenu(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.title_font = pygame.font.Font(None, 120)
        self.subtitle_font = pygame.font.Font(None, 45)
        self.screenshot = None

        self.overlay = pygame.Surface((self.game.screen_width, self.game.screen_height))
        self.overlay.fill((0, 0, 0))
        self.overlay.set_alpha(180)

        self.replay_button_img = pygame.image.load(resource_path("assets/elements/button_replay.png")).convert_alpha()
        self.main_button_img = pygame.image.load(resource_path("assets/elements/button_main.png")).convert_alpha()
        self.loose_police  = pygame.image.load(resource_path("assets/elements/police_loose.png")).convert_alpha()

        center_x = self.game.screen_width / 2
        center_y = self.game.screen_height / 2 + 50
        self.replay_button_rect = self.replay_button_img.get_rect(midbottom=(center_x, center_y))
        self.main_button_rect = self.main_button_img.get_rect(midtop=(center_x, center_y + 15))

        new_w = int(self.loose_police.get_width() * 2)
        new_h = int(self.loose_police.get_height() * 2)
        self.loose_police = pygame.transform.smoothscale(self.loose_police, (new_w, new_h))
        self.title_rect = self.loose_police.get_rect(centerx=center_x, bottom=center_y - 140)

        # Sons
        self.click_sound = pygame.mixer.Sound(resource_path("assets/sounds/click.mp3"))
        self.too_hard_sound = pygame.mixer.Sound(resource_path("assets/sounds/too_hard.mp3"))

    def enter(self):
        if self.game.timer.running:
            self.game.timer.pause()

        # Jouer le son "too hard" quand le joueur meurt
        self.too_hard_sound.play()

        screenshot = self.game.screen.copy()
        small = pygame.transform.scale(screenshot, (self.game.screen_width // 6, self.game.screen_height // 6))
        self.screenshot = pygame.transform.smoothscale(small, (self.game.screen_width, self.game.screen_height))

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.replay_button_rect.collidepoint(event.pos):
                self.click_sound.play()

                self._restart_game()
            elif self.main_button_rect.collidepoint(event.pos):
                self.click_sound.play()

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
        screen.blit(self.loose_police, self.title_rect)
        screen.blit(self.replay_button_img, self.replay_button_rect)
        screen.blit(self.main_button_img, self.main_button_rect)