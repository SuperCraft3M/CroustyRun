import pygame
import sys
import os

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
    def __init__(o, filename="timer.json"):
        o.start_time = 0
        o.accumulated_time = 0
        o.running = False
        o.filename = filename

    def start(o):
        if not o.running :
            o.start_time = pygame.time.get_ticks()
            o.running = True

    def pause(o):
        if o.running:
            o.accumulated_time += pygame.time.get_ticks() - o.start_time
            o.running = False

    def time_now(o):
        if o.running:
            return o.accumulated_time + (pygame.time.get_ticks() - o.start_time)
        return o.accumulated_time

    def afficher_temps(screen, timer, police, taille_screen, show=1):
        if show == 1:
            temps_ms = timer.time_now()
            temps_sec = temps_ms // 1000
            temps_min = temps_sec // 60
            timer_text = police.render(f"{temps_min} : {temps_sec} :{ temps_ms} ", True, (255, 255, 255))
            text_rect = timer_text.get_rect()
            text_rect.topright = (taille_screen - 20, 20)
            screen.blit(timer_text, text_rect)



















