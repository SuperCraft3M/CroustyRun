import threading
import pygame
from src.config import DB_CONFIG
from src.scenes.scene import Scene
from src.utils.functions import resource_path

class Leaderboard(Scene):
    def __init__(self, game):
        super().__init__(game)

        self.title_font = pygame.font.Font(None, 74)
        self.score_font = pygame.font.Font(None, 48)
        self.message_font = pygame.font.Font(None, 36)

        center_x = self.game.screen_width / 2
        screen_height = self.game.screen_height

        self.background_img = pygame.image.load(
            resource_path("assets/backgrounds/blue.png")
        ).convert()
        self.ground = pygame.image.load(
            resource_path("assets/backgrounds/ground.png")
        ).convert_alpha()

        self.back_button_img = pygame.image.load(
            resource_path("assets/elements/button_main.png")
        ).convert_alpha()

        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        self.back_button_rect = self.back_button_img.get_rect(midbottom=(center_x, screen_height - 50))

        self.title_text = self.title_font.render("CLASSEMENT", True, (255, 255, 255))
        self.title_rect = self.title_text.get_rect(centerx=center_x, top=30)

        self.scores = []
        self.loading = True
        self.error_message = None
        self.scores_rendered = []

        self.click_sound = pygame.mixer.Sound(resource_path("assets/sounds/click.mp3"))

        self._cached_loading_text = self.message_font.render("Chargement...", True, (255, 255, 255))
        self._cached_no_score_text = self.message_font.render("Aucun score enregistré", True, (200, 200, 200))
        self._cached_error_text = None
        self._last_error_message = None


    def enter(self):
        self.loading = True
        self.error_message = None
        self.scores = []
        self.scores_rendered = []

        thread = threading.Thread(target=self._fetch_scores_thread)
        thread.daemon = True
        thread.start()

    def _fetch_scores_thread(self):
        scores, error = fetch_leaderboard_scores()
        self.scores = scores
        self.error_message = error
        self.loading = False
        self._render_scores()

    def _render_scores(self):
        self.scores_rendered = []

        if self.error_message:
            return

        for i, (pseudo, temps) in enumerate(self.scores):
            position = i + 1
            temps_str = self._format_time(temps)
            text = f"{position}. {pseudo} - {temps_str}"

            if position == 1:
                color = (255, 215, 0)
            elif position == 2:
                color = (192, 192, 192)
            elif position == 3:
                color = (205, 127, 50)
            else:
                color = (255, 255, 255)

            rendered = self.score_font.render(text, True, color)
            self.scores_rendered.append(rendered)

    def _format_time(self, seconds):
        if seconds is None:
            return "N/A"
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes:02d}:{secs:05.2f}"

    def handle_events(self, event):
        super().handle_events(event)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button_rect.collidepoint(event.pos):
                self.click_sound.play()

                self.game.change_scene("main_menu")

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.change_scene("main_menu")

    def draw(self, screen):
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        screen.blit(self.title_text, self.title_rect)

        center_x = self.game.screen_width / 2
        start_y = 120

        if self.loading:
            loading_rect = self._cached_loading_text.get_rect(centerx=center_x, centery=self.game.screen_height / 2)
            screen.blit(self._cached_loading_text, loading_rect)

        elif self.error_message:
            if self._last_error_message != self.error_message:
                self._last_error_message = self.error_message
                self._cached_error_text = self.message_font.render(self.error_message, True, (255, 100, 100))
            error_rect = self._cached_error_text.get_rect(centerx=center_x, centery=self.game.screen_height / 2)
            screen.blit(self._cached_error_text, error_rect)

        elif not self.scores:
            no_score_rect = self._cached_no_score_text.get_rect(centerx=center_x, centery=self.game.screen_height / 2)
            screen.blit(self._cached_no_score_text, no_score_rect)

        else:
            for i, rendered in enumerate(self.scores_rendered):
                rect = rendered.get_rect(centerx=center_x, top=start_y + i * 50)
                screen.blit(rendered, rect)

        screen.blit(self.back_button_img, self.back_button_rect)

        super().draw(screen)


def _connect_db():
    """Crée une connexion PyMySQL à partir de DB_CONFIG."""
    import pymysql

    if not all(DB_CONFIG.get(k) for k in ("host", "user", "database")):
        raise ValueError("Base de données non configurée")

    return pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        connect_timeout=5,
    )


def fetch_leaderboard_scores(limit=9):
    try:
        import pymysql
    except ImportError:
        return [], "Module pymysql non installé"

    try:
        connection = _connect_db()

        cursor = connection.cursor()
        cursor.execute("""
            SELECT pseudo, temps
            FROM scores
            ORDER BY temps ASC
            LIMIT %s
        """, (limit,))

        scores = cursor.fetchall()

        cursor.close()
        connection.close()

        return scores, None

    except ValueError as err:
        return [], str(err)
    except pymysql.err.OperationalError as err:
        error_code = err.args[0] if err.args else None
        if error_code == 2003:
            return [], "Aucune connexion internet"
        elif error_code == 1045:
            return [], "Erreur d'authentification"
        elif error_code == 1049:
            return [], "Base de données introuvable"
        else:
            return [], "Aucune connexion internet"
    except Exception:
        return [], "Aucune connexion internet"


def add_score(pseudo, temps):
    try:
        import pymysql
    except ImportError:
        return False, "Module pymysql non installé"

    try:
        connection = _connect_db()

        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO scores (pseudo, temps)
            VALUES (%s, %s)
        """, (pseudo, temps))

        connection.commit()
        cursor.close()
        connection.close()

        return True, "Score enregistré avec succès"

    except ValueError as err:
        return False, str(err)
    except pymysql.err.OperationalError as err:
        error_code = err.args[0] if err.args else None
        if error_code == 2003:
            return False, "Aucune connexion internet"
        elif error_code == 1045:
            return False, "Erreur d'authentification"
        else:
            return False, f"Erreur: {err}"
    except Exception as e:
        return False, f"Erreur: {str(e)}"


def add_score_async(pseudo, temps, callback=None):
    def thread_func():
        success, message = add_score(pseudo, temps)
        if callback:
            callback(success, message)

    thread = threading.Thread(target=thread_func)
    thread.daemon = True
    thread.start()
