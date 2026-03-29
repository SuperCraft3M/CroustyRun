# -*- coding: utf-8 -*-
from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level3_malik(BaseLevelScene):
    def __init__(self, game):
        super().__init__(game)

        self.level_width = 6000
        self.level_height = 3000

        # --- Fond ---
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")
        ).convert()
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))

        # --- Sol dynamique : liste de sections (start_x, end_x, variante) ---
        self.ground_sections = build_ground_sections(self.level_height, [
            dict(start_x=1800, end_x=3412, variant=2, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=3800, end_x=5412, variant=1, has_left=True, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=5400, end_x=6206, variant=2, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y

        self.elements = [
            Brick(x=3695, bottom_y=2845, version=1),
            Obstacle(x=3800, bottom_y=2825),
            Brick(x=5313, bottom_y=2809, version=1),
            Ladder(x=4500, bottom_y=2800, is_top=False),
            Obstacle(x=4550, bottom_y=2800),
            Brick(x=5364, bottom_y=2788, version=1),
            Brick(x=3556, bottom_y=2779, version=1),
            Ladder(x=4500, bottom_y=2750, is_top=False),
            Obstacle(x=4550, bottom_y=2750),
            Brick(x=3416, bottom_y=2713, version=1),
            Ladder(x=4500, bottom_y=2700, is_top=False),
            Obstacle(x=4550, bottom_y=2700),
            Obstacle(x=3227, bottom_y=2695),
            Brick(x=2595, bottom_y=2693, version=1),
            Brick(x=1855, bottom_y=2677, version=1),
            Brick(x=1800, bottom_y=2650, version=1),
            Ladder(x=4500, bottom_y=2650, is_top=False),
            Ladder(x=4500, bottom_y=2650, is_top=False),
            Obstacle(x=4550, bottom_y=2650),
            Obstacle(x=3227, bottom_y=2640),
            Ladder(x=4500, bottom_y=2600, is_top=True),
            Obstacle(x=4550, bottom_y=2600),
            Obstacle(x=1200, bottom_y=2500),
            LuckyCrousty(x=2600, bottom_y=2500),
            Brick(x=1150, bottom_y=2473, version=1),
            Obstacle(x=3227, bottom_y=2454),
            Brick(x=1000, bottom_y=2450, version=1),
            LuckyCrousty(x=5100, bottom_y=2450),
            Brick(x=850, bottom_y=2350, version=1),
            Ladder(x=1350, bottom_y=2350, is_top=False),
            Ladder(x=1350, bottom_y=2300, is_top=False),
            Ladder(x=1350, bottom_y=2250, is_top=False),
            Obstacle(x=61, bottom_y=2249),
            Ladder(x=1350, bottom_y=2200, is_top=False),
            Ladder(x=1350, bottom_y=2150, is_top=False),
            Ladder(x=1350, bottom_y=2100, is_top=False),
            Ladder(x=1350, bottom_y=2050, is_top=True),
            LuckyCrousty(x=1479, bottom_y=1893),
        ]

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=4700, bottom_y=2650, type_mouvement="horizontal", cible=5300),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=136, bottom_y=2286, type_mouvement="horizontal", cible=750),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=1400, bottom_y=2100, type_mouvement="horizontal", cible=1950),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=50, ground_y=2200)

        # Config du comportement standard géré par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Bin(start_x=5148, ground_y=2836, shoot_interval_seconds=1.5),
            Fish(start_x=3989, ground_y=2833),
            Bin_Move(start_x=4082, ground_y=2833),
            Fish(start_x=4644, ground_y=2832),
            Fish(start_x=2023, ground_y=2697),
            Bin(start_x=5796, ground_y=2696, shoot_interval_seconds=1.5),
            Bin(start_x=5932, ground_y=2695, shoot_interval_seconds=1.5),
            Bin(start_x=2334, ground_y=2694, shoot_interval_seconds=1.5),
            Bin_Move(start_x=2974, ground_y=2694),
        ]

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (50, 2200)
