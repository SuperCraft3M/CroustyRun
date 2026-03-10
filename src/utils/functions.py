from src.scenes.scene import Scene
from src.components.player import Player
from src.components.game_elements import *
from src.utils.functions import *


class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        self.level_width = 3000
        screen_height = pygame.display.get_surface().get_height()

        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.ground = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "ground.png")).convert_alpha()

        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        ground_tile_w = self.ground.get_width()
        ground_tile_h = self.ground.get_height()
        self.ground_tiles = [
            pygame.Rect(x, self.ground_rect.top, ground_tile_w, ground_tile_h)
            for x in range(0, self.level_width, ground_tile_w)
        ]

        ground_y = self.ground_rect.top
        self.elements = [
            Ladder(x=300, bottom_y=ground_y,           is_top=False),
            Ladder(x=300, bottom_y=ground_y - 50,      is_top=False),
            Ladder(x=300, bottom_y=ground_y - 100,     is_top=True),
            Obstacle(x=500, bottom_y=ground_y),
            Brick(x=700, bottom_y=ground_y - 100, version=1),
            Brick(x=900, bottom_y=ground_y - 150, version=2),
            LuckyCrousty(x=1100, bottom_y=ground_y - 200),
        ]

        self.solid_rects = self.ground_tiles + build_solid_rects(self.elements)
        self.ladder_rects = build_ladder_rects(self.elements)
        self.top_platforms = build_top_platforms(self.elements)

        self.player = Player(start_x=50, ground_y=ground_y)

        self.camera_offset_x = 0

    def enter(self):
        self.game.timer.start()

    def exit(self):
        self.game.timer.pause()

    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)

        ground_width = self.ground.get_width()
        for x in range(0, self.level_width, ground_width):
            temp_rect = self.ground_rect.copy()
            temp_rect.x = x - self.camera_offset_x
            screen.blit(self.ground, temp_rect)

        for el in self.elements:
            el.draw(screen, self.camera_offset_x)

        self.player.draw(screen, self.camera_offset_x)

        afficher_temps(screen, self.game.timer, self.font, self.game.screen_width)

        super().draw(screen)

    def handle_events(self, event):
        super().handle_events(event)
        self.player.handle_events(event)

    def update(self):
        self.player.update(
            solid_rects=self.solid_rects,
            ladder_rects=self.ladder_rects,
            ground_rect=None,
            top_platforms=self.top_platforms
        )

        if self.player.rect.right >= self.level_width:
            self.player.rect.right = self.level_width
            self.game.timer.pause()

        self.camera_offset_x = max(
            0,
            min(
                self.player.rect.centerx - (self.game.screen_width / 2),
                self.level_width - self.game.screen_width
            )
        )

    import pygame

    def afficher_temps(screen, timer, police, taille_screen, show=1):
        if show == 1:
            temps_total_ms = timer.time_now()
            temps_ms = temps_total_ms % 1000
            temps_total_sec = temps_total_ms // 1000
            temps_sec = (temps_total_ms // 1000) % 60
            temps_min = temps_total_sec // 60
            texte_formate = f"{temps_min:02d}:{temps_sec:02d}:{temps_ms:03d}"
            timer_text = police.render(texte_formate, True, (255, 255, 255))
            text_rect = timer_text.get_rect()
            text_rect.topright = (taille_screen - 20, 20)
            screen.blit(timer_text, text_rect)