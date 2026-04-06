import os
import pygame
import sys


def resource_path(relative_path):
    """
    Gestion des chemins pour PyCharm et pour le .EXE compilé.

    Args:
        relative_path: Chemin relatif depuis la racine du projet (ex: "assets/logo.png")

    Returns:
        Chemin absolu vers la ressource
    """
    if hasattr(sys, '_MEIPASS'):
        # Chemin quand on est dans l'EXE (Nuitka/PyInstaller)
        base_path = sys._MEIPASS
    else:
        # Chemin quand on est dans PyCharm
        # On remonte de deux niveaux (src/utils -> racine projet)
        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

    return os.path.join(base_path, relative_path)


def quit_game():
    """Ferme proprement le jeu et le système."""
    # TODO : Ajouter une logique de sauvegarde de données avant de quitter
    pygame.quit()
    sys.exit()

# Cache pour le texte DEVMODE (surface pré-rendue)
_dev_mode_cache = {"font_id": None, "surface": None, "rect": None}

def draw_dev_mode_button(screen, font):
    from src.config import isDevMode
    if isDevMode:
        font_id = id(font)
        if _dev_mode_cache["font_id"] != font_id:
            _dev_mode_cache["font_id"] = font_id
            _dev_mode_cache["surface"] = font.render("DEVMODE", True, (255, 0, 0))
            _dev_mode_cache["rect"] = _dev_mode_cache["surface"].get_rect(topright=(screen.get_width() - 10, 10))
        screen.blit(_dev_mode_cache["surface"], _dev_mode_cache["rect"])
        return _dev_mode_cache["rect"]
    return None

# Cache pour show_time (police mono + surface de texte pré-rendue)
_show_time_cache = {"font": None, "base_size": None, "last_str": None, "surface": None,
                    "bg_surface": None, "rect_w": None, "rect_h": None}

# Fonction déplacée/augmentée au niveau module pour être importable et utilisée depuis les scènes
def show_time(screen, timer_obj, police, show=1):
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
    cents = (temps_ms % 1000) // 10  # centièmes pour stabilité visuelle

    # Crée / réutilise la police monospacée (une seule fois)
    try:
        base_size = max(18, int(police.get_height())) if police is not None else 24
    except Exception:
        base_size = 24

    if _show_time_cache["base_size"] != base_size:
        _show_time_cache["base_size"] = base_size
        _show_time_cache["font"] = pygame.font.SysFont("consolas", base_size, bold=True)
        _show_time_cache["last_str"] = None  # Forcer le re-render

    mono = _show_time_cache["font"]

    # Texte du timer — ne re-render que si le texte a changé
    timer_str = f"{mins:02d}:{secs:02d}:{cents:02d}"
    if _show_time_cache["last_str"] != timer_str:
        _show_time_cache["last_str"] = timer_str
        _show_time_cache["surface"] = mono.render(timer_str, True, (255, 255, 255))

        padding_x = 10
        padding_y = 6
        rect_w = _show_time_cache["surface"].get_width() + padding_x * 2
        rect_h = _show_time_cache["surface"].get_height() + padding_y * 2
        _show_time_cache["rect_w"] = rect_w
        _show_time_cache["rect_h"] = rect_h

        # Pré-calculer le fond semi-transparent
        s = pygame.Surface((rect_w, rect_h), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))
        _show_time_cache["bg_surface"] = s

    timer_text = _show_time_cache["surface"]
    rect_w = _show_time_cache["rect_w"]
    padding_x = 10
    padding_y = 6

    # Position : haut droite, ou sous le bouton DEVMODE (aussi à droite) si actif
    from src.config import isDevMode
    x = screen.get_width() - rect_w - 10
    y = 10
    if isDevMode and police is not None:
        try:
            dev_h = police.get_height()
            y = 10 + dev_h + 8  # juste en dessous du texte DEVMODE
        except Exception:
            pass

    # Dessiner le fond semi-transparent derrière le timer
    screen.blit(_show_time_cache["bg_surface"], (x, y))

    # Dessiner le texte du timer centré verticalement dans la zone
    text_x = x + padding_x
    text_y = y + padding_y
    screen.blit(timer_text, (text_x, text_y))


class Timer :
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



















