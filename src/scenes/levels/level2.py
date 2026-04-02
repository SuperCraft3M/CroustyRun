# -*- coding: utf-8 -*-
from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level2(BaseLevelScene):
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
            dict(start_x=-13, end_x=1196, variant=1, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=1504, end_x=2713, variant=3, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=2709, end_x=3918, variant=2, polluted="midPolluted", has_left=False, has_left_omen=True, has_right=True, has_right_omen=False, bottom_y=3000),
            dict(start_x=4194, end_x=6209, variant=1, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=6344, end_x=7150, variant=2, polluted="midPolluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y
        ground4_y = self.ground_sections[3].ground_y
        ground5_y = self.ground_sections[4].ground_y

        self.elements = [
            Obstacle(x=4194, bottom_y=2835),
            Brick(x=5229, bottom_y=2835, version=2),
            Brick(x=6108, bottom_y=2835, version=1),
            Obstacle(x=5557, bottom_y=2834),
            Brick(x=755, bottom_y=2816, version=1),
            Brick(x=5274, bottom_y=2816, version=2),
            Brick(x=6153, bottom_y=2816, version=1),
            Brick(x=5229, bottom_y=2800, version=2),
            Obstacle(x=4237, bottom_y=2788),
            Obstacle(x=5557, bottom_y=2788),
            Brick(x=5274, bottom_y=2784, version=1),
            Brick(x=869, bottom_y=2754, version=1),
            Obstacle(x=5557, bottom_y=2746),
            Brick(x=3788, bottom_y=2696, version=1),
            Obstacle(x=6423, bottom_y=2696),
            Obstacle(x=7000, bottom_y=2693),
            LuckyCrousty(x=5003, bottom_y=2689, forced_type=2),
            Brick(x=985, bottom_y=2680, version=1),
            Brick(x=3833, bottom_y=2680, version=1),
            LuckyCrousty(x=5935, bottom_y=2669, forced_type=1),
            Brick(x=1123, bottom_y=2612, version=1),
            Obstacle(x=2534, bottom_y=2560),
            Brick(x=1267, bottom_y=2530, version=1),
            Obstacle(x=2489, bottom_y=2514),
            Ladder(x=1957, bottom_y=2507, is_top=False),
            Ladder(x=1957, bottom_y=2464, is_top=False),
            Ladder(x=1957, bottom_y=2419, is_top=False),
            Ladder(x=1957, bottom_y=2378, is_top=False),
            Ladder(x=1957, bottom_y=2333, is_top=False),
            Ladder(x=1957, bottom_y=2288, is_top=False),
            Ladder(x=1957, bottom_y=2243, is_top=False),
            Ladder(x=1957, bottom_y=2198, is_top=True),
            Cloud(x=3970, bottom_y=2193, version=3, state="midPolluted", is_obstacle=False),
            Cloud(x=3650, bottom_y=2150, version=1, state="midPolluted", is_obstacle=True),
            Cloud(x=2161, bottom_y=2130, version=2, state="midPolluted", is_obstacle=True),
            LuckyCrousty(x=2353, bottom_y=1870, forced_type=3),
            LuckyCrousty(x=3405, bottom_y=1750, forced_type=1),
        ]

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=4300, bottom_y=2700, type_mouvement="horizontal", cible=4900),
            MobilePlatform(all_solids=platform_solids + self.ground_sections, x=3339, bottom_y=2691, type_mouvement="vertical", cible=1970),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Camion de fin de niveau (obstacle solide) ---
        self.camion = Camion(x=self.level_width - 100, bottom_y=ground5_y)
        self.next_scene = "afterLvl2_cutscene"

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=106, ground_y=2831)

        # Config du comportement standard géré par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Fish(start_x=5082, ground_y=2834),
            Bin_Move(start_x=5358, ground_y=2834),
            Fish(start_x=5950, ground_y=2833),
            Bin_Move(start_x=6797, ground_y=2695),
            Fish(start_x=2986, ground_y=2694),
            Fish(start_x=6566, ground_y=2693),
            Bin(start_x=1794, ground_y=2558, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (106, 2831)
