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
    "Fish": {"color": (0, 150, 255), "icon": "F"},
    "Bin_Move": {"color": (100, 200, 100), "icon": "BM"},
    "Bin": {"color": (200, 100, 100), "icon": "BS"},
    "GroundSection": {"color": (100, 200, 50), "icon": "G"}
}

# Tailles EXACTES des éléments (correspondant aux assets réels du jeu)
# Ces valeurs sont basées sur les dimensions réelles des images
DEFAULT_SIZES = {
    "Player": (40, 55),          # Joueur (spawn point)
    "Ladder": (50, 50),          # Échelle
    "Obstacle": (45, 45),        # Bloc indestructible
    "Brick": (45, 17),           # Brique (plus fine)
    "LuckyCrousty": (45, 45),    # Lucky Crousty
    "MobilePlatform": (135, 17), # Plateforme mobile
    "Fish": (50, 35),            # Poisson
    "Bin_Move": (50, 60),        # Poubelle mobile
    "Bin": (50, 60),             # Poubelle qui tire
    "GroundSection": (500, 165)  # Section de sol (variant 1 par défaut)
}

# Hauteurs des variantes de sol (EXACTES depuis le jeu)
GROUND_HEIGHTS = {1: 165, 2: 303, 3: 441}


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
        elif self.type == "MobilePlatform":
            self.params.setdefault("type_mouvement", "horizontal")
            self.params.setdefault("cible", self.x + 500)
        elif self.type == "Bin":
            self.params.setdefault("shoot_interval_seconds", 1.5)
        elif self.type == "GroundSection":
            variant = self.params.get("variant", 1)
            self.params.setdefault("variant", 1)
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

        # Grille
        self.show_grid = True
        self.snap_to_grid = True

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
                # Sélectionner un élément existant
                clicked_element = None

                # Convertir world en coordonnées du niveau
                level_x = world_x - self.level_offset_x
                level_y = world_y - self.level_offset_y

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
        elif event.button == 2 or event.button == 3:
            self.dragging_camera = False

    def handle_mousemotion(self, event):
        """Gère le mouvement de la souris"""
        if hasattr(self, 'dragging_camera') and self.dragging_camera:
            dx = event.pos[0] - self.drag_start[0]
            dy = event.pos[1] - self.drag_start[1]
            self.camera_x = self.camera_start[0] - dx / self.zoom
            self.camera_y = self.camera_start[1] - dy / self.zoom

        elif self.dragging and self.selected_element:
            mouse_x, mouse_y = event.pos
            world_x, world_y = self.screen_to_world(mouse_x, mouse_y)

            # Convertir en coordonnées du niveau
            level_x = world_x - self.level_offset_x
            level_y = world_y - self.level_offset_y

            delta_x = level_x - self.drag_offset[0] - self.selected_element.x
            delta_y = level_y - self.drag_offset[1] - self.selected_element.y

            if self.snap_to_grid:
                new_x = round((level_x - self.drag_offset[0]) / GRID_SIZE) * GRID_SIZE
                new_y = round((level_y - self.drag_offset[1]) / GRID_SIZE) * GRID_SIZE
                delta_x = new_x - self.selected_element.x
                delta_y = new_y - self.selected_element.y

            # Déplacer tous les éléments sélectionnés
            for element in self.multi_selection:
                element.x += delta_x
                element.y += delta_y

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
            ("Settings", self.edit_level_settings)
        ]

        for i, (label, callback) in enumerate(buttons):
            button_x = start_x + i * (button_width + button_spacing)
            button_rect = pygame.Rect(button_x, start_y, button_width, button_height)

            if button_rect.collidepoint(mouse_x, mouse_y):
                callback()
                break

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
            checkbox_y_start = base_prop_y + 120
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

        # Pas de limite : on peut aller partout dans le workspace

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

        # Afficher les infos supplémentaires
        if element.type == "GroundSection" and width > 50:
            variant_text = f"V{element.params.get('variant', 1)}"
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
        info_text = f"({int(element.x)}, {int(element.y)}) - {int(element.width)}x{int(element.height)}"
        info_surface = self.tiny_font.render(info_text, True, CYAN)
        surface.blit(info_surface, (screen_x, screen_y - 15))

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
            cible_text = self.small_font.render(f"{int(cible)} px", True, WHITE)
            self.screen.blit(cible_text, (panel_x + 15, prop_y))

        elif self.selected_element.type == "Bin":
            # Intervalle de tir
            interval_label = self.font.render("Shoot Interval:", True, YELLOW)
            self.screen.blit(interval_label, (panel_x + 10, prop_y))
            prop_y += 25

            interval = self.selected_element.params.get("shoot_interval_seconds", 1.5)
            interval_text = self.small_font.render(f"{interval} seconds", True, WHITE)
            self.screen.blit(interval_text, (panel_x + 15, prop_y))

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

        buttons = [
            ("Save", GREEN),
            ("Load", BLUE),
            ("Export", ORANGE),
            ("New", YELLOW),
            ("Settings", GRAY)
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

        # Nombre d'éléments
        count_text = f"Elements: {len(self.elements)} | Ground: {len(self.ground_sections)}"
        count_surface = self.small_font.render(count_text, True, WHITE)
        self.screen.blit(count_surface, (self.sidebar_width + 650, info_y))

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
        filename = filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")]
        )

        if not filename:
            return

        code = self.generate_level_code()

        with open(filename, 'w') as f:
            f.write(code)

        messagebox.showinfo("Success", f"Level code exported to {filename}")

    def generate_level_code(self):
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
            "from src.scenes.scene import Scene",
            "from src.components.player import Player",
            "from src.components.game_elements import *",
            "from src.components.enemy import *",
            "from src.utils.functions import *",
            "import time",
            "",
            "class GeneratedLevel(Scene):",
            "    def __init__(self, game):",
            "        super().__init__(game)",
            "        self.font = pygame.font.Font(None, 36)",
            "",
            f"        self.level_width = {self.level_width}",
            f"        self.level_height = {self.level_height}",
            "",
            "        # --- Fond ---",
            "        self.background_img = pygame.image.load(",
            "            os.path.join(os.path.dirname(__file__), \"..\", \"..\", \"..\", \"assets\", \"backgrounds\", \"blue.png\")).convert()",
            "        self.background_rect = self.background_img.get_rect(topleft=(0, 0))",
            "",
            "        # --- Sol dynamique ---",
            "        self.ground_sections = build_ground_sections(self.level_height, ["
        ]

        # Générer les sections de sol
        for section in sorted_grounds:
            params = section.params
            # Calculer start_x, end_x depuis x et width
            start_x = int(section.x)
            end_x = int(section.x + section.width)

            code_lines.append(
                f"            dict(start_x={start_x}, end_x={end_x}, "
                f"variant={params.get('variant', 1)}, "
                f"has_left={params.get('has_left', True)}, "
                f"has_left_omen={params.get('has_left_omen', False)}, "
                f"has_right={params.get('has_right', True)}, "
                f"has_right_omen={params.get('has_right_omen', False)}),"
            )

        code_lines.append("        ])")
        code_lines.append("")

        # Référencer les ground_y
        if sorted_grounds:
            code_lines.append("        # Coordonnées Y des sols")
            for i in range(len(sorted_grounds)):
                code_lines.append(f"        ground{i+1}_y = self.ground_sections[{i}].ground_y")
            code_lines.append("")

        # Générer les éléments
        code_lines.append("        # --- Éléments ---")
        code_lines.append("        self.elements = [")

        # Séparer les ennemis des autres éléments
        enemies = []
        regular_elements = []
        mobile_platforms = []

        for element in sorted_elements:
            if element.type == "Player":
                continue  # Skip player, traité séparément
            elif element.type in ["Fish", "Bin_Move", "Bin"]:
                enemies.append(element)
            elif element.type == "MobilePlatform":
                mobile_platforms.append(element)
            else:
                regular_elements.append(element)

        # Éléments réguliers
        for element in regular_elements:
            code_lines.append(self._generate_element_code(element))

        code_lines.append("        ]")
        code_lines.append("")

        # Bricks below IDs
        code_lines.append("        self.bricks_below_ids = {")
        code_lines.append("            id(el.rect) for el in self.elements if isinstance(el, Brick)")
        code_lines.append("        }")
        code_lines.append("")

        # Plateformes mobiles
        if mobile_platforms:
            code_lines.append("        # --- Plateformes mobiles ---")
            code_lines.append("        platform_solids = build_solid_rects(self.elements)")
            code_lines.append("        mobiles_platforms = [")

            for platform in mobile_platforms:
                code_lines.append(self._generate_mobile_platform_code(platform))

            code_lines.append("        ]")
            code_lines.append("        for mobile_platform in mobiles_platforms:")
            code_lines.append("            self.elements.append(mobile_platform)")
            code_lines.append("")

        # Listes de collision
        code_lines.append("        # --- Listes de collision ---")
        code_lines.append("        self.solid_rects = build_ground_collision_rects(self.ground_sections) + build_solid_rects(self.elements)")
        code_lines.append("        self.ladder_rects = build_ladder_rects(self.elements)")
        code_lines.append("        self.top_platforms = build_top_platforms(self.elements)")
        code_lines.append("")

        # Joueur
        if player_element:
            player_x = int(player_element.x)
            player_y = int(player_element.y)
            code_lines.append("        # --- Joueur ---")
            code_lines.append(f"        self.player = Player(start_x={player_x}, ground_y={player_y})")
        else:
            # Par défaut si pas de Player placé
            if sorted_grounds:
                player_y = sorted_grounds[0].y
            else:
                player_y = self.level_height - 100
            code_lines.append("        # --- Joueur ---")
            code_lines.append(f"        self.player = Player(start_x=50, ground_y={int(player_y)})")

        code_lines.append("")

        # Ennemis
        if enemies:
            code_lines.append("        # --- Ennemis ---")
            code_lines.append("        self.enemies = [")

            for enemy in enemies:
                code_lines.append(self._generate_enemy_code(enemy))

            code_lines.append("        ]")
            code_lines.append("        self.enemies_collided = []")
            code_lines.append("")

        # Reste du code (caméra, gestion du temps, etc.)
        code_lines.extend([
            "        # --- Caméra ---",
            "        self.camera_offset_x = 0",
            "        self.camera_offset_y = 0",
            "",
            "        # --- Gestion du Temps ---",
            "        self.time_collide_enemies = 0",
            "        self.time_blinking = 0",
            "",
            "        # --- Gestion des Collisions ---",
            "        self.isEnemyCollision = False",
            "",
            "    # IMPORTANT: Copier les méthodes draw(), update(), handle_events(), enter(), exit()",
            "    # depuis level1.py pour que le niveau fonctionne correctement !",
            "    # Ces méthodes gèrent l'affichage, la physique, les collisions et les événements.",
        ])

        return "\n".join(code_lines)

    def _generate_element_code(self, element):
        """Génère le code pour un élément spécifique"""
        x = int(element.x)
        y = int(element.y)

        if element.type == "Ladder":
            is_top = element.params.get("is_top", False)
            return f"            Ladder(x={x}, bottom_y={y}, is_top={is_top}),"

        elif element.type == "Obstacle":
            return f"            Obstacle(x={x}, bottom_y={y}),"

        elif element.type == "Brick":
            version = element.params.get("version", 1)
            return f"            Brick(x={x}, bottom_y={y}, version={version}),"

        elif element.type == "LuckyCrousty":
            return f"            LuckyCrousty(x={x}, bottom_y={y}),"

        return f"            # Unknown element type: {element.type}"

    def _generate_mobile_platform_code(self, platform):
        """Génère le code pour une plateforme mobile"""
        x = int(platform.x)
        y = int(platform.y)
        type_mouvement = platform.params.get("type_mouvement", "horizontal")
        cible = int(platform.params.get("cible", x + 500))

        return (f"            MobilePlatform(all_solids=platform_solids + self.ground_sections, "
                f"x={x}, bottom_y={y}, type_mouvement=\"{type_mouvement}\", cible={cible}),")

    def _generate_enemy_code(self, enemy):
        """Génère le code pour un ennemi"""
        x = int(enemy.x)
        y = int(enemy.y)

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
        """Édite les paramètres du niveau (taille, etc.)"""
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
        except:
            pass


if __name__ == "__main__":
    builder = LevelBuilder()
    builder.run()
