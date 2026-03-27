import pygame

class TextBox:
    def __init__(self, game, font_size=36):
        self.game = game
        self.font = pygame.font.Font(None, font_size)
        self.padding = 20  # Marge intérieure pour le texte
        self.margin = 50   # Marge par rapport aux bords de l'écran
        self.bubble_radius = 20  # Rayon pour les coins arrondis des bulles
        self.tail_size = 15  # Taille de la petite pointe de la bulle

    def _draw_rounded_rect(self, surface, rect, color, radius):
        """Dessine un rectangle avec coins arrondis"""
        pygame.draw.rect(surface, color, rect, border_radius=radius)

    def _draw_speech_bubble(self, screen, text_surface, position):
        """Dessine une vraie bulle de dialogue avec une petite pointe"""
        # Créer la boîte pour le texte
        box_rect = text_surface.get_rect().inflate(self.padding * 2, self.padding * 2)

        # Positionner la bulle
        if position == 'top_left':
            box_rect.topleft = (self.margin, self.margin)
            tail_side = 'left'
        elif position == 'top_right':
            box_rect.topright = (self.game.screen_width - self.margin, self.margin)
            tail_side = 'right'

        # Créer une surface pour la bulle avec transparence
        bubble_surface = pygame.Surface((box_rect.width + self.tail_size + 10,
                                         box_rect.height + self.tail_size + 10),
                                        pygame.SRCALPHA)

        # Couleur de la bulle (blanc avec légère transparence)
        bubble_color = (255, 255, 255, 230)
        border_color = (200, 200, 200, 255)

        # Rectangle principal de la bulle (décalé pour faire de la place à la queue)
        main_rect = pygame.Rect(5, 5, box_rect.width, box_rect.height)

        # Dessiner le contour arrondi (bordure)
        self._draw_rounded_rect(bubble_surface, main_rect.inflate(4, 4),
                               border_color, self.bubble_radius)

        # Dessiner le rectangle principal arrondi
        self._draw_rounded_rect(bubble_surface, main_rect,
                               bubble_color, self.bubble_radius)

        # Dessiner la petite pointe de la bulle
        if tail_side == 'left':
            # Pointe vers la gauche en bas
            tail_points = [
                (main_rect.left + 30, main_rect.bottom - 5),
                (main_rect.left + 20, main_rect.bottom - 5),
                (main_rect.left + 10, main_rect.bottom + self.tail_size)
            ]
        else:  # right
            # Pointe vers la droite en bas
            tail_points = [
                (main_rect.right - 30, main_rect.bottom - 5),
                (main_rect.right - 20, main_rect.bottom - 5),
                (main_rect.right - 10, main_rect.bottom + self.tail_size)
            ]

        pygame.draw.polygon(bubble_surface, bubble_color, tail_points)
        pygame.draw.aalines(bubble_surface, border_color, False, tail_points, 2)

        # Blitter la bulle sur l'écran
        screen.blit(bubble_surface, (box_rect.left - 5, box_rect.top - 5))

        # Dessiner le texte en noir pour contraster avec le fond blanc
        text_rect = text_surface.get_rect(center=box_rect.center)
        screen.blit(text_surface, text_rect)

    def draw(self, screen, text, position):
        # Déterminer la couleur du texte selon la position
        if position in ['top_left', 'top_right']:
            text_color = (50, 50, 50)  # Texte noir pour les bulles blanches
        else:
            text_color = (255, 255, 255)  # Texte blanc pour le fond sombre

        text_surface = self.font.render(text, True, text_color)

        # Si c'est une position en haut, dessiner une vraie bulle de dialogue
        if position in ['top_left', 'top_right']:
            self._draw_speech_bubble(screen, text_surface, position)
        else:
            # Pour bottom_center et autres positions : style simple et élégant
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


