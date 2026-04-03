import os
from src.scenes.scene import Scene
from src.utils.functions import *


class PauseMenu(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.title_font = pygame.font.Font(None, 74)
        self.countdown_font = pygame.font.Font(None, 200)
        self.previous_scene = None
        self.screenshot = None
        self.isInPause = False

        # État du countdown : False = menu pause normal, True = countdown en cours
        self.counting_down = False
        self.countdown_start_ticks = 0
        self.countdown_duration = 3  # secondes
        self._last_countdown_number = None
        self._countdown_text = None
        self._countdown_rect = None


        # Overlay sombre pré-calculé une seule fois (jamais recalculé)
        self.overlay = pygame.Surface((self.game.screen_width, self.game.screen_height))
        self.overlay.fill((0, 0, 0))
        self.overlay.set_alpha(150)

        # Charger l'image des boutons (même style que le main menu)
        self.resume_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_resume.png")).convert_alpha()
        self.main_menu_button_img = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_main.png")).convert_alpha()
        self.pause_police = pygame.image.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "police_pause.png")).convert_alpha()

        # Positions des boutons (centrés verticalement)
        center_x = self.game.screen_width / 2
        center_y = self.game.screen_height / 2
        self.resume_button_rect = self.resume_button_img.get_rect(midbottom=(center_x, center_y - 10))
        self.main_menu_button_rect = self.main_menu_button_img.get_rect(midtop=(center_x, center_y + 10))

        # Titre "PAUSE"
        new_w = int(self.pause_police.get_width() * 1.5)
        new_h = int(self.pause_police.get_height() * 1.5)
        self.pause_police = pygame.transform.smoothscale(self.pause_police, (new_w, new_h))
        self.pause_rect = self.pause_police.get_rect(midtop=(center_x, self.resume_button_rect.top - 80))

    def enter(self):
        if self.isInPause:
            return

        self.previous_scene = self.game.previous_scene_name
        self.counting_down = False
        self.isInPause = True

        # Mettre le timer en pause
        if self.game.timer.running:
            self.game.timer.pause()

        # Capturer l'écran et appliquer un flou rapide
        screenshot = self.game.screen.copy()
        small = pygame.transform.scale(screenshot, (self.game.screen_width // 6, self.game.screen_height // 6))
        self.screenshot = pygame.transform.smoothscale(small, (self.game.screen_width, self.game.screen_height))

        # Son
        self.click_sound = pygame.mixer.Sound(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "sounds", "click.mp3"))

    def handle_events(self, event):
        # Pendant le countdown, ignorer tous les inputs
        if self.counting_down:
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._start_countdown()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.resume_button_rect.collidepoint(event.pos):
                self.click_sound.play()

                self._start_countdown()
            elif self.main_menu_button_rect.collidepoint(event.pos):
                self.click_sound.play()

                self._go_to_main_menu()

    def _start_countdown(self):
        """Lance le countdown 3-2-1 avant de reprendre le jeu."""
        self.counting_down = True
        self.countdown_start_ticks = pygame.time.get_ticks()

    def update(self):
        if not self.counting_down:
            return

        elapsed = (pygame.time.get_ticks() - self.countdown_start_ticks) / 1000.0
        if elapsed >= self.countdown_duration:
            self._resume()

    def _resume(self):
        """Reprendre le jeu : relance le timer et retourne à la scène précédente."""
        self.counting_down = False
        self.isInPause = False
        self.game.timer.start()
        self.game.change_scene(self.previous_scene)
        pygame.event.clear()

    def _go_to_main_menu(self):
        """Retourner au menu principal : réinitialise le timer et change de scène."""
        self.game.timer.accumulated_time = 0
        self.game.timer.running = False
        self.isInPause = False
        self.game.change_scene("main_menu")

    def draw(self, screen):
        # Fond : screenshot du jeu flou + overlay sombre
        if not self.isInPause:
            return

        if self.screenshot:
            screen.blit(self.screenshot, (0, 0))
        else:
            screen.fill((0, 0, 0))
        screen.blit(self.overlay, (0, 0))

        if self.counting_down:
            # Afficher le countdown 3, 2, 1 centré à l'écran
            elapsed = (pygame.time.get_ticks() - self.countdown_start_ticks) / 1000.0
            remaining = self.countdown_duration - elapsed
            number = max(1, int(remaining) + 1)  # 3, 2, 1

            # Ne re-render que si le chiffre a changé
            if number != self._last_countdown_number:
                self._last_countdown_number = number
                self._countdown_text = self.countdown_font.render(str(number), True, (255, 255, 255))
                self._countdown_rect = self._countdown_text.get_rect(center=(self.game.screen_width / 2, self.game.screen_height / 2))

            screen.blit(self._countdown_text, self._countdown_rect)
        else:
            # Menu pause normal : titre + boutons
            screen.blit(self.pause_police, self.pause_rect)
            screen.blit(self.resume_button_img, self.resume_button_rect)
            screen.blit(self.main_menu_button_img, self.main_menu_button_rect)

