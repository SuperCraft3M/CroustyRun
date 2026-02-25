import pygame

class TextBox:
    def __init__(self, game, font_size=36):
        self.game = game
        self.font = pygame.font.Font(None, font_size)
        self.padding = 20  # Marge intérieure pour le texte
        self.margin = 50   # Marge par rapport aux bords de l'écran

    def draw(self, screen, text, position):
        """
        Affiche le texte à une position donnée.
        :param screen: La surface sur laquelle dessiner.
        :param text: Le texte à afficher.
        :param position: 'bottom_center', 'top_left', ou 'top_right'.
        """
        text_surface = self.font.render(text, True, (255, 255, 255))

        # Définir un fond semi-transparent pour la lisibilité
        box_rect = text_surface.get_rect().inflate(self.padding, self.padding)

        if position == 'bottom_center':
            box_rect.midbottom = (self.game.screen_width / 2, self.game.screen_height - self.margin)
        elif position == 'top_left':
            box_rect.topleft = (self.margin, self.margin)
        elif position == 'top_right':
            box_rect.topright = (self.game.screen_width - self.margin, self.margin)
        else:
            # Par défaut, au centre si la position n'est pas reconnue
            box_rect.center = (self.game.screen_width / 2, self.game.screen_height / 2)

        # Dessiner le fond
        background_surface = pygame.Surface(box_rect.size, pygame.SRCALPHA)
        background_surface.fill((0, 0, 0, 180))  # Noir avec 180/255 d'opacité
        screen.blit(background_surface, box_rect.topleft)

        # Dessiner le texte
        text_rect = text_surface.get_rect(center=box_rect.center)
        screen.blit(text_surface, text_rect)


