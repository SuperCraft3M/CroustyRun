# -*- coding: utf-8 -*-
from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level1(BaseLevelScene):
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
            dict(start_x=0, end_x=2015, variant=1, polluted="polluted", has_left=False, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=2202, end_x=3814, variant=2, polluted="polluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=2651, end_x=3860, variant=1, polluted="polluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False, bottom_y=1706),
            dict(start_x=4300, end_x=5509, variant=3, polluted="polluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=6350, end_x=7156, variant=1, polluted="polluted", has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y
        ground3_y = self.ground_sections[2].ground_y
        ground4_y = self.ground_sections[3].ground_y
        ground5_y = self.ground_sections[4].ground_y

        self.elements = [
            Obstacle(x=7150, bottom_y=3750),
            Obstacle(x=394, bottom_y=2835),
            Brick(x=1970, bottom_y=2835, version=1),
            Obstacle(x=6390, bottom_y=2835),
            Brick(x=1970, bottom_y=2820, version=1),
            Obstacle(x=3402, bottom_y=2697),
            Obstacle(x=2279, bottom_y=2697),
            Brick(x=5509, bottom_y=2667, version=2),
            Obstacle(x=2279, bottom_y=2651),
            Obstacle(x=3402, bottom_y=2651),
            Obstacle(x=5729, bottom_y=2608),
            LuckyCrousty(x=5774, bottom_y=2608),
            LuckyCrousty(x=1850, bottom_y=2600),
            Obstacle(x=4549, bottom_y=2559),
            Obstacle(x=5419, bottom_y=2559),
            Obstacle(x=4549, bottom_y=2513),
            Obstacle(x=5464, bottom_y=2513),
            Ladder(x=2600, bottom_y=2500, is_top=False),
            Obstacle(x=4549, bottom_y=2467),
            LuckyCrousty(x=3402, bottom_y=2456),
            Ladder(x=2600, bottom_y=2455, is_top=False),
            Brick(x=3357, bottom_y=2426, version=2),
            Brick(x=3447, bottom_y=2426, version=2),
            Obstacle(x=4549, bottom_y=2421),
            Ladder(x=2600, bottom_y=2410, is_top=False),
            Obstacle(x=4549, bottom_y=2375),
            Ladder(x=2600, bottom_y=2365, is_top=False),
            Obstacle(x=4549, bottom_y=2329),
            Ladder(x=2600, bottom_y=2320, is_top=False),
            Obstacle(x=4549, bottom_y=2283),
            Ladder(x=2600, bottom_y=2275, is_top=False),
            Ladder(x=2600, bottom_y=2230, is_top=False),
            Ladder(x=2600, bottom_y=2185, is_top=False),
            Ladder(x=2600, bottom_y=2140, is_top=False),
            Ladder(x=2600, bottom_y=2095, is_top=False),
            Ladder(x=2600, bottom_y=2050, is_top=False),
            Ladder(x=2600, bottom_y=2005, is_top=False),
            Ladder(x=2600, bottom_y=1960, is_top=False),
            Ladder(x=2600, bottom_y=1915, is_top=False),
            Ladder(x=2600, bottom_y=1870, is_top=False),
            Ladder(x=2600, bottom_y=1825, is_top=False),
            Ladder(x=2600, bottom_y=1780, is_top=False),
            Ladder(x=2600, bottom_y=1735, is_top=False),
            Cloud(x=4192, bottom_y=1726, version=1, state="polluted", is_obstacle=True),
            Cloud(x=1494, bottom_y=1692, version=2, state="polluted", is_obstacle=True),
            Ladder(x=2600, bottom_y=1690, is_top=False),
            Cloud(x=2248, bottom_y=1666, version=1, state="polluted", is_obstacle=True),
            Ladder(x=2600, bottom_y=1645, is_top=False),
            Cloud(x=1885, bottom_y=1600, version=2, state="polluted", is_obstacle=True),
            Ladder(x=2600, bottom_y=1600, is_top=False),
            Ladder(x=2600, bottom_y=1555, is_top=True),
            Obstacle(x=2710, bottom_y=1540),
            Brick(x=3770, bottom_y=1540, version=1),
            Brick(x=3815, bottom_y=1540, version=1),
            LuckyCrousty(x=1582, bottom_y=1436),
            Obstacle(x=2850, bottom_y=1350),
            LuckyCrousty(x=2895, bottom_y=1350),
            Obstacle(x=2940, bottom_y=1350),
            Obstacle(x=2985, bottom_y=1350),
            LuckyCrousty(x=3555, bottom_y=1300),
            Obstacle(x=3600, bottom_y=1300),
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

        # --- Camion de fin de niveau (obstacle solide) ---
        self.camion = Camion(x=self.level_width - 100, bottom_y=ground5_y)
        self.next_scene = "afterLvl1_cutscene"

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=59, ground_y=2835)

        # Config du comportement standard g�r� par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Fish(start_x=628, ground_y=2835),
            Bin_Move(start_x=1403, ground_y=2835),
            Fish(start_x=6598, ground_y=2835),
            Bin(start_x=6961, ground_y=2835, shoot_interval_seconds=1.5),
            Bin(start_x=2850, ground_y=2700, shoot_interval_seconds=1.5),
            Bin(start_x=5123, ground_y=2559, shoot_interval_seconds=1.5),
            Fish(start_x=3040, ground_y=1540),
            Bin(start_x=3700, ground_y=1540, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la derni�re position (pour respawn apr�s chute) ---
        self.last_ground_position = (59, 2835)
