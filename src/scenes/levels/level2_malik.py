# -*- coding: utf-8 -*-
from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level2_malik(BaseLevelScene):
    def __init__(self, game):
        super().__init__(game)

        self.level_width = 7000
        self.level_height = 3000

        # --- Fond ---
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")
        ).convert()
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))

        # --- Sol dynamique : liste de sections (start_x, end_x, variante) ---
        self.ground_sections = build_ground_sections(self.level_height, [
            dict(start_x=-150, end_x=656, variant=2, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=791, end_x=2806, variant=1, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=3076, end_x=4285, variant=2, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=4282, end_x=5491, variant=3, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=5804, end_x=7013, variant=1, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False, bottom_y=3010),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y
        ground4_y = self.ground_sections[3].ground_y
        ground5_y = self.ground_sections[4].ground_y

        self.elements = [
            Brick(x=847, bottom_y=2835, version=1),
            Brick(x=1725, bottom_y=2835, version=2),
            Obstacle(x=2762, bottom_y=2835),
            Obstacle(x=1397, bottom_y=2834),
            Brick(x=802, bottom_y=2816, version=1),
            Brick(x=1680, bottom_y=2816, version=2),
            Brick(x=6200, bottom_y=2816, version=1),
            Obstacle(x=1397, bottom_y=2788),
            Obstacle(x=2717, bottom_y=2788),
            Brick(x=6086, bottom_y=2754, version=1),
            Obstacle(x=1397, bottom_y=2746),
            Obstacle(x=1397, bottom_y=2700),
            Brick(x=3167, bottom_y=2696, version=1),
            Obstacle(x=532, bottom_y=2696),
            Obstacle(x=-45, bottom_y=2693),
            LuckyCrousty(x=1951, bottom_y=2689),
            Brick(x=3122, bottom_y=2680, version=1),
            Brick(x=5970, bottom_y=2680, version=1),
            Obstacle(x=1397, bottom_y=2654),
            Brick(x=5832, bottom_y=2612, version=1),
            Obstacle(x=4420, bottom_y=2560),
            Brick(x=5688, bottom_y=2530, version=1),
            Obstacle(x=4465, bottom_y=2514),
            Cloud(x=2871, bottom_y=2193, version=3, is_obstacle=False),
            Cloud(x=3114, bottom_y=2138, version=1, is_obstacle=True),
            LuckyCrousty(x=3550, bottom_y=1750),
        ]

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=2150, bottom_y=2700, type_mouvement="horizontal", cible=2800),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=3480, bottom_y=2691, type_mouvement="vertical", cible=1970),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=6826, ground_y=2831)

        # Config du comportement standard géré par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Bin_Move(start_x=1577, ground_y=2834),
            Fish(start_x=1828, ground_y=2834),
            Fish(start_x=960, ground_y=2833),
            Bin_Move(start_x=139, ground_y=2695),
            Fish(start_x=3923, ground_y=2694),
            Fish(start_x=344, ground_y=2693),
            Bin(start_x=5141, ground_y=2558, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (6826, 2831)
