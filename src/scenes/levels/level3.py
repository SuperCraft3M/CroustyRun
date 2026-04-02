# -*- coding: utf-8 -*-
from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level3(BaseLevelScene):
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
            dict(start_x=1800, end_x=3412, variant=2, polluted="clean", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=3800, end_x=5412, variant=1, polluted="clean", has_left=True, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=5400, end_x=6206, variant=2, polluted="clean", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y

        self.elements = [
            Brick(x=3695, bottom_y=2845, version=1),
            Obstacle(x=4549, bottom_y=2835),
            Ladder(x=4504, bottom_y=2834, is_top=False),
            Obstacle(x=3799, bottom_y=2833),
            Brick(x=5313, bottom_y=2809, version=1),
            Obstacle(x=4549, bottom_y=2790),
            Ladder(x=4504, bottom_y=2789, is_top=False),
            Brick(x=5364, bottom_y=2788, version=1),
            Brick(x=3556, bottom_y=2779, version=1),
            Obstacle(x=4549, bottom_y=2745),
            Ladder(x=4504, bottom_y=2744, is_top=False),
            Cloud(x=1408, bottom_y=2721, version=2, state="clean", is_obstacle=False),
            Brick(x=3416, bottom_y=2713, version=1),
            Ladder(x=4504, bottom_y=2699, is_top=False),
            Obstacle(x=4549, bottom_y=2699),
            Obstacle(x=3227, bottom_y=2696),
            Brick(x=2603, bottom_y=2695, version=1),
            Brick(x=1855, bottom_y=2677, version=1),
            Ladder(x=4504, bottom_y=2654, is_top=True),
            Obstacle(x=4549, bottom_y=2654),
            Brick(x=1800, bottom_y=2650, version=1),
            Obstacle(x=3227, bottom_y=2650),
            Obstacle(x=1194, bottom_y=2503),
            LuckyCrousty(x=2600, bottom_y=2500, forced_type=3),
            Brick(x=1150, bottom_y=2473, version=1),
            Obstacle(x=3227, bottom_y=2454),
            LuckyCrousty(x=4549, bottom_y=2435, forced_type=1),
            Brick(x=1002, bottom_y=2411, version=1),
            Cloud(x=5314, bottom_y=2404, version=1, state="clean", is_obstacle=False),
            LuckyCrousty(x=5100, bottom_y=2400, forced_type=1),
            Brick(x=850, bottom_y=2350, version=1),
            Ladder(x=1350, bottom_y=2350, is_top=False),
            Cloud(x=3688, bottom_y=2348, version=1, state="clean", is_obstacle=False),
            Ladder(x=1350, bottom_y=2305, is_top=False),
            Cloud(x=24, bottom_y=2272, version=1, state="clean", is_obstacle=True),
            Ladder(x=1350, bottom_y=2259, is_top=False),
            Ladder(x=1350, bottom_y=2214, is_top=False),
            Ladder(x=1350, bottom_y=2169, is_top=False),
            Cloud(x=2123, bottom_y=2165, version=1, state="clean", is_obstacle=False),
            Ladder(x=1350, bottom_y=2124, is_top=False),
            Ladder(x=1350, bottom_y=2079, is_top=True),
            LuckyCrousty(x=1479, bottom_y=1893, forced_type=2),
        ]

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=4700, bottom_y=2650, type_mouvement="horizontal", cible=5300),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=289, bottom_y=2287, type_mouvement="horizontal", cible=800),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=1400, bottom_y=2106, type_mouvement="horizontal", cible=1950),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Camion de fin de niveau (obstacle solide) ---
        self.camion = Camion(x=self.level_width - 100, bottom_y=ground3_y)
        self.next_scene = "ending_cutscene"

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=110, ground_y=2191)

        # Config du comportement standard géré par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Bin(start_x=5148, ground_y=2836, shoot_interval_seconds=1.5),
            Bin_Move(start_x=4083, ground_y=2835),
            Fish(start_x=3988, ground_y=2834),
            Fish(start_x=4644, ground_y=2832),
            Bin(start_x=2334, ground_y=2697, shoot_interval_seconds=1.5),
            Fish(start_x=2023, ground_y=2697),
            Bin(start_x=5612, ground_y=2697, shoot_interval_seconds=1.5),
            Bin_Move(start_x=2971, ground_y=2696),
            Bin(start_x=5933, ground_y=2696, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (110, 2191)
