import os
import threading
import pygame
from src.config import DB_CONFIG
from src.scenes.scene import Scene

class Leaderboard(Scene):
    def __init__(self, game):
        super().__init__(game)

        # Polices
        self.title_font = pygame.font.Font(None, 74)
        self.score_font = pygame.font.Font(None, 48)
        self.message_font = pygame.font.Font(None, 36)

        # Positions
        center_x = self.game.screen_width / 2
        screen_height = self.game.screen_height

        # Charger les éléments de fond
        self.background_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "blue.png")
        ).convert()
        self.ground = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "backgrounds", "ground.png")
        ).convert_alpha()

        # Charger le bouton retour
        self.back_button_img = pygame.image.load(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "elements", "button_main.png")
        ).convert_alpha()

        # Position des éléments de fond
        self.background_rect = self.background_img.get_rect(topleft=(0, 0))
        self.ground_rect = self.ground.get_rect(bottomleft=(0, screen_height))

        # Position du bouton retour
        self.back_button_rect = self.back_button_img.get_rect(midbottom=(center_x, screen_height - 50))

        # Titre
        self.title_text = self.title_font.render("CLASSEMENT", True, (255, 255, 255))
        self.title_rect = self.title_text.get_rect(centerx=center_x, top=30)

        # État des données
        self.scores = []
        self.loading = True
        self.error_message = None
        self.scores_rendered = []  # Cache

        # Son
        self.click_sound = pygame.mixer.Sound(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "sounds", "click.mp3"))

        # OPTIM: Cache pour les textes statiques (pré-rendus une seule fois)
        self._cached_loading_text = self.message_font.render("Chargement...", True, (255, 255, 255))
        self._cached_no_score_text = self.message_font.render("Aucun score enregistré", True, (200, 200, 200))
        self._cached_error_text = None  # Rendu à la demande car le message peut varier
        self._last_error_message = None


    def enter(self):
        """Appelé quand on entre dans la scène - charge les scores"""
        self.loading = True
        self.error_message = None
        self.scores = []
        self.scores_rendered = []

        # Charger les scores dans un thread pour ne pas bloquer le jeu
        thread = threading.Thread(target=self._fetch_scores_thread)
        thread.daemon = True
        thread.start()

    def _fetch_scores_thread(self):
        """Thread qui récupère les scores depuis la BDD"""
        scores, error = fetch_leaderboard_scores()
        self.scores = scores
        self.error_message = error
        self.loading = False
        self._render_scores()

    def _render_scores(self):
        """Pré-rend les textes des scores pour optimiser le draw"""
        self.scores_rendered = []

        if self.error_message:
            return

        for i, (pseudo, temps) in enumerate(self.scores):
            position = i + 1
            # Formater le temps (supposant que c'est en secondes)
            temps_str = self._format_time(temps)
            text = f"{position}. {pseudo} - {temps_str}"

            # Couleur différente pour le podium
            if position == 1:
                color = (255, 215, 0)  # Or
            elif position == 2:
                color = (192, 192, 192)  # Argent
            elif position == 3:
                color = (205, 127, 50)  # Bronze
            else:
                color = (255, 255, 255)  # Blanc

            rendered = self.score_font.render(text, True, color)
            self.scores_rendered.append(rendered)

    def _format_time(self, seconds):
        """Formate un temps en secondes en MM:SS.mmm"""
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
        # Fond
        screen.blit(self.background_img, self.background_rect)
        screen.blit(self.ground, self.ground_rect)

        # Titre
        screen.blit(self.title_text, self.title_rect)

        # Contenu
        center_x = self.game.screen_width / 2
        start_y = 120

        if self.loading:
            # OPTIM: Utilise le texte pré-rendu
            loading_rect = self._cached_loading_text.get_rect(centerx=center_x, centery=self.game.screen_height / 2)
            screen.blit(self._cached_loading_text, loading_rect)

        elif self.error_message:
            # OPTIM: Cache le texte d'erreur (ne re-rend que si le message change)
            if self._last_error_message != self.error_message:
                self._last_error_message = self.error_message
                self._cached_error_text = self.message_font.render(self.error_message, True, (255, 100, 100))
            error_rect = self._cached_error_text.get_rect(centerx=center_x, centery=self.game.screen_height / 2)
            screen.blit(self._cached_error_text, error_rect)

        elif not self.scores:
            # OPTIM: Utilise le texte pré-rendu
            no_score_rect = self._cached_no_score_text.get_rect(centerx=center_x, centery=self.game.screen_height / 2)
            screen.blit(self._cached_no_score_text, no_score_rect)

        else:
            # Afficher les scores
            for i, rendered in enumerate(self.scores_rendered):
                rect = rendered.get_rect(centerx=center_x, top=start_y + i * 50)
                screen.blit(rendered, rect)

        # Bouton retour
        screen.blit(self.back_button_img, self.back_button_rect)

        super().draw(screen)


def fetch_leaderboard_scores(limit=9):
    """
    Récupère les meilleurs scores depuis la base de données MySQL.

    Returns:
        tuple: (liste de scores, message d'erreur ou None)
    """
    try:
        import mysql.connector
    except ImportError:
        return [], "Module mysql-connector non installé"

    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            connect_timeout=5
        )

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

    except mysql.connector.Error as err:
        if err.errno == mysql.connector.errorcode.CR_CONN_HOST_ERROR:
            return [], "Aucune connexion internet"
        elif err.errno == mysql.connector.errorcode.ER_ACCESS_DENIED_ERROR:
            return [], "Erreur d'authentification"
        elif err.errno == mysql.connector.errorcode.ER_BAD_DB_ERROR:
            return [], "Base de données introuvable"
        else:
            return [], "Aucune connexion internet"
    except Exception as e:
        return [], "Aucune connexion internet"


def add_score(pseudo, temps):
    """
    Ajoute un nouveau score dans la base de données.

    Args:
        pseudo: Le pseudo du joueur
        temps: Le temps réalisé (en secondes, float)

    Returns:
        tuple: (succès: bool, message: str)
    """
    try:
        import mysql.connector
    except ImportError:
        return False, "Module mysql-connector non installé"

    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            connect_timeout=5
        )

        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO scores (pseudo, temps)
            VALUES (%s, %s)
        """, (pseudo, temps))

        connection.commit()
        cursor.close()
        connection.close()

        return True, "Score enregistré avec succès"

    except mysql.connector.Error as err:
        if err.errno == mysql.connector.errorcode.CR_CONN_HOST_ERROR:
            return False, "Aucune connexion internet"
        elif err.errno == mysql.connector.errorcode.ER_ACCESS_DENIED_ERROR:
            return False, "Erreur d'authentification"
        else:
            return False, f"Erreur: {err}"
    except Exception as e:
        return False, f"Erreur: {str(e)}"


def add_score_async(pseudo, temps, callback=None):
    """
    Ajoute un score de manière asynchrone (non-bloquante).

    Args:
        pseudo: Le pseudo du joueur
        temps: Le temps réalisé
        callback: Fonction appelée avec (succès, message) une fois terminé
    """
    def thread_func():
        success, message = add_score(pseudo, temps)
        if callback:
            callback(success, message)

    thread = threading.Thread(target=thread_func)
    thread.daemon = True
    thread.start()
