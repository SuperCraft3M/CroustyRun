import pygame
import sys

def quit_game():
    """Ferme proprement le jeu et le système."""
    # TODO : Ajouter une logique de sauvegarde de données avant de quitter
    pygame.quit()
    sys.exit()

def draw_dev_mode_button(screen, font):
    from src.config import isDevMode
    if isDevMode:
        dev_mode_text = font.render("DEVMODE", True, (255, 0, 0))
        dev_mode_rect = dev_mode_text.get_rect(topright=(screen.get_width() - 10, 10))
        screen.blit(dev_mode_text, dev_mode_rect)
        return dev_mode_rect
    return None

class timer :
    def __init__(self, filename="timer.json"):
        self.start_time = 0
        self.accumulated_time = 0
        self.running = False
        self.filename = filename

    def start(self):
        if not self.running :
            self.start_time = pygame.time.get_ticks()
            self.running = True

    def pause(self):
        if self.running:
            self.accumulated_time += pygame.time.get_ticks() - self.start_time
            self.running = False

    def time_now(self):
        if self.running:
            return self.accumulated_time + (pygame.time.get_ticks() - self.start_time)
        return self.accumulated_time

    def afficher_temps(self, screen, timer, police, taille_screen, show=1):
        if show == 1:
            temps_ms = timer.time_now()
            temps_sec = temps_ms // 1000
            temps_min = temps_sec // 60
            timer_text = police.render(f"{temps_min} : {temps_sec} :{ temps_ms} ", True, (255, 255, 255))
            text_rect = timer_text.get_rect()
            text_rect.topright = (taille_screen - 20, 20)
            screen.blit(timer_text, text_rect)



















