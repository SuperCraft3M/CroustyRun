# -*- coding: utf-8 -*-
from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level1_malik(BaseLevelScene):
    def __init__(self, game):
        super().__init__(game)

        self.level_width = 7150
        self.level_height = 3000

        # --- Fond ---
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")
        ).convert()
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))

        # --- Sol dynamique : liste de sections (start_x, end_x, variante) ---
        self.ground_sections = build_ground_sections(self.level_height, [
            dict(start_x=0, end_x=2015, variant=1, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=2200, end_x=3812, variant=2, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=2651, end_x=3860, variant=1, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False, bottom_y=1706),
            dict(start_x=4300, end_x=5509, variant=3, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=6350, end_x=7156, variant=1, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y
        ground4_y = self.ground_sections[3].ground_y
        ground5_y = self.ground_sections[4].ground_y

        self.elements = [
            Obstacle(x=7150, bottom_y=3750),
            Obstacle(x=6390, bottom_y=2836),
            Obstacle(x=394, bottom_y=2835),
            Brick(x=1970, bottom_y=2835, version=1),
            Brick(x=1971, bottom_y=2816, version=1),
            Obstacle(x=3400, bottom_y=2700),
            Obstacle(x=2278, bottom_y=2693),
            Obstacle(x=2278, bottom_y=2650),
            Obstacle(x=3400, bottom_y=2650),
            LuckyCrousty(x=5803, bottom_y=2641),
            LuckyCrousty(x=1850, bottom_y=2600),
            Obstacle(x=5393, bottom_y=2552),
            Obstacle(x=4550, bottom_y=2550),
            Obstacle(x=5441, bottom_y=2506),
            Ladder(x=2600, bottom_y=2500, is_top=False),
            Obstacle(x=4550, bottom_y=2500),
            Ladder(x=2600, bottom_y=2450, is_top=False),
            LuckyCrousty(x=3400, bottom_y=2450),
            Obstacle(x=4550, bottom_y=2450),
            Ladder(x=2600, bottom_y=2400, is_top=False),
            Obstacle(x=4550, bottom_y=2400),
            Ladder(x=2600, bottom_y=2350, is_top=False),
            Obstacle(x=4550, bottom_y=2350),
            Ladder(x=2600, bottom_y=2300, is_top=False),
            Obstacle(x=4550, bottom_y=2300),
            Ladder(x=2600, bottom_y=2250, is_top=False),
            Ladder(x=2600, bottom_y=2200, is_top=False),
            Ladder(x=2600, bottom_y=2200, is_top=False),
            Ladder(x=2600, bottom_y=2150, is_top=False),
            Ladder(x=2600, bottom_y=2100, is_top=False),
            Ladder(x=2600, bottom_y=2050, is_top=False),
            Ladder(x=2600, bottom_y=2000, is_top=False),
            Ladder(x=2600, bottom_y=1950, is_top=False),
            Ladder(x=2600, bottom_y=1900, is_top=False),
            Ladder(x=2600, bottom_y=1850, is_top=False),
            Ladder(x=2600, bottom_y=1800, is_top=False),
            Ladder(x=2600, bottom_y=1750, is_top=False),
            Ladder(x=2600, bottom_y=1700, is_top=False),
            Ladder(x=2600, bottom_y=1650, is_top=False),
            Ladder(x=2600, bottom_y=1600, is_top=False),
            Ladder(x=2600, bottom_y=1550, is_top=False),
            Obstacle(x=2710, bottom_y=1540),
            Brick(x=3764, bottom_y=1540, version=1),
            Brick(x=3809, bottom_y=1540, version=1),
            LuckyCrousty(x=2900, bottom_y=1350),
            LuckyCrousty(x=3550, bottom_y=1350),
        ]

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=5613, bottom_y=2825, type_mouvement="horizontal", cible=6300),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=3988, bottom_y=2790, type_mouvement="vertical", cible=1500),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=750, bottom_y=2750, type_mouvement="horizontal", cible=1750),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=4224, bottom_y=2202, type_mouvement="horizontal", cible=4602),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=100, ground_y=2650)

        # Config du comportement standard g�r� par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Fish(start_x=628, ground_y=2835),
            Bin_Move(start_x=1400, ground_y=2835),
            Fish(start_x=6598, ground_y=2835),
            Bin(start_x=6961, ground_y=2835, shoot_interval_seconds=1.5),
            Bin(start_x=2850, ground_y=2700, shoot_interval_seconds=1.5),
            Bin(start_x=5124, ground_y=2556, shoot_interval_seconds=1.5),
            Fish(start_x=3040, ground_y=1540),
            Bin(start_x=3700, ground_y=1540, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la derni�re position (pour respawn apr�s chute) ---
        self.last_ground_position = (100, 2650)
