from src.scenes.levels.base_level import BaseLevelScene
from src.components.player import Player
from src.components.game_elements import *
from src.components.enemy import *
from src.utils.functions import *


class Level1(BaseLevelScene):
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
            dict(start_x=0, end_x=1500, variant=1, has_left=False, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=1500, end_x=2500, variant=2, has_left=True, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=2500, end_x=3500, variant=3, has_left=True, has_left_omen=False, has_right=True, has_right_omen=False),
            dict(start_x=4200, end_x=6000, variant=2, has_left=True, has_left_omen=False, has_right=False, has_right_omen=False),
        ])

        ground1_y = self.ground_sections[0].ground_y
        ground2_y = self.ground_sections[1].ground_y

        # --- Génération des nuages ---
        polluted_clouds = generate_random_clouds(
            nb_clouds = 200,
            min_x = 0, max_x =self.level_width,
            min_alt=650, max_alt=1000,
            level_height = self.level_height,
            state = "polluted",
            speed_range = (0.5, 1),
            level_width = self.level_width,
            is_obstacle = False
        )
        midPolluted_clouds = generate_random_clouds(
            nb_clouds=200,
            min_x=0, max_x=self.level_width,
            min_alt=650, max_alt=1000,
            level_height=self.level_height,
            state="midPolluted",
            speed_range=(0.5, 1),
            level_width=self.level_width,
            is_obstacle=False
        )

        self.elements = [
            Ladder(x=300, bottom_y=ground1_y, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 50, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 100, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 150, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 200, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 250, is_top=False),
            Ladder(x=300, bottom_y=ground1_y - 300, is_top=True),
            Obstacle(x=500, bottom_y=ground1_y),
            Obstacle(x=1000, bottom_y=ground1_y),
            Brick(x=600, bottom_y=ground1_y - 100, version=1),
            Brick(x=765, bottom_y=ground1_y - 135, version=1),
            Brick(x=810, bottom_y=ground1_y - 135, version=2),
            Brick(x=855, bottom_y=ground1_y - 135, version=1),
            Brick(x=900, bottom_y=ground1_y - 135, version=2),
            LuckyCrousty(x=1100, bottom_y=ground1_y - 200),
            Obstacle(x=1650, bottom_y=ground2_y),
            Obstacle(x=2200, bottom_y=ground2_y),
            Spike(x = 1900, bottom_y=ground2_y),
            Spike(x=1950, bottom_y=ground2_y),
        ]
        self.elements.extend(polluted_clouds)
        self.elements.extend(midPolluted_clouds)

        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(
                all_solids=platform_solids + self.ground_sections,
                x=750,
                bottom_y=ground1_y - 50,
                type_mouvement="horizontal",
                cible=1900,
            ),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)

        # --- Listes de collision construites automatiquement ---
        self.setup_level_common()

        # --- Joueur ---
        self.player = Player(start_x=50, ground_y=ground1_y)

        # Config du comportement standard géré par BaseLevelScene.
        self.show_progress_bar = True
        self.track_last_ground_position = True
        self.fall_respawn_enabled = True
        self.auto_game_over_enabled = False

        # --- Ennemis ---
        self.enemies = [
            Fish(start_x=800, ground_y=ground1_y),
            Bin_Move(start_x=1800, ground_y=ground2_y),
            Bin(start_x=2500, ground_y=ground2_y, shoot_interval_seconds=1.5),
        ]

        # --- Sauvegarde de la dernière position (pour respawn après chute) ---
        self.last_ground_position = (50, ground1_y)

