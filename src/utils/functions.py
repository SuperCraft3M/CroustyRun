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
