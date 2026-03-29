import pygame

class TextBox:
    def __init__(self, game, font_size=36):
        self.game = game
        self.base_font_size = font_size
        self.font = pygame.font.Font(None, font_size)
        self.padding = 20  # Marge intérieure pour le texte
        self.margin = 20   # Marge par rapport aux bords de l'écran
        self.bubble_radius = 20  # Rayon pour les coins arrondis des bulles
        self.tail_size = 20  # Taille de la petite pointe de la bulle

    def _draw_rounded_rect(self, surface, rect, color, radius):
        """Dessine un rectangle avec coins arrondis"""
        pygame.draw.rect(surface, color, rect, border_radius=radius)

    def _wrap_text(self, text, font, max_width):
        """Découpe le texte en plusieurs lignes si nécessaire"""
        words = text.split(' ')
        lines = []
        current_line = ""

        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        return lines

    def _render_multiline_text(self, lines, font, color):
        """Rend plusieurs lignes de texte sur une surface"""
        if not lines:
            return pygame.Surface((0, 0), pygame.SRCALPHA)

        line_height = font.get_linesize()
        max_width = max(font.size(line)[0] for line in lines)
        total_height = line_height * len(lines)

        surface = pygame.Surface((max_width, total_height), pygame.SRCALPHA)

        for i, line in enumerate(lines):
            line_surface = font.render(line, True, color)
            # Centrer chaque ligne
            x = (max_width - line_surface.get_width()) // 2
            surface.blit(line_surface, (x, i * line_height))

        return surface

    def _draw_speech_bubble(self, screen, text, position, character_rect=None):
        """Dessine une vraie bulle de dialogue avec une petite pointe pointant vers le personnage"""
        text_color = (50, 50, 50)

        # Calculer la largeur max disponible pour le texte
        max_bubble_width = self.game.screen_width - self.margin * 2 - self.padding * 2

        # Essayer avec la taille de police normale, réduire si nécessaire
        font_size = self.base_font_size
        font = pygame.font.Font(None, font_size)

        # Wrapper le texte
        lines = self._wrap_text(text, font, max_bubble_width)
        text_surface = self._render_multiline_text(lines, font, text_color)

        # Créer la boîte pour le texte
        box_width = text_surface.get_width() + self.padding * 2
        box_height = text_surface.get_height() + self.padding * 2

        # Déterminer la position de la pointe (où elle doit pointer)
        if character_rect:
            tail_target_x = character_rect.centerx
            tail_target_y = character_rect.top
        else:
            # Fallback si pas de character_rect
            if position == 'top_left':
                tail_target_x = self.margin + 50
                tail_target_y = self.game.screen_height // 2
            else:
                tail_target_x = self.game.screen_width - self.margin - 50
                tail_target_y = self.game.screen_height // 2

        # Positionner la bulle au-dessus du personnage
        box_rect = pygame.Rect(0, 0, box_width, box_height)
        box_rect.midbottom = (tail_target_x, tail_target_y - self.tail_size - 5)

        # S'assurer que la bulle ne dépasse pas de l'écran horizontalement
        if box_rect.left < self.margin:
            box_rect.left = self.margin
        if box_rect.right > self.game.screen_width - self.margin:
            box_rect.right = self.game.screen_width - self.margin

        # S'assurer que la bulle ne dépasse pas en haut
        if box_rect.top < self.margin:
            box_rect.top = self.margin

        # Calculer la position de la pointe relative à la bulle
        # La pointe doit pointer vers tail_target_x, tail_target_y
        tail_tip_x = tail_target_x
        tail_tip_y = tail_target_y

        # Points d'attache de la pointe sur le bas de la bulle
        # Limiter la position de la pointe pour qu'elle reste dans la bulle
        tail_attach_x = max(box_rect.left + 30, min(tail_target_x, box_rect.right - 30))

        # Créer une surface pour la bulle avec transparence
        surface_width = box_rect.width + 20
        surface_height = box_rect.height + self.tail_size + 20
        bubble_surface = pygame.Surface((surface_width, surface_height), pygame.SRCALPHA)

        # Couleur de la bulle
        bubble_color = (255, 255, 255, 240)
        border_color = (180, 180, 180, 255)

        # Rectangle principal de la bulle dans la surface locale
        main_rect = pygame.Rect(10, 10, box_rect.width, box_rect.height)

        # Dessiner le contour arrondi (bordure)
        self._draw_rounded_rect(bubble_surface, main_rect.inflate(4, 4),
                               border_color, self.bubble_radius)

        # Dessiner le rectangle principal arrondi
        self._draw_rounded_rect(bubble_surface, main_rect,
                               bubble_color, self.bubble_radius)

        # Calculer les points de la pointe en coordonnées locales
        local_tail_attach_x = tail_attach_x - box_rect.left + 10
        tail_points = [
            (local_tail_attach_x - 12, main_rect.bottom - 2),
            (local_tail_attach_x + 12, main_rect.bottom - 2),
            (local_tail_attach_x, main_rect.bottom + self.tail_size)
        ]

        # Dessiner la pointe
        pygame.draw.polygon(bubble_surface, bubble_color, tail_points)
        # Dessiner les bords de la pointe
        pygame.draw.line(bubble_surface, border_color, tail_points[0], tail_points[2], 2)
        pygame.draw.line(bubble_surface, border_color, tail_points[1], tail_points[2], 2)

        # Blitter la bulle sur l'écran
        screen.blit(bubble_surface, (box_rect.left - 10, box_rect.top - 10))

        # Dessiner le texte centré dans la bulle
        text_rect = text_surface.get_rect(center=box_rect.center)
        screen.blit(text_surface, text_rect)

    def draw(self, screen, text, position, character_rect=None):
        # Si c'est une position en haut, dessiner une vraie bulle de dialogue
        if position in ['top_left', 'top_right']:
            self._draw_speech_bubble(screen, text, position, character_rect)
        else:
            # Pour bottom_center et autres positions : style simple et élégant
            text_color = (255, 255, 255)  # Texte blanc pour le fond sombre

            # Wrapper le texte si nécessaire
            max_width = self.game.screen_width - self.margin * 4
            font = pygame.font.Font(None, self.base_font_size)
            lines = self._wrap_text(text, font, max_width)
            text_surface = self._render_multiline_text(lines, font, text_color)

            box_rect = text_surface.get_rect().inflate(self.padding * 2, self.padding * 2)

            if position == 'bottom_center':
                box_rect.midbottom = (self.game.screen_width / 2, self.game.screen_height - self.margin)
            else:
                # Par défaut, au centre si la position n'est pas reconnue
                box_rect.center = (self.game.screen_width / 2, self.game.screen_height / 2)

            # Dessiner un fond semi-transparent avec coins arrondis
            background_surface = pygame.Surface(box_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(background_surface, (0, 0, 0, 200),
                           background_surface.get_rect(),
                           border_radius=15)

            # Ajouter une bordure subtile
            pygame.draw.rect(background_surface, (100, 100, 100, 150),
                           background_surface.get_rect(),
                           width=2, border_radius=15)

            screen.blit(background_surface, box_rect.topleft)

            # Dessiner le texte
            text_rect = text_surface.get_rect(center=box_rect.center)
            screen.blit(text_surface, text_rect)


