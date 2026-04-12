import pygame
from src.scenes.cutscenes.base_cutscene import BaseCutscene, _load_cutscene_image


class IntroCutscene(BaseCutscene):
    def __init__(self, game):
        self.asking_name = False
        self.typed_name = ""
        super().__init__(game)
        self.game.player_name = "Joueur"  # Nom par défaut
        self.game.texte_didacticiel = "Écris ton pseudo ici :"

    def get_jefe_images(self):
        # OPTIM: Utilise le cache d'images
        return [
            _load_cutscene_image(self.base_path, "elements", "jefe_intro_crying.png"),
            _load_cutscene_image(self.base_path, "elements", "jefe_intro_sit.png")
        ]

    def get_cloud_config(self):
        return {"count": 50, "states": ["polluted"]}

    def get_background_image(self):
        return "background_polluted.png"

    def get_city_image(self):
        return "polluted.png"

    def get_ground_image(self):
        return "ground_1/polluted/ground_mid_1.png"

    def get_player_start_pos(self):
        return -100, 0

    def get_jefe_start_pos(self):
        return 1000, 0

    def get_next_scene(self):
        return "level1"

    def get_messages(self):
        return [
            ("Bienvenue à Zigo-Town !", "bottom_center", 3, lambda: self.move_player_to(100, 3)),
            ("Autrefois, l'air sentait bon la frite et le soleil brillait.", "bottom_center", 4, None),
            ("Mais aujourd'hui...", "bottom_center", 2, None),
            ("Beurk ! La pollution a tout recouvert.", "bottom_center", 3, None),
            (None, None, 2, None),
            ("Regarde-moi ça, petit employé...", "top_right", 3, None),
            ("Dis-moi, comment t'appelles-tu ?", "top_right", 999, self.start_asking_name),
            ("Enchanté {name} ! Mes fourneaux sont couverts de saleté et mes frites ont un goût de poisson !",
             "top_right", 5, None),
            ("Je ne peux plus cuisiner dans cette déchetterie !", "top_right", 4, None),
            (None, None, 2, lambda: self.move_player_to(900, 5)),
            ("Ne t'en fais pas, Chef !", "top_left", 3, None),
            ("Je vais mettre mes chaussures et nettoyer tout ça.", "top_left", 4, None),
            ("C'est vrai ?!?", "top_right", 2, lambda: self.set_jefe_animation(1)),
            (None, None, 2, None),
            ("Dans ce cas, il faut que tu élimines toutes les ordures de la ville...", "top_right", 5, None),
            ("...comme ça, le vent soufflera et chassera ce vilain nuage de saleté !", "top_right", 4, None),
            ("Ah et j'allais oublier, utilises Q/D ou ←/→ pour te déplacer...", "top_right", 6, None),
            ("...ESPACE pour sauter et Z ou ↑ pour monter les échelles !", "top_right", 6, None),
            ("C'est le moment ! Saute, cours et attrape tous les déchets.", "bottom_center", 4, None),
            ("En route pour le premier niveau !", "bottom_center", 3, lambda: self.move_player_to(1400, 3))
        ]

    def start_asking_name(self):
        """Action déclenchée par le dialogue pour afficher la saisie de texte"""
        self.asking_name = True
        return False

    def handle_events(self, event):
        if self.asking_name:
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_RETURN:
                    if len(self.typed_name) > 0:
                        self.game.player_name = self.typed_name
                        self.asking_name = False
                        self.current_action = None
                        next_msg = list(self.messages[self.current_message_index + 1])
                        next_msg[0] = next_msg[0].replace("{name}", self.typed_name)
                        self.messages[self.current_message_index + 1] = tuple(next_msg)
                        self.next_message()

                elif event.key == pygame.K_BACKSPACE:
                    self.typed_name = self.typed_name[:-1]

                else:
                    if event.unicode.isprintable() and len(self.typed_name) < 15:
                        self.typed_name += event.unicode
        else:
            super().handle_events(event)

    def draw(self, screen):
        super().draw(screen)

        # Dessiner l'interface de saisie de nom (spécifique à intro)
        if self.asking_name:
            prompt_font = pygame.font.Font(None, 40)
            input_font = pygame.font.Font(None, 48)

            prompt_text = getattr(self.game, "texte_didacticiel", "")
            prompt_surface = prompt_font.render(prompt_text, True, (255, 255, 255))

            text_surface = input_font.render(self.typed_name + "_", True, (255, 255, 255))
            rect = text_surface.get_rect(center=(self.game.screen_width // 2, self.game.screen_height // 2))
            prompt_rect = prompt_surface.get_rect(midbottom=(rect.centerx, rect.top - 12))

            ui_rect = rect.union(prompt_rect)
            bg_rect = ui_rect.inflate(40, 40)
            pygame.draw.rect(screen, (0, 0, 0), bg_rect)
            pygame.draw.rect(screen, (255, 255, 255), bg_rect, 2)

            screen.blit(prompt_surface, prompt_rect)
            screen.blit(text_surface, rect)