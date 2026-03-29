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
            dict(start_x=-150, end_x=656, variant=2, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=791, end_x=2806, variant=1, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=3076, end_x=4285, variant=2, has_left=True, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=4282, end_x=5491, variant=3, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=5794, end_x=7003, variant=1, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y
        ground4_y = self.ground_sections[3].ground_y
        ground5_y = self.ground_sections[4].ground_y

        self.elements = [
            Obstacle(x=2754, bottom_y=2828),
            Brick(x=854, bottom_y=2822, version=1),
            Brick(x=6200, bottom_y=2816, version=1),
            Brick(x=798, bottom_y=2808, version=1),
            Obstacle(x=1400, bottom_y=2800),
            Brick(x=1750, bottom_y=2800, version=1),
            Obstacle(x=2704, bottom_y=2778),
            Brick(x=6086, bottom_y=2754, version=1),
            Obstacle(x=1400, bottom_y=2750),
            Obstacle(x=1400, bottom_y=2700),
            LuckyCrousty(x=1950, bottom_y=2700),
            Obstacle(x=532, bottom_y=2694),
            Obstacle(x=-48, bottom_y=2688),
            Brick(x=3172, bottom_y=2686, version=1),
            Brick(x=5970, bottom_y=2680, version=1),
            Brick(x=3122, bottom_y=2660, version=1),
            Obstacle(x=1400, bottom_y=2650),
            Brick(x=5832, bottom_y=2612, version=1),
            Obstacle(x=1400, bottom_y=2600),
            Obstacle(x=4458, bottom_y=2554),
            Brick(x=5688, bottom_y=2530, version=1),
            Obstacle(x=4504, bottom_y=2506),
            Ladder(x=2850, bottom_y=2400, is_top=False),
            Ladder(x=2850, bottom_y=2350, is_top=False),
            Ladder(x=2850, bottom_y=2300, is_top=False),
            Ladder(x=3150, bottom_y=2300, is_top=False),
            Ladder(x=2850, bottom_y=2250, is_top=True),
            Ladder(x=3150, bottom_y=2250, is_top=False),
            Ladder(x=3150, bottom_y=2200, is_top=False),
            Ladder(x=3150, bottom_y=2150, is_top=True),
            LuckyCrousty(x=3550, bottom_y=1850),
        ]

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=2150, bottom_y=2700, type_mouvement="horizontal", cible=2800),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=3480, bottom_y=2650, type_mouvement="vertical", cible=1970),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=6900, ground_y=2750)

        # Config du comportement standard géré par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Bin_Move(start_x=1600, ground_y=2830),
            Fish(start_x=960, ground_y=2826),
            Fish(start_x=1828, ground_y=2826),
            Bin_Move(start_x=139, ground_y=2695),
            Fish(start_x=344, ground_y=2693),
            Fish(start_x=3922, ground_y=2692),
            Bin(start_x=5140, ground_y=2552, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (6900, 2750)
