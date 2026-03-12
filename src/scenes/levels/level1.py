from src.scenes.scene import Scene
from src.components.player import Player
from src.components.game_elements import *
from src.utils.functions import *

class Level1(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.font = pygame.font.Font(None, 36)

        self.level_width = 3000
        self.level_height = 3000

        # --- Fond ---
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")).convert()
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))

        # --- Sol dynamique : liste de sections (start_x, end_x, variante) ---
        # Pour changer de sol : ajouter un nouveau dict avec un start_x différent
        # La section s'étend jusqu'au end_x suivant. La variante définit la hauteur du sol
        self.ground_sections = build_ground_sections(self.level_height, [
            dict(start_x=0,    end_x=1500, variant=1, has_left=False, has_left_omen=False, has_right=False, has_right_omen=True),
            dict(start_x=1500, end_x=3000, variant=2, has_left=True,  has_left_omen=False, has_right=False, has_right_omen=False),
        ])

        # Coordonnée Y du sol de la première section (pour placer les éléments)
        ground_y = self.ground_sections[0].ground_y
        self.elements = [
            Ladder(x=300, bottom_y=ground_y,           is_top=False),
            Ladder(x=300, bottom_y=ground_y - 50,      is_top=False),
            Ladder(x=300, bottom_y=ground_y - 100, is_top=False),
            Ladder(x=300, bottom_y=ground_y - 150, is_top=False),
            Ladder(x=300, bottom_y=ground_y - 200, is_top=False),
            Ladder(x=300, bottom_y=ground_y - 250, is_top=False),
            Ladder(x=300, bottom_y=ground_y - 300,     is_top=True),
            Obstacle(x=500, bottom_y=ground_y),
            Brick(x=700, bottom_y=ground_y - 100, version=1),
            Brick(x=900, bottom_y=ground_y - 150, version=2),
            LuckyCrousty(x=1100, bottom_y=ground_y - 200),
        ]
        platform_solids = build_solid_rects(self.elements)
        mobiles_platforms = [
            MobilePlatform(x=750, all_solids=platform_solids, bottom_y=ground_y - 50,type_mouvement="horizontal", cible=1900),
        ]
        for mobile_platform in mobiles_platforms:
            self.elements.append(mobile_platform)


        # --- Listes de collision construites automatiquement ---
        self.solid_rects = build_ground_collision_rects(self.ground_sections) + build_solid_rects(self.elements)
        self.ladder_rects = build_ladder_rects(self.elements)
        self.top_platforms = build_top_platforms(self.elements)

        # --- Joueur ---
        self.player = Player(start_x=50, ground_y=ground_y)

        # --- Caméra ---
        self.camera_offset_x = 0
        self.camera_offset_y = 0

    def draw(self, screen):
        # Fond
        screen.blit(self.background_img, self.background_rect)

        # Sol : d'abord tous les mid (arrière-plan), puis tous les overlays (premier plan)
        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="mid")
        for section in self.ground_sections:
            section.draw(screen, self.camera_offset_x, self.camera_offset_y, layer="overlay")

        # Éléments de gameplay
        for el in self.elements:
            el.draw(screen, self.camera_offset_x, self.camera_offset_y)
        for el in self.elements:
            if isinstance(el, MobilePlatform):
                el.draw(screen, self.camera_offset_x, self.camera_offset_y, self.player.rect)
            else:
                el.draw(screen, self.camera_offset_x, self.camera_offset_y)
        # Joueur
        self.player.draw(screen, self.camera_offset_x, self.camera_offset_y)

        # Afficher le timer
        show_time(screen, self.game.timer, self.font)

        # Bouton Dev Mode
        super().draw(screen)

    def enter(self):
        self.game.timer.start()

    def exit(self):
        self.game.timer.pause()
        # Réinitialise le timer pour la prochaine partie
        self.game.timer.accumulated_time = 0
        self.game.timer.running = False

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

        # Détection : joueur frappe le bas d'un LuckyCrousty
        for el in self.elements:
            if isinstance(el, LuckyCrousty) and not el.activated:
                horiz = (self.player.rect.left < el.rect.right and self.player.rect.right > el.rect.left)
                vert = (self.player.old_top > el.rect.bottom and self.player.rect.top <= el.rect.bottom)
                if horiz and vert:
                    el.activated = True

        # Limites du niveau
        if self.player.rect.right > self.level_width:
            self.player.rect.right = self.level_width

        # Fin du niveau : le joueur atteint le bord droit
        if self.player.rect.right >= self.level_width:
            if self.game.timer.running:
                self.game.timer.pause()

        # Caméra
        self.camera_offset_x = max(
            0,
            min(
                self.player.rect.centerx - (self.game.screen_width / 2),
                self.level_width - self.game.screen_width
            )
        )
        self.camera_offset_y = max(
            0,
            min(
                self.player.rect.centery - (self.game.screen_height / 2),
                self.level_height - self.game.screen_height
            )
        )
