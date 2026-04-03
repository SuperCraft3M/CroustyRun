"""
Level Builder - Outil graphique pour créer des niveaux pour CroustyRun
Permet de placer des éléments visuellement et génère automatiquement le code Python
"""

import pygame
import json
import os
from tkinter import Tk, filedialog, simpledialog, messagebox

# Configuration
GRID_SIZE = 50
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
LEVEL_VIEWPORT_WIDTH = 1280  # Zone de travail du niveau (720p)
LEVEL_VIEWPORT_HEIGHT = 720
CAMERA_SPEED = 10
ZOOM_LEVELS = [0.1, 0.15, 0.2, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0]

# Couleurs
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
PURPLE = (200, 100, 255)

# Types d'éléments disponibles
ELEMENT_TYPES = {
    "Player": {"color": (0, 255, 100), "icon": "P"},
    "Ladder": {"color": (139, 69, 19), "icon": "L"},
    "Obstacle": {"color": (100, 100, 100), "icon": "O"},
    "Brick": {"color": (180, 100, 50), "icon": "B"},
    "LuckyCrousty": {"color": (255, 215, 0), "icon": "?"},
    "MobilePlatform": {"color": (150, 150, 255), "icon": "M"},
    "Cloud": {"color": (220, 220, 255), "icon": "C"},
    "Fish": {"color": (0, 150, 255), "icon": "F"},
    "Bin_Move": {"color": (100, 200, 100), "icon": "BM"},
    "Bin": {"color": (200, 100, 100), "icon": "BS"},
    "BinTruck": {"color": (80, 180, 80), "icon": "BT"},
    "GroundSection": {"color": (100, 200, 50), "icon": "G"}
}

# Tailles EXACTES des éléments (correspondant aux assets réels du jeu)
# Ces valeurs sont basées sur les dimensions réelles des images mesurées
DEFAULT_SIZES = {
    "Player": (67, 131),         # Joueur (spawn point) - player1.png
    "Ladder": (45, 45),          # Échelle - ladder.png
    "Obstacle": (45, 46),        # Bloc indestructible - block_unbreakable.png
    "Brick": (45, 16),           # Brique - brickV1.png / brickV2.png
    "LuckyCrousty": (45, 46),    # Lucky Crousty - lucky_crousty_V1.png
    "MobilePlatform": (181, 72), # Plateforme mobile - MobilePlatform_V1.png
    "Cloud": (215, 78),          # Nuage V1 - cloud_V1.png
    "Fish": (90, 88),            # Poisson - fish_1.png
    "Bin_Move": (64, 95),        # Poubelle mobile - bin_move_1.png
    "Bin": (64, 72),             # Poubelle qui tire - bin_1.png
    "BinTruck": (522, 232),      # Camion poubelle - bin_truck.png
    "GroundSection": (403, 165)  # Section de sol (variant 1 par défaut) - ground_mid_1.png
}

# Hauteurs des variantes de sol (EXACTES depuis le jeu)
GROUND_HEIGHTS = {1: 165, 2: 303, 3: 441}

# Tailles des versions de nuages (EXACTES depuis les assets)
CLOUD_SIZES = {1: (215, 78), 2: (214, 78), 3: (158, 56)}


class LevelElement:
    """Représente un élément du niveau"""
    def __init__(self, element_type, x, y, params=None):
        self.type = element_type
        self.x = x
        self.y = y
        self.params = params or {}

        # Taille par défaut
        default_size = DEFAULT_SIZES.get(element_type, (50, 50))
        self.width = self.params.get("width", default_size[0])
        self.height = self.params.get("height", default_size[1])

        # Définir les paramètres par défaut selon le type
        self._set_default_params()

    def _set_default_params(self):
        """Définit les paramètres par défaut selon le type d'élément"""
        if self.type == "Ladder":
            self.params.setdefault("is_top", False)
        elif self.type == "Brick":
            self.params.setdefault("version", 1)
        elif self.type == "LuckyCrousty":
            self.params.setdefault("forced_type", None)  # None = aléatoire, 1 = power, 2 = vitesse, 3 = vie
        elif self.type == "MobilePlatform":
            self.params.setdefault("type_mouvement", "horizontal")
            self.params.setdefault("cible", self.x + 500)
        elif self.type == "Bin":
            self.params.setdefault("shoot_interval_seconds", 1.5)
        elif self.type == "BinTruck":
            self.params.setdefault("next_scene", "afterLvl1_cutscene")  # Scène suivante par défaut
        elif self.type == "Cloud":
            self.params.setdefault("version", 1)
            self.params.setdefault("state", "clean")
            self.params.setdefault("is_obstacle", False)
            # Mettre à jour la taille selon la version
            version = self.params.get("version", 1)
            size = CLOUD_SIZES.get(version, (215, 78))
            self.width = size[0]
            self.height = size[1]
        elif self.type == "GroundSection":
            variant = self.params.get("variant", 1)
            self.params.setdefault("variant", 1)
            self.params.setdefault("polluted", "clean")
            self.params.setdefault("has_left", True)
            self.params.setdefault("has_left_omen", False)
            self.params.setdefault("has_right", True)
            self.params.setdefault("has_right_omen", False)
            # Mettre à jour la hauteur selon la variante
            self.height = GROUND_HEIGHTS.get(variant, 165)

    def get_rect(self):
        """Retourne le rectangle de collision de l'élément"""
        # En coordonnées niveau (Y vers le haut), l'élément occupe [y, y+height].
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def contains_point(self, x, y):
        """Vérifie si un point est dans l'élément"""
        return self.get_rect().collidepoint(x, y)

    def update_ground_height(self):
        """Met à jour la hauteur du sol selon la variante"""
        if self.type == "GroundSection":
            variant = self.params.get("variant", 1)
            self.height = GROUND_HEIGHTS.get(variant, 165)

    def update_cloud_size(self):
        """Met à jour la taille du nuage selon la version"""
        if self.type == "Cloud":
            version = self.params.get("version", 1)
            size = CLOUD_SIZES.get(version, (215, 78))
            self.width = size[0]
            self.height = size[1]

    def get_resize_edge(self, point_x, point_y, threshold=10):
        """Détecte si un point est près du bord gauche ou droit d'une GroundSection
        Retourne 'left', 'right' ou None
        """
        if self.type != "GroundSection":
            return None

        # Vérifier si on est dans la zone verticale de l'élément
        if not (self.y <= point_y <= self.y + self.height):
            return None

        # Vérifier le bord gauche
        if abs(point_x - self.x) <= threshold:
            return 'left'

        # Vérifier le bord droit
        right_edge = self.x + self.width
        if abs(point_x - right_edge) <= threshold:
            return 'right'

        return None


class LevelBuilder:
    """Application principale du Level Builder"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("CroustyRun - Level Builder")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.tiny_font = pygame.font.Font(None, 14)

        # État du builder
        self.running = True
        self.level_width = 6000
        self.level_height = 3000
        self.level_pollution = "polluted"  # Niveau de pollution global du niveau (polluted, midPolluted, clean)

        # Plan de travail plus grand que le niveau pour avoir de l'espace autour
        self.workspace_width = self.level_width * 2
        self.workspace_height = self.level_height * 2

        # Offset pour centrer le niveau dans le plan de travail
        # Le niveau commence à (offset_x, offset_y) au lieu de (0, 0)
        self.level_offset_x = self.level_width // 2  # Centre horizontalement
        self.level_offset_y = self.level_height // 2  # Centre verticalement

        self.elements = []
        self.ground_sections = []

        # Caméra (démarre pour voir le coin (0,0) en bas à gauche)
        # En coordonnées monde : (0, 0) est le coin bas-gauche du niveau
        self.camera_x = self.level_offset_x
        self.camera_y = self.level_offset_y
        self.zoom_index = 6  # 1.0x par défaut (index 6 dans la nouvelle liste)
        self.zoom = ZOOM_LEVELS[self.zoom_index]
        self.dragging_camera = False

        # Sélection
        self.selected_type = "Obstacle"
        self.selected_element = None
        self.dragging = False
        self.drag_offset = (0, 0)
        self.multi_selection = []

        # Redimensionnement
        self.resizing = False
        self.resize_edge = None  # 'left' ou 'right'
        self.resize_start_x = 0
        self.resize_start_width = 0

        # Grille
        self.show_grid = True
        self.snap_to_grid = True

        # Alignement intelligent (style PowerPoint)
        self.alignment_lines = []  # Lignes d'alignement à afficher
        self.alignment_threshold = 15  # Distance en pixels pour déclencher l'alignement

        # UI
        self.sidebar_width = 200
        self.properties_panel_width = 350
        self.toolbar_height = 60

        # Panneau de propriétés
        self.show_properties = True

        # Calculer la position de la zone de niveau (centrée)
        available_width = SCREEN_WIDTH - self.sidebar_width
        if self.show_properties:
            available_width -= self.properties_panel_width
        self.level_viewport_x = self.sidebar_width + (available_width - LEVEL_VIEWPORT_WIDTH) // 2
        self.level_viewport_y = self.toolbar_height + (SCREEN_HEIGHT - self.toolbar_height - LEVEL_VIEWPORT_HEIGHT) // 2

        # Mode
        self.mode = "place"  # "place", "edit", "select"

        # Tkinter (pour les dialogues)
        self.tk_root = Tk()
        self.tk_root.withdraw()

        # Historique pour undo/redo
        self.history = []
        self.history_index = -1

    def run(self):
        """Boucle principale"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()

    def handle_events(self):
        """Gère les événements"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mousedown(event)

            elif event.type == pygame.MOUSEBUTTONUP:
                self.handle_mouseup(event)

            elif event.type == pygame.MOUSEMOTION:
                self.handle_mousemotion(event)

            elif event.type == pygame.MOUSEWHEEL:
                # Zoom avec la molette
                if pygame.key.get_mods() & pygame.KMOD_CTRL:
                    if event.y > 0:
                        self.zoom_index = min(self.zoom_index + 1, len(ZOOM_LEVELS) - 1)
                    else:
                        self.zoom_index = max(self.zoom_index - 1, 0)
                    self.zoom = ZOOM_LEVELS[self.zoom_index]

    def handle_keydown(self, event):
        """Gère les touches du clavier"""
        # Sauvegarde/Chargement
        if event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
            self.save_level()
        elif event.key == pygame.K_o and pygame.key.get_mods() & pygame.KMOD_CTRL:
            self.load_level()
        elif event.key == pygame.K_e and pygame.key.get_mods() & pygame.KMOD_CTRL:
            self.export_code()

        # Grille
        elif event.key == pygame.K_g:
            self.show_grid = not self.show_grid
        elif event.key == pygame.K_n:
            self.snap_to_grid = not self.snap_to_grid

        # Panneau de propriétés
        elif event.key == pygame.K_F2:
            self.show_properties = not self.show_properties

        # Suppression
        elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
            if self.selected_element:
                if self.selected_element in self.elements:
                    self.elements.remove(self.selected_element)
                elif self.selected_element in self.ground_sections:
                    self.ground_sections.remove(self.selected_element)
                self.selected_element = None

        # Duplication
        elif event.key == pygame.K_d and pygame.key.get_mods() & pygame.KMOD_CTRL:
            if self.selected_element:
                new_element = LevelElement(
                    self.selected_element.type,
                    self.selected_element.x + 50,
                    self.selected_element.y + 50,
                    self.selected_element.params.copy()
                )
                new_element.width = self.selected_element.width
                new_element.height = self.selected_element.height
                if self.selected_element.type == "GroundSection":
                    self.ground_sections.append(new_element)
                else:
                    self.elements.append(new_element)
                self.selected_element = new_element

        # Alignement
        elif event.key == pygame.K_l and self.selected_element:  # Align Left
            if len(self.multi_selection) > 1:
                min_x = min(el.x for el in self.multi_selection)
                for el in self.multi_selection:
                    el.x = min_x
        elif event.key == pygame.K_r and self.selected_element:  # Align Right
            if len(self.multi_selection) > 1:
                max_right = max(el.x + el.width for el in self.multi_selection)
                for el in self.multi_selection:
                    el.x = max_right - el.width
        elif event.key == pygame.K_t and self.selected_element:  # Align Top
            if len(self.multi_selection) > 1:
                min_y = min(el.y for el in self.multi_selection)
                for el in self.multi_selection:
                    el.y = min_y
        elif event.key == pygame.K_b and self.selected_element:  # Align Bottom
            if len(self.multi_selection) > 1:
                max_bottom = max(el.y + el.height for el in self.multi_selection)
                for el in self.multi_selection:
                    el.y = max_bottom - el.height
        elif event.key == pygame.K_h and self.selected_element:  # Distribute Horizontally
            if len(self.multi_selection) > 2:
                sorted_els = sorted(self.multi_selection, key=lambda el: el.x)
                min_x = sorted_els[0].x
                max_x = sorted_els[-1].x
                spacing = (max_x - min_x) / (len(sorted_els) - 1)
                for i, el in enumerate(sorted_els):
                    el.x = min_x + i * spacing
        elif event.key == pygame.K_v and self.selected_element:  # Distribute Vertically
            if len(self.multi_selection) > 2:
                sorted_els = sorted(self.multi_selection, key=lambda el: el.y)
                min_y = sorted_els[0].y
                max_y = sorted_els[-1].y
                spacing = (max_y - min_y) / (len(sorted_els) - 1)
                for i, el in enumerate(sorted_els):
                    el.y = min_y + i * spacing

        # Modes
        elif event.key == pygame.K_F1:
            self.mode = "place"
        elif event.key == pygame.K_F3:
            self.mode = "edit"
        elif event.key == pygame.K_F4:
            self.mode = "select"

    def handle_mousedown(self, event):
        """Gère les clics de souris"""
        mouse_x, mouse_y = event.pos

        # Vérifier si on clique dans la sidebar
        if mouse_x < self.sidebar_width:
            self.handle_sidebar_click(mouse_x, mouse_y)
            return

        # Vérifier si on clique dans le panneau de propriétés
        if self.show_properties and mouse_x >= SCREEN_WIDTH - self.properties_panel_width:
            self.handle_properties_panel_click(mouse_x, mouse_y)
            return

        # Vérifier si on clique dans la toolbar
        if mouse_y < self.toolbar_height:
            self.handle_toolbar_click(mouse_x, mouse_y)
            return

        # Vérifier si on clique dans la zone de niveau
        if not (self.level_viewport_x <= mouse_x <= self.level_viewport_x + LEVEL_VIEWPORT_WIDTH and
                self.level_viewport_y <= mouse_y <= self.level_viewport_y + LEVEL_VIEWPORT_HEIGHT):
            return  # Clic hors de la zone de niveau, ignorer

        # Convertir en coordonnées du niveau
        world_x, world_y = self.screen_to_world(mouse_x, mouse_y)

        if event.button == 1:  # Clic gauche
            if self.mode == "place":
                # Placer un nouvel élément
                # Convertir en coordonnées du niveau (relatives à l'offset)
                level_x = world_x - self.level_offset_x
                level_y = world_y - self.level_offset_y

                if self.snap_to_grid:
                    level_x = round(level_x / GRID_SIZE) * GRID_SIZE
                    level_y = round(level_y / GRID_SIZE) * GRID_SIZE

                element = LevelElement(self.selected_type, level_x, level_y)

                if self.selected_type == "GroundSection":
                    self.ground_sections.append(element)
                else:
                    self.elements.append(element)

                self.selected_element = element
                self.multi_selection = [element]
                self.mode = "edit"

            elif self.mode == "edit" or self.mode == "select":
                # Convertir world en coordonnées du niveau
                level_x = world_x - self.level_offset_x
                level_y = world_y - self.level_offset_y

                # D'abord vérifier si on clique sur un bord de GroundSection pour redimensionner
                resize_edge = None
                resize_element = None

                for element in reversed(self.ground_sections):
                    edge = element.get_resize_edge(level_x, level_y, threshold=10/self.zoom)
                    if edge:
                        resize_edge = edge
                        resize_element = element
                        break

                if resize_edge and resize_element:
                    # Mode redimensionnement
                    self.resizing = True
                    self.resize_edge = resize_edge
                    self.selected_element = resize_element
                    self.multi_selection = [resize_element]
                    self.resize_start_x = level_x
                    self.resize_start_width = resize_element.width
                    return

                # Sinon, sélectionner un élément existant
                clicked_element = None

                # Vérifier les sections de sol en premier (plus grandes)
                for element in reversed(self.ground_sections):
                    if element.contains_point(level_x, level_y):
                        clicked_element = element
                        break

                # Puis les autres éléments
                if not clicked_element:
                    for element in reversed(self.elements):
                        if element.contains_point(level_x, level_y):
                            clicked_element = element
                            break

                if clicked_element:
                    # Sélection multiple avec Shift
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        if clicked_element not in self.multi_selection:
                            self.multi_selection.append(clicked_element)
                    else:
                        self.multi_selection = [clicked_element]

                    self.selected_element = clicked_element
                    self.dragging = True
                    self.drag_offset = (level_x - clicked_element.x, level_y - clicked_element.y)
                else:
                    self.selected_element = None
                    self.multi_selection = []

        elif event.button == 2:  # Clic molette (pan)
            self.dragging_camera = True
            self.drag_start = event.pos
            self.camera_start = (self.camera_x, self.camera_y)

        elif event.button == 3:  # Clic droit (pan de la caméra)
            self.dragging_camera = True
            self.drag_start = event.pos
            self.camera_start = (self.camera_x, self.camera_y)

    def handle_mouseup(self, event):
        """Gère le relâchement de la souris"""
        if event.button == 1:
            self.dragging = False
            self.resizing = False
            self.resize_edge = None
            self.alignment_lines = []  # Effacer les lignes d'alignement
        elif event.button == 2 or event.button == 3:
            self.dragging_camera = False

    def handle_mousemotion(self, event):
        """Gère le mouvement de la souris"""
        if hasattr(self, 'dragging_camera') and self.dragging_camera:
            dx = event.pos[0] - self.drag_start[0]
            dy = event.pos[1] - self.drag_start[1]
            self.camera_x = self.camera_start[0] - dx / self.zoom
            self.camera_y = self.camera_start[1] - dy / self.zoom

        elif self.resizing and self.selected_element and self.selected_element.type == "GroundSection":
            # Redimensionnement d'une GroundSection
            mouse_x, mouse_y = event.pos
            world_x, world_y = self.screen_to_world(mouse_x, mouse_y)

            # Convertir en coordonnées du niveau
            level_x = world_x - self.level_offset_x

            # Pour les GroundSection, snap à des multiples de 403 (largeur d'une tuile mid)
            GROUND_MID_WIDTH = 403

            if self.resize_edge == 'right':
                # Redimensionner depuis le bord droit
                new_width = level_x - self.selected_element.x

                # Arrondir à un multiple de 403 pixels
                num_tiles = max(1, round(new_width / GROUND_MID_WIDTH))
                snapped_width = num_tiles * GROUND_MID_WIDTH

                self.selected_element.width = snapped_width

            elif self.resize_edge == 'left':
                # Redimensionner depuis le bord gauche
                old_right = self.selected_element.x + self.selected_element.width
                new_x = level_x
                new_width = old_right - new_x

                # Arrondir à un multiple de 403 pixels
                num_tiles = max(1, round(new_width / GROUND_MID_WIDTH))
                snapped_width = num_tiles * GROUND_MID_WIDTH

                # Ajuster x pour que le bord droit reste fixe
                self.selected_element.x = old_right - snapped_width
                self.selected_element.width = snapped_width

        elif self.dragging and self.selected_element:
            mouse_x, mouse_y = event.pos
            world_x, world_y = self.screen_to_world(mouse_x, mouse_y)

            # Convertir en coordonnées du niveau
            level_x = world_x - self.level_offset_x
            level_y = world_y - self.level_offset_y

            # Position cible sans alignement
            target_x = level_x - self.drag_offset[0]
            target_y = level_y - self.drag_offset[1]

            # Réinitialiser les lignes d'alignement
            self.alignment_lines = []

            # Vérifier si Alt est pressé pour l'alignement intelligent
            if pygame.key.get_mods() & pygame.KMOD_ALT:
                target_x, target_y = self.find_alignment(target_x, target_y)
            elif self.snap_to_grid:
                target_x = round(target_x / GRID_SIZE) * GRID_SIZE
                target_y = round(target_y / GRID_SIZE) * GRID_SIZE

            delta_x = target_x - self.selected_element.x
            delta_y = target_y - self.selected_element.y

            # Déplacer tous les éléments sélectionnés
            for element in self.multi_selection:
                element.x += delta_x
                element.y += delta_y

    def find_alignment(self, target_x, target_y):
        """Trouve les alignements possibles avec les autres éléments"""
        # Récupérer les bords de l'élément en cours de déplacement
        elem = self.selected_element
        elem_left = target_x
        elem_right = target_x + elem.width
        elem_bottom = target_y
        elem_top = target_y + elem.height
        elem_center_x = target_x + elem.width / 2
        elem_center_y = target_y + elem.height / 2

        best_x = target_x
        best_y = target_y
        snap_x = False
        snap_y = False

        threshold = self.alignment_threshold / self.zoom

        # Collecter tous les éléments (sauf ceux sélectionnés)
        all_elements = []
        for e in self.elements:
            if e not in self.multi_selection:
                all_elements.append(e)
        for e in self.ground_sections:
            if e not in self.multi_selection:
                all_elements.append(e)

        # Chercher les alignements
        for other in all_elements:
            other_left = other.x
            other_right = other.x + other.width
            other_bottom = other.y
            other_top = other.y + other.height
            other_center_x = other.x + other.width / 2
            other_center_y = other.y + other.height / 2

            # === Alignements horizontaux (X) ===
            # Bord gauche -> Bord gauche
            if not snap_x and abs(elem_left - other_left) < threshold:
                best_x = other_left
                snap_x = True
                self.alignment_lines.append(('v', other_left))

            # Bord droit -> Bord droit
            if not snap_x and abs(elem_right - other_right) < threshold:
                best_x = other_right - elem.width
                snap_x = True
                self.alignment_lines.append(('v', other_right))

            # Bord gauche -> Bord droit (coller à droite d'un objet)
            if not snap_x and abs(elem_left - other_right) < threshold:
                best_x = other_right
                snap_x = True
                self.alignment_lines.append(('v', other_right))

            # Bord droit -> Bord gauche (coller à gauche d'un objet)
            if not snap_x and abs(elem_right - other_left) < threshold:
                best_x = other_left - elem.width
                snap_x = True
                self.alignment_lines.append(('v', other_left))

            # Centre -> Centre (alignement central horizontal)
            if not snap_x and abs(elem_center_x - other_center_x) < threshold:
                best_x = other_center_x - elem.width / 2
                snap_x = True
                self.alignment_lines.append(('v', other_center_x))

            # === Alignements verticaux (Y) ===
            # Bord bas -> Bord bas
            if not snap_y and abs(elem_bottom - other_bottom) < threshold:
                best_y = other_bottom
                snap_y = True
                self.alignment_lines.append(('h', other_bottom))

            # Bord haut -> Bord haut
            if not snap_y and abs(elem_top - other_top) < threshold:
                best_y = other_top - elem.height
                snap_y = True
                self.alignment_lines.append(('h', other_top))

            # Bord bas -> Bord haut (empiler en dessous)
            if not snap_y and abs(elem_bottom - other_top) < threshold:
                best_y = other_top
                snap_y = True
                self.alignment_lines.append(('h', other_top))

            # Bord haut -> Bord bas (empiler au-dessus)
            if not snap_y and abs(elem_top - other_bottom) < threshold:
                best_y = other_bottom - elem.height
                snap_y = True
                self.alignment_lines.append(('h', other_bottom))

            # Centre -> Centre (alignement central vertical)
            if not snap_y and abs(elem_center_y - other_center_y) < threshold:
                best_y = other_center_y - elem.height / 2
                snap_y = True
                self.alignment_lines.append(('h', other_center_y))

            # Si on a trouvé un alignement dans les deux directions, on peut arrêter
            if snap_x and snap_y:
                break

        return best_x, best_y

    def handle_sidebar_click(self, mouse_x, mouse_y):
        """Gère les clics dans la sidebar"""
        # Calcul de l'élément cliqué
        item_height = 40
        start_y = 100

        for i, element_type in enumerate(ELEMENT_TYPES.keys()):
            item_y = start_y + i * item_height
            if item_y < mouse_y < item_y + item_height - 5:
                self.selected_type = element_type
                self.mode = "place"
                break

    def handle_toolbar_click(self, mouse_x, mouse_y):
        """Gère les clics dans la toolbar"""
        button_width = 100
        button_height = 40
        button_spacing = 10
        start_x = self.sidebar_width + 10
        start_y = 10

        buttons = [
            ("Save", self.save_level),
            ("Load", self.load_level),
            ("Export", self.export_code),
            ("New", self.new_level),
            ("Settings", self.edit_level_settings),
            ("Pollution", self.cycle_pollution)
        ]

        for i, (label, callback) in enumerate(buttons):
            button_x = start_x + i * (button_width + button_spacing)
            button_rect = pygame.Rect(button_x, start_y, button_width, button_height)

            if button_rect.collidepoint(mouse_x, mouse_y):
                callback()
                break

    def cycle_pollution(self):
        """Cycle entre les différents niveaux de pollution"""
        pollution_options = ["polluted", "midPolluted", "clean"]
        current_index = pollution_options.index(self.level_pollution) if self.level_pollution in pollution_options else 0
        next_index = (current_index + 1) % len(pollution_options)
        self.level_pollution = pollution_options[next_index]

    def handle_properties_panel_click(self, mouse_x, mouse_y):
        """Gère les clics dans le panneau de propriétés"""
        if not self.selected_element:
            return

        panel_x = SCREEN_WIDTH - self.properties_panel_width
        # Ces valeurs doivent refléter draw_properties_panel pour éviter tout décalage de clic.
        base_prop_y = 185

        # Zone des boutons pour GroundSection
        if self.selected_element.type == "GroundSection":
            # Boutons de variante (1, 2, 3)
            button_y = base_prop_y + 30
            button_width = 90
            button_spacing = 10

            for i in range(1, 4):
                button_x = panel_x + 10 + (i - 1) * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["variant"] = i
                    self.selected_element.update_ground_height()
                    return

            # Cases à cocher pour has_left, has_right, etc.
            checkbox_y_start = base_prop_y + 210
            checkbox_height = 30
            checkboxes = [
                ("has_left", "Left Border"),
                ("has_left_omen", "Left Omen"),
                ("has_right", "Right Border"),
                ("has_right_omen", "Right Omen")
            ]

            for i, (param_name, label) in enumerate(checkboxes):
                checkbox_y = checkbox_y_start + i * checkbox_height
                checkbox_rect = pygame.Rect(panel_x + 15, checkbox_y, 20, 20)

                if checkbox_rect.collidepoint(mouse_x, mouse_y):
                    current_value = self.selected_element.params.get(param_name, False)
                    self.selected_element.params[param_name] = not current_value
                    return

            # Boutons de pollution (clean, midPolluted, polluted)
            pollution_button_y = base_prop_y + 120
            pollution_options = ["clean", "midPolluted", "polluted"]
            pollution_btn_width = 100
            pollution_btn_spacing = 8

            for i, pollution_level in enumerate(pollution_options):
                button_x = panel_x + 10 + i * (pollution_btn_width + pollution_btn_spacing)
                button_rect = pygame.Rect(button_x, pollution_button_y, pollution_btn_width, 35)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["polluted"] = pollution_level
                    return

        # Boutons pour Brick (version 1/2)
        elif self.selected_element.type == "Brick":
            button_y = base_prop_y + 30
            button_width = 120
            button_spacing = 15

            for i in range(1, 3):
                button_x = panel_x + 10 + (i - 1) * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["version"] = i
                    return

        # Boutons pour LuckyCrousty (type: Random, Power, Vitesse, Vie)
        elif self.selected_element.type == "LuckyCrousty":
            button_y = base_prop_y + 30
            button_width = 75
            button_spacing = 5

            # Options: None (Random), 1 (Power), 2 (Vitesse), 3 (Vie)
            options = [(None, "Random"), (1, "Power"), (2, "Vitesse"), (3, "Vie")]

            for i, (value, label) in enumerate(options):
                button_x = panel_x + 10 + i * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["forced_type"] = value
                    return

        # Boutons pour Cloud (version 1/2/3 + state + is_obstacle)
        elif self.selected_element.type == "Cloud":
            # Boutons de version
            button_y = base_prop_y + 30
            button_width = 90
            button_spacing = 10

            for i in range(1, 4):
                button_x = panel_x + 10 + (i - 1) * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["version"] = i
                    self.selected_element.update_cloud_size()
                    return

            # Boutons de pollution (state: clean, midPolluted, polluted)
            pollution_y = base_prop_y + 100
            pollution_options = ["clean", "midPolluted", "polluted"]
            pollution_btn_width = 90
            pollution_spacing = 10

            for idx, state in enumerate(pollution_options):
                btn_x = panel_x + 10 + idx * (pollution_btn_width + pollution_spacing)
                btn_rect = pygame.Rect(btn_x, pollution_y, pollution_btn_width, 35)

                if btn_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["state"] = state
                    return

            # Case à cocher is_obstacle
            checkbox_y = base_prop_y + 190
            checkbox_rect = pygame.Rect(panel_x + 15, checkbox_y, 20, 20)

            if checkbox_rect.collidepoint(mouse_x, mouse_y):
                current_value = self.selected_element.params.get("is_obstacle", False)
                self.selected_element.params["is_obstacle"] = not current_value
                return

        # Case à cocher pour Ladder (is_top)
        elif self.selected_element.type == "Ladder":
            checkbox_y = base_prop_y + 30
            checkbox_rect = pygame.Rect(panel_x + 15, checkbox_y, 20, 20)

            if checkbox_rect.collidepoint(mouse_x, mouse_y):
                current_value = self.selected_element.params.get("is_top", False)
                self.selected_element.params["is_top"] = not current_value
                return

        # Boutons pour MobilePlatform (type_mouvement)
        elif self.selected_element.type == "MobilePlatform":
            button_y = base_prop_y + 30
            button_width = 150
            types = ["horizontal", "vertical"]

            for i, movement_type in enumerate(types):
                button_x = panel_x + 10
                button_y_pos = button_y + i * 45
                button_rect = pygame.Rect(button_x, button_y_pos, button_width, 35)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["type_mouvement"] = movement_type
                    # Réinitialiser la cible selon le type de mouvement
                    if movement_type == "horizontal":
                        self.selected_element.params["cible"] = self.selected_element.x + 500
                    else:  # vertical
                        self.selected_element.params["cible"] = self.selected_element.y + 300
                    return

            # Boutons d'ajustement de la cible
            adjust_y = base_prop_y + 190
            adjustments = [(-100, "-100"), (-50, "-50"), (50, "+50"), (100, "+100")]
            btn_width = 70
            btn_spacing = 5

            for idx, (delta, label_text) in enumerate(adjustments):
                row = idx // 2
                col = idx % 2
                btn_x = panel_x + 15 + col * (btn_width + btn_spacing)
                btn_y = adjust_y + row * 30
                btn_rect = pygame.Rect(btn_x, btn_y, btn_width, 25)

                if btn_rect.collidepoint(mouse_x, mouse_y):
                    current_cible = self.selected_element.params.get("cible", self.selected_element.x + 500)
                    self.selected_element.params["cible"] = current_cible + delta
                    return

        # Boutons pour BinTruck (next_scene)
        elif self.selected_element.type == "BinTruck":
            button_y = base_prop_y + 30
            button_width = 140
            button_height = 30
            button_spacing = 5

            scene_options = [
                ("afterLvl1_cutscene", "After Lvl1"),
                ("afterLvl2_cutscene", "After Lvl2"),
                ("ending_cutscene", "Ending"),
            ]

            for i, (scene_value, label) in enumerate(scene_options):
                button_x = panel_x + 10
                btn_y = button_y + i * (button_height + button_spacing)
                button_rect = pygame.Rect(button_x, btn_y, button_width, button_height)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    self.selected_element.params["next_scene"] = scene_value
                    return

    def screen_to_world(self, screen_x, screen_y):
        """Convertit des coordonnées écran en coordonnées monde"""
        # Ajuster pour la position de la zone de niveau
        adjusted_x = screen_x - self.level_viewport_x
        adjusted_y = screen_y - self.level_viewport_y

        world_x = (adjusted_x / self.zoom) + self.camera_x

        # Inverser Y : écran vers monde
        world_y = self.camera_y - (adjusted_y / self.zoom)

        return world_x, world_y

    def world_to_screen(self, world_x, world_y):
        """Convertit des coordonnées monde en coordonnées écran"""
        # Inverser Y : en world, Y=0 est en bas et augmente vers le haut
        # En écran, Y=0 est en haut et augmente vers le bas
        screen_x = (world_x - self.camera_x) * self.zoom

        # Pour inverser Y : si world_y = 0 (bas du niveau), on veut que ce soit en bas de l'écran
        # Donc on inverse par rapport à la caméra
        screen_y = (self.camera_y - world_y) * self.zoom

        return screen_x, screen_y

    def update(self):
        """Met à jour l'état du builder"""
        # Gestion du déplacement de la caméra avec les touches
        keys = pygame.key.get_pressed()
        speed = CAMERA_SPEED / self.zoom

        if keys[pygame.K_LEFT]:
            self.camera_x -= speed
        if keys[pygame.K_RIGHT]:
            self.camera_x += speed
        if keys[pygame.K_UP]:
            self.camera_y += speed  # En haut = Y augmente
        if keys[pygame.K_DOWN]:
            self.camera_y -= speed  # En bas = Y diminue

        # Mettre à jour le curseur selon la position de la souris
        self.update_cursor()

        # Pas de limite : on peut aller partout dans le workspace

    def update_cursor(self):
        """Met à jour le curseur selon la position de la souris"""
        if self.resizing:
            # En mode redimensionnement, garder le curseur de redimensionnement
            if self.resize_edge in ['left', 'right']:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZEWE)
            return

        mouse_x, mouse_y = pygame.mouse.get_pos()

        # Vérifier si on est dans la zone de niveau
        if not (self.level_viewport_x <= mouse_x <= self.level_viewport_x + LEVEL_VIEWPORT_WIDTH and
                self.level_viewport_y <= mouse_y <= self.level_viewport_y + LEVEL_VIEWPORT_HEIGHT):
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            return

        # Convertir en coordonnées du niveau
        world_x, world_y = self.screen_to_world(mouse_x, mouse_y)
        level_x = world_x - self.level_offset_x
        level_y = world_y - self.level_offset_y

        # Vérifier si on survole un bord de GroundSection
        for element in reversed(self.ground_sections):
            edge = element.get_resize_edge(level_x, level_y, threshold=10/self.zoom)
            if edge in ['left', 'right']:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZEWE)
                return

        # Sinon, curseur normal
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    def draw(self):
        """Dessine l'interface"""
        self.screen.fill(DARK_GRAY)

        # Dessiner le niveau
        self.draw_level()

        # Dessiner la sidebar
        self.draw_sidebar()

        # Dessiner le panneau de propriétés
        if self.show_properties:
            self.draw_properties_panel()

        # Dessiner la toolbar
        self.draw_toolbar()

        # Dessiner les infos
        self.draw_info()

        # Dessiner les raccourcis
        self.draw_shortcuts()

        pygame.display.flip()

    def draw_level(self):
        """Dessine le niveau"""
        # Zone de dessin du niveau (centrée, taille fixe 1280x720)
        level_surface = pygame.Surface((LEVEL_VIEWPORT_WIDTH, LEVEL_VIEWPORT_HEIGHT))
        level_surface.fill((50, 50, 70))

        # Dessiner la grille
        if self.show_grid:
            self.draw_grid(level_surface)

        # Dessiner les limites du niveau
        self.draw_level_bounds(level_surface)

        # Dessiner les sections de sol
        for section in self.ground_sections:
            self.draw_element(level_surface, section)

        # Dessiner les éléments
        for element in self.elements:
            self.draw_element(level_surface, element)

        # Dessiner l'élément sélectionné avec un contour
        if self.multi_selection:
            for element in self.multi_selection:
                self.draw_selected_element(level_surface, element)

        # Dessiner les lignes d'alignement
        if self.alignment_lines:
            self.draw_alignment_lines(level_surface)

        # Blitter la surface du niveau au centre de l'écran
        self.screen.blit(level_surface, (self.level_viewport_x, self.level_viewport_y))

        # Dessiner un cadre autour de la zone de niveau
        pygame.draw.rect(self.screen, YELLOW,
                        (self.level_viewport_x - 2, self.level_viewport_y - 2,
                         LEVEL_VIEWPORT_WIDTH + 4, LEVEL_VIEWPORT_HEIGHT + 4), 2)

    def draw_grid(self, surface):
        """Dessine la grille alignée sur le niveau"""
        width = LEVEL_VIEWPORT_WIDTH
        height = LEVEL_VIEWPORT_HEIGHT

        # La grille commence à (0, 0) du niveau
        # En coordonnées monde, le niveau va de (level_offset_x, level_offset_y) à (level_offset_x + level_width, level_offset_y + level_height)
        # En coordonnées niveau, ça va de (0, 0) à (level_width, level_height)

        # Calculer le début de la grille en coordonnées du niveau
        camera_level_x = self.camera_x - self.level_offset_x
        camera_level_y = self.camera_y - self.level_offset_y

        start_level_x = int(camera_level_x / GRID_SIZE) * GRID_SIZE
        start_level_y = int(camera_level_y / GRID_SIZE) * GRID_SIZE

        # Lignes verticales
        level_x = start_level_x
        max_iterations = 1000  # Sécurité contre boucle infinie
        iterations = 0
        while iterations < max_iterations:
            iterations += 1
            world_x = level_x + self.level_offset_x
            screen_x = (world_x - self.camera_x) * self.zoom

            if screen_x > width:
                break

            if screen_x >= 0:
                # Ligne plus visible si c'est un multiple de 10 ou si c'est l'origine
                if level_x == 0:
                    color = YELLOW
                    thickness = 2
                elif level_x % (GRID_SIZE * 10) == 0:
                    color = (90, 90, 110)
                    thickness = 1
                else:
                    color = (70, 70, 90)
                    thickness = 1

                pygame.draw.line(surface, color, (screen_x, 0), (screen_x, height), thickness)

            level_x += GRID_SIZE

        # Lignes horizontales
        level_y = start_level_y
        iterations = 0
        while iterations < max_iterations:
            iterations += 1
            world_y = level_y + self.level_offset_y
            screen_y = (self.camera_y - world_y) * self.zoom

            # Condition de sortie : si on dépasse le bas de l'écran (screen_y négatif trop grand)
            if screen_y < -height:
                break

            if 0 <= screen_y < height:
                # Ligne plus visible si c'est un multiple de 10 ou si c'est l'origine
                if level_y == 0:
                    color = YELLOW
                    thickness = 2
                elif level_y % (GRID_SIZE * 10) == 0:
                    color = (90, 90, 110)
                    thickness = 1
                else:
                    color = (70, 70, 90)
                    thickness = 1

                pygame.draw.line(surface, color, (0, screen_y), (width, screen_y), thickness)

            level_y += GRID_SIZE

    def draw_level_bounds(self, surface):
        """Dessine les limites du niveau"""
        # Le niveau en coordonnées monde va de :
        # (level_offset_x, level_offset_y) = coin (0, 0) du niveau
        # à (level_offset_x + level_width, level_offset_y + level_height) = coin (6000, 3000) du niveau

        # Coin bas-gauche (0, 0) en coordonnées niveau
        bottom_left_x, bottom_left_y = self.world_to_screen(self.level_offset_x, self.level_offset_y)

        # Coin haut-droit (level_width, level_height) en coordonnées niveau
        top_right_x, top_right_y = self.world_to_screen(
            self.level_offset_x + self.level_width,
            self.level_offset_y + self.level_height
        )

        # Dessiner le rectangle (attention : top_right_y est plus petit que bottom_left_y car Y est inversé à l'écran)
        rect_x = bottom_left_x
        rect_y = top_right_y
        rect_width = top_right_x - bottom_left_x
        rect_height = bottom_left_y - top_right_y

        pygame.draw.rect(surface, YELLOW, (rect_x, rect_y, rect_width, rect_height), 3)

        # Label (0, 0) au coin bas-gauche
        origin_text = self.small_font.render("(0, 0)", True, YELLOW)
        surface.blit(origin_text, (bottom_left_x + 5, bottom_left_y + 5))

        # Dimensions du niveau
        dim_text = self.tiny_font.render(f"{self.level_width}x{self.level_height}", True, YELLOW)
        surface.blit(dim_text, (bottom_left_x + 5, bottom_left_y + 25))

    def draw_element(self, surface, element):
        """Dessine un élément"""
        # Convertir les coordonnées de l'élément (niveau) en coordonnées world (workspace)
        world_x = element.x + self.level_offset_x
        # y est un bottom_y: on convertit le top pour dessiner correctement vers le bas.
        world_y = element.y + element.height + self.level_offset_y

        screen_x, screen_y = self.world_to_screen(world_x, world_y)

        width = element.width * self.zoom
        height = element.height * self.zoom

        # Couleur selon le type
        color = ELEMENT_TYPES[element.type]["color"]

        # Dessiner le rectangle
        rect = pygame.Rect(screen_x, screen_y, width, height)
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)

        # Dessiner l'icône
        icon = ELEMENT_TYPES[element.type]["icon"]
        if width > 20 and height > 20:  # Seulement si assez grand
            text = self.small_font.render(icon, True, WHITE)
            text_rect = text.get_rect(center=rect.center)
            surface.blit(text, text_rect)

        # Dessiner le trajet pour MobilePlatform
        if element.type == "MobilePlatform":
            type_mouvement = element.params.get("type_mouvement", "horizontal")
            cible = element.params.get("cible", element.x + 500)

            # Convertir la cible en coordonnées écran
            if type_mouvement == "horizontal":
                # Trajet horizontal : du bord droit de la plateforme jusqu'à la cible X
                start_world_x = element.x + element.width + self.level_offset_x
                start_world_y = element.y + (element.height / 2) + self.level_offset_y
                end_world_x = cible + self.level_offset_x
                end_world_y = start_world_y

                start_screen_x, start_screen_y = self.world_to_screen(start_world_x, start_world_y)
                end_screen_x, end_screen_y = self.world_to_screen(end_world_x, end_world_y)

                # Dessiner le trait
                pygame.draw.line(surface, ORANGE, (start_screen_x, start_screen_y),
                               (end_screen_x, end_screen_y), 2)
                # Dessiner un point à la cible
                pygame.draw.circle(surface, ORANGE, (int(end_screen_x), int(end_screen_y)), 5)
                pygame.draw.circle(surface, YELLOW, (int(end_screen_x), int(end_screen_y)), 3)

            else:  # vertical
                # Trajet vertical : du haut de la plateforme jusqu'à la cible Y
                start_world_x = element.x + (element.width / 2) + self.level_offset_x
                start_world_y = element.y + element.height + self.level_offset_y
                end_world_x = start_world_x
                end_world_y = cible + self.level_offset_y

                start_screen_x, start_screen_y = self.world_to_screen(start_world_x, start_world_y)
                end_screen_x, end_screen_y = self.world_to_screen(end_world_x, end_world_y)

                # Dessiner le trait
                pygame.draw.line(surface, ORANGE, (start_screen_x, start_screen_y),
                               (end_screen_x, end_screen_y), 2)
                # Dessiner un point à la cible
                pygame.draw.circle(surface, ORANGE, (int(end_screen_x), int(end_screen_y)), 5)
                pygame.draw.circle(surface, YELLOW, (int(end_screen_x), int(end_screen_y)), 3)

        # Afficher les infos supplémentaires
        if element.type == "GroundSection" and width > 50:
            variant = element.params.get('variant', 1)
            num_tiles = round(element.width / 403)  # Calculer le nombre de tuiles
            variant_text = f"V{variant} ({num_tiles}x)"
            variant_surface = self.tiny_font.render(variant_text, True, WHITE)
            surface.blit(variant_surface, (screen_x + 5, screen_y + 5))

        elif element.type == "Brick" and width > 30:
            version_text = f"V{element.params.get('version', 1)}"
            version_surface = self.tiny_font.render(version_text, True, WHITE)
            surface.blit(version_surface, (screen_x + 5, screen_y + 5))

        elif element.type == "Ladder" and element.params.get("is_top", False):
            top_surface = self.tiny_font.render("TOP", True, YELLOW)
            surface.blit(top_surface, (screen_x + 5, screen_y + 5))

        elif element.type == "Player":
            spawn_surface = self.tiny_font.render("SPAWN", True, GREEN)
            surface.blit(spawn_surface, (screen_x + 5, screen_y + 5))

    def draw_selected_element(self, surface, element):
        """Dessine le contour de l'élément sélectionné"""
        # Convertir les coordonnées de l'élément (niveau) en coordonnées world (workspace)
        world_x = element.x + self.level_offset_x
        # y est un bottom_y: on convertit le top pour aligner le contour avec l'élément.
        world_y = element.y + element.height + self.level_offset_y

        screen_x, screen_y = self.world_to_screen(world_x, world_y)

        width = element.width * self.zoom
        height = element.height * self.zoom

        rect = pygame.Rect(screen_x - 2, screen_y - 2, width + 4, height + 4)
        pygame.draw.rect(surface, CYAN, rect, 3)

        # Poignées de redimensionnement
        if element.type == "GroundSection":
            # Pour les GroundSection, afficher des poignées sur les bords gauche et droit
            handle_size = 8
            handle_height = min(height, 40)  # Hauteur limitée pour les grandes sections

            # Poignée gauche (milieu du bord gauche)
            left_handle_x = screen_x
            left_handle_y = screen_y + height / 2
            pygame.draw.rect(surface, WHITE,
                           (left_handle_x - handle_size/2, left_handle_y - handle_height/2,
                            handle_size, handle_height))
            pygame.draw.rect(surface, CYAN,
                           (left_handle_x - handle_size/2 + 1, left_handle_y - handle_height/2 + 1,
                            handle_size - 2, handle_height - 2))

            # Poignée droite (milieu du bord droit)
            right_handle_x = screen_x + width
            right_handle_y = screen_y + height / 2
            pygame.draw.rect(surface, WHITE,
                           (right_handle_x - handle_size/2, right_handle_y - handle_height/2,
                            handle_size, handle_height))
            pygame.draw.rect(surface, CYAN,
                           (right_handle_x - handle_size/2 + 1, right_handle_y - handle_height/2 + 1,
                            handle_size - 2, handle_height - 2))
        else:
            # Pour les autres éléments, afficher des poignées aux coins
            handles = [
                (screen_x, screen_y),  # Top-left
                (screen_x + width, screen_y),  # Top-right
                (screen_x, screen_y + height),  # Bottom-left
                (screen_x + width, screen_y + height)  # Bottom-right
            ]

            for handle_x, handle_y in handles:
                pygame.draw.circle(surface, WHITE, (int(handle_x), int(handle_y)), 4)
                pygame.draw.circle(surface, CYAN, (int(handle_x), int(handle_y)), 3)

        # Afficher la position et la taille
        if element.type == "GroundSection":
            num_tiles = round(element.width / 403)
            info_text = f"({int(element.x)}, {int(element.y)}) - {int(element.width)}x{int(element.height)} ({num_tiles} tuile{'s' if num_tiles > 1 else ''})"
        else:
            info_text = f"({int(element.x)}, {int(element.y)}) - {int(element.width)}x{int(element.height)}"
        info_surface = self.tiny_font.render(info_text, True, CYAN)
        surface.blit(info_surface, (screen_x, screen_y - 15))

    def draw_alignment_lines(self, surface):
        """Dessine les lignes d'alignement (style PowerPoint)"""
        # Couleur magenta/rose pour les lignes d'alignement
        ALIGN_COLOR = (255, 0, 255)

        for line_type, coord in self.alignment_lines:
            if line_type == 'v':  # Ligne verticale
                # Convertir la coordonnée X du niveau en coordonnées écran
                world_x = coord + self.level_offset_x
                screen_x, _ = self.world_to_screen(world_x, 0)

                # Dessiner une ligne verticale sur toute la hauteur visible
                pygame.draw.line(surface, ALIGN_COLOR,
                               (int(screen_x), 0),
                               (int(screen_x), LEVEL_VIEWPORT_HEIGHT), 1)

            elif line_type == 'h':  # Ligne horizontale
                # Convertir la coordonnée Y du niveau en coordonnées écran
                world_y = coord + self.level_offset_y
                _, screen_y = self.world_to_screen(0, world_y)

                # Dessiner une ligne horizontale sur toute la largeur visible
                pygame.draw.line(surface, ALIGN_COLOR,
                               (0, int(screen_y)),
                               (LEVEL_VIEWPORT_WIDTH, int(screen_y)), 1)

    def draw_sidebar(self):
        """Dessine la sidebar avec les éléments disponibles"""
        # Fond
        sidebar_rect = pygame.Rect(0, 0, self.sidebar_width, SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, (40, 40, 50), sidebar_rect)
        pygame.draw.line(self.screen, BLACK,
                        (self.sidebar_width, 0),
                        (self.sidebar_width, SCREEN_HEIGHT), 2)

        # Titre
        title = self.font.render("Elements", True, WHITE)
        self.screen.blit(title, (10, 10))

        # Sous-titre avec mode
        mode_text = f"Mode: {self.mode.upper()}"
        mode_surface = self.small_font.render(mode_text, True, YELLOW)
        self.screen.blit(mode_surface, (10, 40))

        # Liste des éléments
        item_height = 40
        start_y = 100

        for i, (element_type, data) in enumerate(ELEMENT_TYPES.items()):
            item_y = start_y + i * item_height
            item_rect = pygame.Rect(5, item_y, self.sidebar_width - 10, item_height - 5)

            # Couleur de fond
            if element_type == self.selected_type:
                pygame.draw.rect(self.screen, (60, 60, 100), item_rect)
            else:
                pygame.draw.rect(self.screen, (50, 50, 60), item_rect)

            pygame.draw.rect(self.screen, BLACK, item_rect, 1)

            # Carré de couleur
            color_rect = pygame.Rect(10, item_y + 5, 30, 30)
            pygame.draw.rect(self.screen, data["color"], color_rect)
            pygame.draw.rect(self.screen, BLACK, color_rect, 1)

            # Icône
            icon_text = self.font.render(data["icon"], True, WHITE)
            icon_rect = icon_text.get_rect(center=color_rect.center)
            self.screen.blit(icon_text, icon_rect)

            # Nom
            name_text = self.small_font.render(element_type, True, WHITE)
            self.screen.blit(name_text, (50, item_y + 12))

    def draw_properties_panel(self):
        """Dessine le panneau de propriétés"""
        panel_x = SCREEN_WIDTH - self.properties_panel_width
        panel_rect = pygame.Rect(panel_x, 0, self.properties_panel_width, SCREEN_HEIGHT)

        # Fond
        pygame.draw.rect(self.screen, (40, 40, 50), panel_rect)
        pygame.draw.line(self.screen, BLACK, (panel_x, 0), (panel_x, SCREEN_HEIGHT), 2)

        # Titre
        title = self.font.render("Properties", True, WHITE)
        self.screen.blit(title, (panel_x + 10, 10))

        # Ligne sous le titre
        pygame.draw.line(self.screen, GRAY, (panel_x + 10, 40), (SCREEN_WIDTH - 10, 40), 1)

        if not self.selected_element:
            no_selection = self.small_font.render("No element selected", True, GRAY)
            self.screen.blit(no_selection, (panel_x + 10, 55))
            return

        # Afficher le type d'élément (plus visible)
        type_label = self.tiny_font.render("TYPE:", True, GRAY)
        self.screen.blit(type_label, (panel_x + 10, 50))

        type_text = self.selected_element.type
        type_surface = self.font.render(type_text, True, CYAN)
        self.screen.blit(type_surface, (panel_x + 10, 65))

        # Position et taille
        pos_label = self.tiny_font.render("POSITION:", True, GRAY)
        self.screen.blit(pos_label, (panel_x + 10, 95))

        pos_text = f"X: {int(self.selected_element.x)}  Y: {int(self.selected_element.y)}"
        pos_surface = self.small_font.render(pos_text, True, WHITE)
        self.screen.blit(pos_surface, (panel_x + 10, 110))

        size_label = self.tiny_font.render("SIZE:", True, GRAY)
        self.screen.blit(size_label, (panel_x + 10, 135))

        size_text = f"W: {int(self.selected_element.width)}  H: {int(self.selected_element.height)}"
        size_surface = self.small_font.render(size_text, True, WHITE)
        self.screen.blit(size_surface, (panel_x + 10, 150))

        # Séparateur
        pygame.draw.line(self.screen, GRAY, (panel_x + 10, 175), (SCREEN_WIDTH - 10, 175), 1)

        # Propriétés spécifiques selon le type
        prop_y = 185

        if self.selected_element.type == "GroundSection":
            # Variante (hauteur du sol)
            variant_label = self.font.render("Variant:", True, YELLOW)
            self.screen.blit(variant_label, (panel_x + 10, prop_y))

            current_variant = self.selected_element.params.get("variant", 1)
            button_y = prop_y + 30
            button_width = 90
            button_spacing = 10

            for i in range(1, 4):
                button_x = panel_x + 10 + (i - 1) * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                # Couleur selon si sélectionné
                color = GREEN if i == current_variant else GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                # Texte
                height = GROUND_HEIGHTS[i]
                button_text = f"V{i}"
                text_surface = self.small_font.render(button_text, True, BLACK)
                text_rect = text_surface.get_rect(center=(button_rect.centerx, button_rect.centery - 5))
                self.screen.blit(text_surface, text_rect)

                # Hauteur en petit
                height_text = f"({height}px)"
                height_surface = self.tiny_font.render(height_text, True, BLACK)
                height_rect = height_surface.get_rect(center=(button_rect.centerx, button_rect.centery + 8))
                self.screen.blit(height_surface, height_rect)

            # Niveau de pollution
            prop_y += 90
            pollution_label = self.font.render("Pollution:", True, YELLOW)
            self.screen.blit(pollution_label, (panel_x + 10, prop_y))

            current_polluted = self.selected_element.params.get("polluted", "clean")
            pollution_button_y = prop_y + 30
            pollution_options = ["clean", "midPolluted", "polluted"]
            pollution_btn_width = 100
            pollution_btn_spacing = 8

            for i, pollution_level in enumerate(pollution_options):
                button_x = panel_x + 10 + i * (pollution_btn_width + pollution_btn_spacing)
                button_rect = pygame.Rect(button_x, pollution_button_y, pollution_btn_width, 35)

                # Couleur selon si sélectionné
                if pollution_level == current_polluted:
                    color = GREEN
                else:
                    color = GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                # Texte
                display_text = pollution_level[:6] if len(pollution_level) > 6 else pollution_level
                text_surface = self.small_font.render(display_text, True, BLACK)
                text_rect = text_surface.get_rect(center=button_rect.center)
                self.screen.blit(text_surface, text_rect)

            # Cases à cocher pour les bordures
            prop_y += 90
            borders_label = self.font.render("Borders:", True, YELLOW)
            self.screen.blit(borders_label, (panel_x + 10, prop_y))
            prop_y += 30

            checkboxes = [
                ("has_left", "Left Border"),
                ("has_left_omen", "Left Omen"),
                ("has_right", "Right Border"),
                ("has_right_omen", "Right Omen")
            ]

            for param_name, label in checkboxes:
                checked = self.selected_element.params.get(param_name, False)

                # Case à cocher
                checkbox_rect = pygame.Rect(panel_x + 15, prop_y, 20, 20)
                pygame.draw.rect(self.screen, WHITE, checkbox_rect, 2)

                if checked:
                    # Croix
                    pygame.draw.line(self.screen, GREEN,
                                   (checkbox_rect.left + 3, checkbox_rect.top + 3),
                                   (checkbox_rect.right - 3, checkbox_rect.bottom - 3), 3)
                    pygame.draw.line(self.screen, GREEN,
                                   (checkbox_rect.right - 3, checkbox_rect.top + 3),
                                   (checkbox_rect.left + 3, checkbox_rect.bottom - 3), 3)

                # Label
                label_surface = self.small_font.render(label, True, WHITE)
                self.screen.blit(label_surface, (panel_x + 45, prop_y))

                prop_y += 30

        elif self.selected_element.type == "Brick":
            # Version de la brique
            version_label = self.font.render("Version:", True, YELLOW)
            self.screen.blit(version_label, (panel_x + 10, prop_y))

            current_version = self.selected_element.params.get("version", 1)
            button_y = prop_y + 30
            button_width = 120
            button_spacing = 15

            for i in range(1, 3):
                button_x = panel_x + 10 + (i - 1) * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                color = GREEN if i == current_version else GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                button_text = f"Version {i}"
                text_surface = self.small_font.render(button_text, True, BLACK)
                text_rect = text_surface.get_rect(center=button_rect.center)
                self.screen.blit(text_surface, text_rect)

        elif self.selected_element.type == "LuckyCrousty":
            # Type de crousty (Random, Power, Vitesse, Vie)
            type_label = self.font.render("Crousty Type:", True, YELLOW)
            self.screen.blit(type_label, (panel_x + 10, prop_y))

            current_type = self.selected_element.params.get("forced_type", None)
            button_y = prop_y + 30
            button_width = 75
            button_spacing = 5

            # Options: None (Random), 1 (Power), 2 (Vitesse), 3 (Vie)
            options = [(None, "Random"), (1, "Power"), (2, "Vitesse"), (3, "Vie")]

            for i, (value, label) in enumerate(options):
                button_x = panel_x + 10 + i * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                color = GREEN if value == current_type else GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                text_surface = self.small_font.render(label, True, BLACK)
                text_rect = text_surface.get_rect(center=button_rect.center)
                self.screen.blit(text_surface, text_rect)

            # Description du type sélectionné
            prop_y += 80
            descriptions = {
                None: "Drops a random Crousty item",
                1: "Drops Power (shoot projectiles)",
                2: "Drops Vitesse (double speed)",
                3: "Drops Vie (extra life)"
            }
            desc_text = descriptions.get(current_type, "")
            desc_surface = self.tiny_font.render(desc_text, True, LIGHT_GRAY)
            self.screen.blit(desc_surface, (panel_x + 10, prop_y))

        elif self.selected_element.type == "Cloud":
            # Version du nuage (1, 2 ou 3)
            version_label = self.font.render("Version:", True, YELLOW)
            self.screen.blit(version_label, (panel_x + 10, prop_y))

            current_version = self.selected_element.params.get("version", 1)
            button_y = prop_y + 30
            button_width = 90
            button_spacing = 10

            for i in range(1, 4):
                button_x = panel_x + 10 + (i - 1) * (button_width + button_spacing)
                button_rect = pygame.Rect(button_x, button_y, button_width, 35)

                color = GREEN if i == current_version else GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                button_text = f"V{i}"
                text_surface = self.small_font.render(button_text, True, BLACK)
                text_rect = text_surface.get_rect(center=button_rect.center)
                self.screen.blit(text_surface, text_rect)

            # Pollution du nuage (state: clean, midPolluted, polluted)
            prop_y += 80
            pollution_label = self.font.render("Pollution:", True, YELLOW)
            self.screen.blit(pollution_label, (panel_x + 10, prop_y))

            current_state = self.selected_element.params.get("state", "clean")
            pollution_options = ["clean", "midPolluted", "polluted"]
            pollution_btn_y = prop_y + 30
            pollution_btn_width = 90
            pollution_spacing = 10

            for idx, state in enumerate(pollution_options):
                btn_x = panel_x + 10 + idx * (pollution_btn_width + pollution_spacing)
                btn_rect = pygame.Rect(btn_x, pollution_btn_y, pollution_btn_width, 35)

                color = GREEN if state == current_state else GRAY
                pygame.draw.rect(self.screen, color, btn_rect)
                pygame.draw.rect(self.screen, BLACK, btn_rect, 2)

                # Texte raccourci pour affichage
                display_text = state[:6] if len(state) > 6 else state
                text_surface = self.small_font.render(display_text, True, BLACK)
                text_rect = text_surface.get_rect(center=btn_rect.center)
                self.screen.blit(text_surface, text_rect)

            # Case à cocher is_obstacle
            prop_y += 80
            obstacle_label = self.font.render("Collision:", True, YELLOW)
            self.screen.blit(obstacle_label, (panel_x + 10, prop_y))
            prop_y += 30

            is_obstacle = self.selected_element.params.get("is_obstacle", False)

            checkbox_rect = pygame.Rect(panel_x + 15, prop_y, 20, 20)
            pygame.draw.rect(self.screen, WHITE, checkbox_rect, 2)

            if is_obstacle:
                pygame.draw.line(self.screen, GREEN,
                               (checkbox_rect.left + 3, checkbox_rect.top + 3),
                               (checkbox_rect.right - 3, checkbox_rect.bottom - 3), 3)
                pygame.draw.line(self.screen, GREEN,
                               (checkbox_rect.right - 3, checkbox_rect.top + 3),
                               (checkbox_rect.left + 3, checkbox_rect.bottom - 3), 3)

            label_surface = self.small_font.render("Is Obstacle (collision)", True, WHITE)
            self.screen.blit(label_surface, (panel_x + 45, prop_y))

        elif self.selected_element.type == "Ladder":
            # Case à cocher is_top
            ladder_label = self.font.render("Platform:", True, YELLOW)
            self.screen.blit(ladder_label, (panel_x + 10, prop_y))
            prop_y += 30

            is_top = self.selected_element.params.get("is_top", False)

            checkbox_rect = pygame.Rect(panel_x + 15, prop_y, 20, 20)
            pygame.draw.rect(self.screen, WHITE, checkbox_rect, 2)

            if is_top:
                pygame.draw.line(self.screen, GREEN,
                               (checkbox_rect.left + 3, checkbox_rect.top + 3),
                               (checkbox_rect.right - 3, checkbox_rect.bottom - 3), 3)
                pygame.draw.line(self.screen, GREEN,
                               (checkbox_rect.right - 3, checkbox_rect.top + 3),
                               (checkbox_rect.left + 3, checkbox_rect.bottom - 3), 3)

            label_surface = self.small_font.render("Is Top (Platform)", True, WHITE)
            self.screen.blit(label_surface, (panel_x + 45, prop_y))

        elif self.selected_element.type == "MobilePlatform":
            # Type de mouvement
            movement_label = self.font.render("Movement:", True, YELLOW)
            self.screen.blit(movement_label, (panel_x + 10, prop_y))

            current_type = self.selected_element.params.get("type_mouvement", "horizontal")
            button_y = prop_y + 30
            button_width = 150

            types = ["horizontal", "vertical"]
            for i, movement_type in enumerate(types):
                button_x = panel_x + 10
                button_y_pos = button_y + i * 45
                button_rect = pygame.Rect(button_x, button_y_pos, button_width, 35)

                color = GREEN if movement_type == current_type else GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                button_text = movement_type.capitalize()
                text_surface = self.small_font.render(button_text, True, BLACK)
                text_rect = text_surface.get_rect(center=button_rect.center)
                self.screen.blit(text_surface, text_rect)

            # Cible (destination)
            prop_y += 120
            cible_label = self.font.render("Target:", True, YELLOW)
            self.screen.blit(cible_label, (panel_x + 10, prop_y))
            prop_y += 25

            cible = self.selected_element.params.get("cible", self.selected_element.x + 500)

            # Afficher la valeur actuelle
            coord_type = "X" if current_type == "horizontal" else "Y"
            cible_text = self.small_font.render(f"{coord_type}: {int(cible)} px", True, WHITE)
            self.screen.blit(cible_text, (panel_x + 15, prop_y))

            # Boutons pour ajuster la cible
            prop_y += 25
            adjust_label = self.tiny_font.render("Adjust target:", True, GRAY)
            self.screen.blit(adjust_label, (panel_x + 15, prop_y))
            prop_y += 20

            # Boutons -100, -50, +50, +100
            adjustments = [(-100, "-100"), (-50, "-50"), (50, "+50"), (100, "+100")]
            btn_width = 70
            btn_spacing = 5

            for idx, (delta, label_text) in enumerate(adjustments):
                row = idx // 2
                col = idx % 2
                btn_x = panel_x + 15 + col * (btn_width + btn_spacing)
                btn_y = prop_y + row * 30
                btn_rect = pygame.Rect(btn_x, btn_y, btn_width, 25)

                pygame.draw.rect(self.screen, BLUE, btn_rect)
                pygame.draw.rect(self.screen, BLACK, btn_rect, 1)

                btn_text = self.tiny_font.render(label_text, True, WHITE)
                btn_text_rect = btn_text.get_rect(center=btn_rect.center)
                self.screen.blit(btn_text, btn_text_rect)

        elif self.selected_element.type == "Bin":
            # Intervalle de tir
            interval_label = self.font.render("Shoot Interval:", True, YELLOW)
            self.screen.blit(interval_label, (panel_x + 10, prop_y))
            prop_y += 25

            interval = self.selected_element.params.get("shoot_interval_seconds", 1.5)
            interval_text = self.small_font.render(f"{interval} seconds", True, WHITE)
            self.screen.blit(interval_text, (panel_x + 15, prop_y))

        elif self.selected_element.type == "BinTruck":
            # Scène suivante (next_scene)
            scene_label = self.font.render("Next Scene:", True, YELLOW)
            self.screen.blit(scene_label, (panel_x + 10, prop_y))

            current_scene = self.selected_element.params.get("next_scene", "afterLvl1_cutscene")
            button_y = prop_y + 30
            button_width = 140
            button_height = 30
            button_spacing = 5

            # Options de scènes disponibles
            scene_options = [
                ("afterLvl1_cutscene", "After Lvl1"),
                ("afterLvl2_cutscene", "After Lvl2"),
                ("ending_cutscene", "Ending"),
            ]

            for i, (scene_value, label) in enumerate(scene_options):
                button_x = panel_x + 10
                btn_y = button_y + i * (button_height + button_spacing)
                button_rect = pygame.Rect(button_x, btn_y, button_width, button_height)

                color = GREEN if scene_value == current_scene else GRAY
                pygame.draw.rect(self.screen, color, button_rect)
                pygame.draw.rect(self.screen, BLACK, button_rect, 2)

                text_surface = self.small_font.render(label, True, BLACK)
                text_rect = text_surface.get_rect(center=button_rect.center)
                self.screen.blit(text_surface, text_rect)

    def draw_toolbar(self):
        """Dessine la toolbar avec les boutons"""
        # Fond
        toolbar_rect = pygame.Rect(self.sidebar_width, 0,
                                  SCREEN_WIDTH - self.sidebar_width,
                                  self.toolbar_height)
        pygame.draw.rect(self.screen, (40, 40, 50), toolbar_rect)
        pygame.draw.line(self.screen, BLACK,
                        (self.sidebar_width, self.toolbar_height),
                        (SCREEN_WIDTH, self.toolbar_height), 2)

        # Boutons
        button_width = 100
        button_height = 40
        button_spacing = 10
        start_x = self.sidebar_width + 10
        start_y = 10

        # Couleur du bouton pollution selon le niveau
        pollution_colors = {
            "polluted": (150, 100, 100),
            "midPolluted": (150, 150, 100),
            "clean": (100, 150, 100)
        }
        pollution_color = pollution_colors.get(self.level_pollution, GRAY)

        buttons = [
            ("Save", GREEN),
            ("Load", BLUE),
            ("Export", ORANGE),
            ("New", YELLOW),
            ("Settings", GRAY),
            (f"Poll: {self.level_pollution[:6]}", pollution_color)
        ]

        for i, (label, color) in enumerate(buttons):
            button_x = start_x + i * (button_width + button_spacing)
            button_rect = pygame.Rect(button_x, start_y, button_width, button_height)

            pygame.draw.rect(self.screen, color, button_rect)
            pygame.draw.rect(self.screen, BLACK, button_rect, 2)

            text = self.small_font.render(label, True, BLACK)
            text_rect = text.get_rect(center=button_rect.center)
            self.screen.blit(text, text_rect)

    def draw_info(self):
        """Dessine les informations en bas de l'écran"""
        info_y = SCREEN_HEIGHT - 80

        # Zoom
        zoom_text = f"Zoom: {self.zoom:.2f}x"
        zoom_surface = self.small_font.render(zoom_text, True, WHITE)
        self.screen.blit(zoom_surface, (self.sidebar_width + 10, info_y))

        # Grille
        grid_text = f"Grid: {'ON' if self.show_grid else 'OFF'} | Snap: {'ON' if self.snap_to_grid else 'OFF'}"
        grid_surface = self.small_font.render(grid_text, True, WHITE)
        self.screen.blit(grid_surface, (self.sidebar_width + 150, info_y))

        # Position de la caméra
        cam_text = f"Camera: ({int(self.camera_x)}, {int(self.camera_y)})"
        cam_surface = self.small_font.render(cam_text, True, WHITE)
        self.screen.blit(cam_surface, (self.sidebar_width + 400, info_y))

        # Nombre d'éléments et niveau de pollution
        count_text = f"Elements: {len(self.elements)} | Ground: {len(self.ground_sections)} | Pollution: {self.level_pollution}"
        count_surface = self.small_font.render(count_text, True, WHITE)
        self.screen.blit(count_surface, (self.sidebar_width + 600, info_y))

        # Sélection multiple
        if len(self.multi_selection) > 1:
            multi_text = f"Selected: {len(self.multi_selection)} elements"
            multi_surface = self.small_font.render(multi_text, True, CYAN)
            self.screen.blit(multi_surface, (self.sidebar_width + 900, info_y))

    def draw_shortcuts(self):
        """Dessine tous les raccourcis clavier disponibles"""
        shortcuts_y = SCREEN_HEIGHT - 55

        shortcuts = [
            ("F1", "Place"),
            ("F2", "Props"),
            ("F3", "Edit"),
            ("F4", "Select"),
            ("G", "Grid"),
            ("N", "Snap"),
            ("Alt+Drag", "Align"),
            ("Del", "Delete"),
            ("Ctrl+D", "Dup"),
            ("Shift+Click", "Multi"),
        ]

        shortcuts2 = [
            ("Ctrl+S", "Save"),
            ("Ctrl+O", "Load"),
            ("Ctrl+E", "Export"),
            ("L/R/T/B", "Align"),
            ("H/V", "Distribute"),
            ("Arrows", "Camera"),
            ("Right Click", "Pan Camera"),
            ("Ctrl+Wheel", "Zoom"),
        ]

        # Première ligne
        x_offset = self.sidebar_width + 10
        for shortcut, description in shortcuts:
            shortcut_text = f"{shortcut}: {description}"
            shortcut_surface = self.tiny_font.render(shortcut_text, True, LIGHT_GRAY)
            self.screen.blit(shortcut_surface, (x_offset, shortcuts_y))
            x_offset += shortcut_surface.get_width() + 12

        # Deuxième ligne
        x_offset = self.sidebar_width + 10
        for shortcut, description in shortcuts2:
            shortcut_text = f"{shortcut}: {description}"
            shortcut_surface = self.tiny_font.render(shortcut_text, True, LIGHT_GRAY)
            self.screen.blit(shortcut_surface, (x_offset, shortcuts_y + 18))
            x_offset += shortcut_surface.get_width() + 12

    def save_level(self):
        """Sauvegarde le niveau au format JSON"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if not filename:
            return

        data = {
            "level_width": self.level_width,
            "level_height": self.level_height,
            "level_pollution": self.level_pollution,
            "elements": [
                {
                    "type": el.type,
                    "x": el.x,
                    "y": el.y,
                    "width": el.width,
                    "height": el.height,
                    "params": el.params
                }
                for el in self.elements
            ],
            "ground_sections": [
                {
                    "type": "GroundSection",
                    "x": sec.x,
                    "y": sec.y,
                    "width": sec.width,
                    "height": sec.height,
                    "params": sec.params
                }
                for sec in self.ground_sections
            ]
        }

        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)

        messagebox.showinfo("Success", f"Level saved to {filename}")

    def load_level(self):
        """Charge un niveau depuis un fichier JSON"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if not filename:
            return

        try:
            with open(filename, 'r') as f:
                data = json.load(f)

            self.level_width = data.get("level_width", 6000)
            self.level_height = data.get("level_height", 3000)
            self.level_pollution = data.get("level_pollution", "polluted")

            self.elements = []
            for el_data in data.get("elements", []):
                element = LevelElement(
                    el_data["type"],
                    el_data["x"],
                    el_data["y"],
                    el_data.get("params", {})
                )
                element.width = el_data.get("width", element.width)
                element.height = el_data.get("height", element.height)
                self.elements.append(element)

            self.ground_sections = []
            for sec_data in data.get("ground_sections", []):
                section = LevelElement(
                    "GroundSection",
                    sec_data["x"],
                    sec_data["y"],
                    sec_data.get("params", {})
                )
                section.width = sec_data.get("width", section.width)
                section.height = sec_data.get("height", section.height)
                self.ground_sections.append(section)

            messagebox.showinfo("Success", f"Level loaded from {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load level:\n{str(e)}")

    def export_code(self):
        """Exporte le niveau sous forme de code Python"""
        # Demander le nom du niveau
        level_name = simpledialog.askstring(
            "Level Name",
            "Enter the level class name:",
            initialvalue="Level1"
        )

        if not level_name:
            return

        # Valider et formater le nom (PascalCase, sans espaces ni caractères spéciaux)
        # Garder uniquement les caractères alphanumériques
        level_name = ''.join(c for c in level_name if c.isalnum() or c == '_')
        if not level_name:
            level_name = "GeneratedLevel"
        # S'assurer que le premier caractère est une lettre majuscule
        if level_name[0].isdigit():
            level_name = "Level" + level_name
        level_name = level_name[0].upper() + level_name[1:]

        filename = filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")],
            initialfile=f"{level_name.lower()}.py"
        )

        if not filename:
            return

        code = self.generate_level_code(level_name)

        with open(filename, 'w') as f:
            f.write(code)

        messagebox.showinfo("Success", f"Level '{level_name}' exported to {filename}")

    def generate_level_code(self, level_name="GeneratedLevel"):
        """Génère le code Python du niveau"""
        # Trier les éléments par position Y (du haut vers le bas)
        sorted_elements = sorted(self.elements, key=lambda el: (el.y, el.x))
        sorted_grounds = sorted(self.ground_sections, key=lambda sec: sec.x)

        # Trouver le joueur
        player_element = None
        for el in sorted_elements:
            if el.type == "Player":
                player_element = el
                break

        code_lines = [
            "# -*- coding: utf-8 -*-",
            "from src.scenes.levels.base_level import BaseLevelScene",
            "from src.components.player import Player",
            "from src.components.game_elements import *",
            "from src.components.enemy import *",
            "from src.utils.functions import *",
            "",
            "",
            f"class {level_name}(BaseLevelScene):",
            "    def __init__(self, game):",
            "        super().__init__(game)",
            "",
            f"        self.level_width = {self.level_width}",
            f"        self.level_height = {self.level_height}",
            "",
            "        # --- Sol dynamique : liste de sections (start_x, end_x, variante) ---",
            "        self.ground_sections = build_ground_sections(self.level_height, ["
        ]

        # Générer les sections de sol
        for section in sorted_grounds:
            params = section.params
            # Calculer start_x, end_x depuis x et width
            start_x = int(section.x)
            end_x = int(section.x + section.width)

            # Calculer bottom_y : convertir Y du système cartésien vers pygame
            # Dans le builder, Y=0 est en bas. Dans pygame, Y=0 est en haut.
            # bottom_y en pygame = level_height - section.y (où section.y est le bas dans le builder)
            bottom_y = int(self.level_height - section.y)

            # Si le sol est au niveau par défaut (en bas, Y=0 dans le builder), on n'inclut pas bottom_y
            if section.y == 0:
                code_lines.append(
                    f"            dict(start_x={start_x}, end_x={end_x}, "
                    f"variant={params.get('variant', 1)}, "
                    f"polluted=\"{params.get('polluted', 'clean')}\", "
                    f"has_left={params.get('has_left', True)}, "
                    f"has_left_omen={params.get('has_left_omen', False)}, "
                    f"has_right={params.get('has_right', True)}, "
                    f"has_right_omen={params.get('has_right_omen', False)}),"
                )
            else:
                code_lines.append(
                    f"            dict(start_x={start_x}, end_x={end_x}, "
                    f"variant={params.get('variant', 1)}, "
                    f"polluted=\"{params.get('polluted', 'clean')}\", "
                    f"has_left={params.get('has_left', True)}, "
                    f"has_left_omen={params.get('has_left_omen', False)}, "
                    f"has_right={params.get('has_right', True)}, "
                    f"has_right_omen={params.get('has_right_omen', False)}, "
                    f"bottom_y={bottom_y}),"
                )

        code_lines.append("        ])")
        code_lines.append("")

        # Référencer les ground_y
        if sorted_grounds:
            for i in range(len(sorted_grounds)):
                code_lines.append(f"        ground{i+1}_y = self.ground_sections[{i}].ground_y")
            code_lines.append("")

        # Séparer les ennemis des autres éléments
        enemies = []
        regular_elements = []
        mobile_platforms = []
        bin_truck_element = None

        for element in sorted_elements:
            if element.type == "Player":
                continue  # Skip player, traité séparément
            elif element.type in ["Fish", "Bin_Move", "Bin"]:
                enemies.append(element)
            elif element.type == "MobilePlatform":
                mobile_platforms.append(element)
            elif element.type == "BinTruck":
                bin_truck_element = element  # Un seul BinTruck par niveau
            else:
                regular_elements.append(element)

        # Générer les éléments
        code_lines.append("        self.elements = [")
        for element in regular_elements:
            code_lines.append(self._generate_element_code(element))
        code_lines.append("        ]")
        code_lines.append("")

        # Plateformes mobiles
        if mobile_platforms:
            code_lines.append("        platform_solids = build_solid_rects(self.elements)")
            code_lines.append("        mobiles_platforms = [")

            for platform in mobile_platforms:
                code_lines.append(self._generate_mobile_platform_code(platform))

            code_lines.append("        ]")
            code_lines.append("        for mobile_platform in mobiles_platforms:")
            code_lines.append("            self.elements.append(mobile_platform)")
            code_lines.append("")

        # BinTruck de fin de niveau (avant setup_level_common pour être inclus dans solid_rects)
        if bin_truck_element:
            truck_x = int(bin_truck_element.x)
            truck_y = int(self.level_height - bin_truck_element.y)
            next_scene = bin_truck_element.params.get("next_scene", "afterLvl1_cutscene")
            code_lines.append("        # --- Camion poubelle de fin de niveau (obstacle solide) ---")
            code_lines.append(f"        self.bin_truck = BinTruck(x={truck_x}, bottom_y={truck_y})")
            code_lines.append(f"        self.next_scene = \"{next_scene}\"")
            code_lines.append("")

        # Utiliser setup_level_common() au lieu de construire manuellement
        code_lines.append("        # --- Listes de collision construites automatiquement ---")
        code_lines.append("        self.setup_level_common()")
        code_lines.append("")

        # Joueur
        if player_element:
            player_x = int(player_element.x)
            # Convertir Y du système cartésien (Y=0 en bas) vers pygame (Y=0 en haut)
            player_y = int(self.level_height - player_element.y)
            code_lines.append("        # --- Joueur ---")
            code_lines.append(f"        self.player = Player(start_x={player_x}, ground_y={player_y})")
        else:
            # Par défaut si pas de Player placé
            if sorted_grounds:
                # ground_y du GroundSection est déjà en coordonnées pygame
                player_y = int(self.level_height - sorted_grounds[0].y)
            else:
                player_y = self.level_height - 100
            code_lines.append("        # --- Joueur ---")
            code_lines.append(f"        self.player = Player(start_x=50, ground_y={int(player_y)})")

        code_lines.append("")

        # Configuration du comportement standard
        code_lines.extend([
            "        # Config du comportement standard géré par BaseLevelScene.",
            "        self.show_progress_bar = True",
            "        self.track_last_ground_position = True",
            "        self.fall_respawn_enabled = True",
            "        self.auto_game_over_enabled = False",
            ""
        ])

        # Ennemis (toujours créer la liste, même si vide)
        code_lines.append("        # --- Ennemis ---")
        if enemies:
            code_lines.append("        self.enemies = [")
            for enemy in enemies:
                code_lines.append(self._generate_enemy_code(enemy))
            code_lines.append("        ]")
        else:
            code_lines.append("        self.enemies = []")

        code_lines.append("")

        # Sauvegarde de la dernière position
        if player_element:
            player_x = int(player_element.x)
            # Convertir Y du système cartésien (Y=0 en bas) vers pygame (Y=0 en haut)
            player_y = int(self.level_height - player_element.y)
            code_lines.append("        # --- Sauvegarde de la dernière position (pour respawn après chute) ---")
            code_lines.append(f"        self.last_ground_position = ({player_x}, {player_y})")
        else:
            if sorted_grounds:
                player_y = int(self.level_height - sorted_grounds[0].y)
            else:
                player_y = self.level_height - 100
            code_lines.append("        # --- Sauvegarde de la dernière position (pour respawn après chute) ---")
            code_lines.append(f"        self.last_ground_position = (50, {int(player_y)})")

        code_lines.append("")

        # Méthode pour le niveau de pollution
        code_lines.append(f"    def get_pollution_level(self):")
        code_lines.append(f"        return \"{self.level_pollution}\"")
        code_lines.append("")

        return "\n".join(code_lines)

    def _generate_element_code(self, element):
        """Génère le code pour un élément spécifique"""
        x = int(element.x)
        # Convertir Y du système cartésien (Y=0 en bas) vers pygame (Y=0 en haut)
        y = int(self.level_height - element.y)

        if element.type == "Ladder":
            is_top = element.params.get("is_top", False)
            return f"            Ladder(x={x}, bottom_y={y}, is_top={is_top}),"

        elif element.type == "Obstacle":
            return f"            Obstacle(x={x}, bottom_y={y}),"

        elif element.type == "Brick":
            version = element.params.get("version", 1)
            return f"            Brick(x={x}, bottom_y={y}, version={version}),"

        elif element.type == "LuckyCrousty":
            forced_type = element.params.get("forced_type", None)
            if forced_type is not None:
                return f"            LuckyCrousty(x={x}, bottom_y={y}, forced_type={forced_type}),"
            else:
                return f"            LuckyCrousty(x={x}, bottom_y={y}),"

        elif element.type == "Cloud":
            version = element.params.get("version", 1)
            state = element.params.get("state", "clean")
            is_obstacle = element.params.get("is_obstacle", False)
            return f"            Cloud(x={x}, bottom_y={y}, version={version}, state=\"{state}\", is_obstacle={is_obstacle}),"

        elif element.type == "BinTruck":
            # BinTruck est traité séparément (pas dans self.elements)
            return f"            # BinTruck est généré séparément comme self.bin_truck"

        return f"            # Unknown element type: {element.type}"

    def _generate_mobile_platform_code(self, platform):
        """Génère le code pour une plateforme mobile"""
        x = int(platform.x)
        # Convertir Y du système cartésien (Y=0 en bas) vers pygame (Y=0 en haut)
        y = int(self.level_height - platform.y)
        type_mouvement = platform.params.get("type_mouvement", "horizontal")
        cible_value = platform.params.get("cible", x + 500)
        # Convertir la cible Y si mouvement vertical
        if type_mouvement == "vertical":
            cible = int(self.level_height - cible_value)
        else:
            cible = int(cible_value)

        return (f"            MobilePlatform(all_solids=platform_solids + self.ground_sections, "
                f"x={x}, bottom_y={y}, type_mouvement=\"{type_mouvement}\", cible={cible}),")

    def _generate_enemy_code(self, enemy):
        """Génère le code pour un ennemi"""
        x = int(enemy.x)
        # Convertir Y du système cartésien (Y=0 en bas) vers pygame (Y=0 en haut)
        y = int(self.level_height - enemy.y)

        if enemy.type == "Fish":
            return f"            Fish(start_x={x}, ground_y={y}),"

        elif enemy.type == "Bin_Move":
            return f"            Bin_Move(start_x={x}, ground_y={y}),"

        elif enemy.type == "Bin":
            interval = enemy.params.get("shoot_interval_seconds", 1.5)
            return f"            Bin(start_x={x}, ground_y={y}, shoot_interval_seconds={interval}),"

        return f"            # Unknown enemy type: {enemy.type}"

    def new_level(self):
        """Crée un nouveau niveau vide"""
        if messagebox.askyesno("New Level", "Create a new level? Current level will be lost if not saved."):
            self.elements = []
            self.ground_sections = []
            self.selected_element = None
            self.multi_selection = []
            self.camera_x = 0
            self.camera_y = 0

    def edit_level_settings(self):
        """Édite les paramètres du niveau (taille, pollution, etc.)"""
        try:
            width = simpledialog.askinteger("Level Width", "Enter level width:",
                                           initialvalue=self.level_width,
                                           minvalue=800, maxvalue=50000)
            if width:
                self.level_width = width

            height = simpledialog.askinteger("Level Height", "Enter level height:",
                                            initialvalue=self.level_height,
                                            minvalue=600, maxvalue=10000)
            if height:
                self.level_height = height

            # Choix du niveau de pollution
            pollution_options = ["polluted", "midPolluted", "clean"]
            current_index = pollution_options.index(self.level_pollution) if self.level_pollution in pollution_options else 0
            pollution = simpledialog.askstring(
                "Level Pollution",
                "Enter pollution level (polluted, midPolluted, clean):",
                initialvalue=self.level_pollution
            )
            if pollution and pollution in pollution_options:
                self.level_pollution = pollution
        except:
            pass


if __name__ == "__main__":
    builder = LevelBuilder()
    builder.run()