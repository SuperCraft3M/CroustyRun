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

# Fonction déplacée/augmentée au niveau module pour être importable et utilisée depuis les scènes
def afficher_temps(screen, timer_obj, police, taille_screen, show=1):
    """
    Affiche le temps accumulé fourni par timer_obj (instance de timer) :
    - format affiché : mm:ss:cc (centièmes) pour limiter le "saut" visuel des millisecondes
    - position : à gauche du texte DEVMODE si isDevMode est actif, sinon ancré à droite
    - arrière-plan : rectangle semi-transparent pour lisibilité
    - police : utilise une police monospacée stylée (Consolas) basée sur la taille de la police fournie
    """
    if show != 1 or timer_obj is None:
        return

    # Récupère le temps et convertit : minutes, secondes, centièmes (2 chiffres)
    temps_ms = timer_obj.time_now()
    total_sec = temps_ms // 1000
    secs = total_sec % 60
    mins = total_sec // 60
    centis = (temps_ms % 1000) // 10  # centièmes pour stabilité visuelle

    # Crée / choisit une police monospacée stylée basée sur la taille de la police fournie
    try:
        base_size = max(18, int(police.get_height())) if police is not None else 24
    except Exception:
        base_size = 24
    mono = pygame.font.SysFont("consolas", base_size, bold=True)

    # Texte du timer
    timer_str = f"{mins:02d}:{secs:02d}:{centis:02d}"
    timer_text = mono.render(timer_str, True, (255, 255, 255))

    padding_x = 10
    padding_y = 6
    rect_w = timer_text.get_width() + padding_x * 2
    rect_h = timer_text.get_height() + padding_y * 2

    # Calculer position à gauche du DEVMODE si présent
    from src.config import isDevMode
    dev_w = 0
    dev_margin = 0
    if isDevMode and police is not None:
        try:
            dev_w, _ = police.size("DEVMODE")
            dev_margin = 10
        except Exception:
            dev_w = 0
            dev_margin = 0

    x = int(taille_screen - 20 - (dev_w + dev_margin) - rect_w) if (dev_w + dev_margin) > 0 else int(taille_screen - 20 - rect_w)
    y = 12

    # Dessiner un fond semi-transparent derrière le timer (surface avec alpha)
    s = pygame.Surface((rect_w, rect_h), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))  # noir semi-transparent
    screen.blit(s, (x, y))

    # Dessiner le texte du timer centré verticalement dans la zone
    text_x = x + padding_x
    text_y = y + padding_y
    screen.blit(timer_text, (text_x, text_y))
