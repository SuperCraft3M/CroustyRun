import pygame
from src.scenes.scene import Scene


class EndGame(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font_title = pygame.font.Font(None, 72)
        self.font_text = pygame.font.Font(None, 48)

        self.scroll_y = self.game.screen_height
        self.speed = 1.5

        self.base_credits = [
            "CROUSTY RUN",
            "",
            "Développeurs :",
            "Malik BOUAISSI - mlk0622",
            "Mathis JACQUES--LLORENS - SuperCraft3M",
            "Antoine PICOU - stevi2007",
            "Mohammed BELFAR - wassity",
            "",
            "Crédits sons :",
            "Carlo BIANCA",
            "Malik BOUAISSI",
            "Mathis JACQUES--LLORENS",
            "Antoine PICOU",
            "Mohammed BELFAR",
            "",
            "Design : ",
            "Antoine PICOU",
            "",
            "Un grand merci d'avoir joué !",
        ]
        self.lines = []

    def enter(self):
        """On l'appelle lorsque l'on rentre dans la scène de fin"""
        temps_ms = self.game.timer.time_now()
        total_sec = temps_ms // 1000
        secs = total_sec % 60
        mins = total_sec // 60
        cents = (temps_ms % 1000) // 10
        timer_str = f"{mins:02d}:{secs:02d}:{cents:02d}"
        player_name = getattr(self.game, "player_name", "Joueur")
        self.lines = [
                         "FÉLICITATIONS !",
                         f"Bravo {player_name} !",
                         "",
                         f"Temps final : {timer_str}",
                         "",
                         "",
                     ] + self.base_credits

        self.scroll_y = self.game.screen_height

    def handle_events(self, event):
        """ça permet de skip le générique"""
        super().handle_events(event)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                self.game.change_scene("main_menu")
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.game.change_scene("main_menu")

    def update(self):
        super().update()
        self.scroll_y -= self.speed
        total_height = len(self.lines) * 50
        if self.scroll_y + total_height < 0:
            self.game.change_scene("main_menu")

    def draw(self, screen):
        screen.fill((0, 0, 0)) # c'est le fond du générique j'ai mis du noir
        y_offset = self.scroll_y
        for line in self.lines:
            if line:
                if line in ["FÉLICITATIONS !", "CROUSTY RUN"] or line.startswith("Temps final"):
                    text_surface = self.font_title.render(line, True, (255, 215, 0))  # couleur doré
                else:
                    text_surface = self.font_text.render(line, True, (255, 255, 255))  # couleur blanche
                text_rect = text_surface.get_rect(center=(self.game.screen_width // 2, y_offset))
                screen.blit(text_surface, text_rect)
            y_offset += 50
        super().draw(screen)