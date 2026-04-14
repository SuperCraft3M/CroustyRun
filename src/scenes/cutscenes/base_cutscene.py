import random
import os
import pygame
from src.scenes.scene import Scene
from src.components.textbox import TextBox
from src.components.game_elements import RandomCloud
from src.utils.functions import resource_path


_cutscene_image_cache = {}


def _load_cutscene_image(base_path, *path_parts, convert_alpha=True):
    key = os.path.join(base_path, *path_parts)
    if key not in _cutscene_image_cache:
        full_path = os.path.join(base_path, *path_parts)
        if convert_alpha:
            _cutscene_image_cache[key] = pygame.image.load(full_path).convert_alpha()
        else:
            _cutscene_image_cache[key] = pygame.image.load(full_path).convert()
    return _cutscene_image_cache[key]


class BaseCutscene(Scene):
    _player_images_cache = None
    _player_images_flipped_cache = None

    def __init__(self, game):
        super().__init__(game)
        self.base_path = resource_path("assets")
        self.textbox = TextBox(game)
        self.screen_height = pygame.display.get_surface().get_height()

        self.backgroundImg = _load_cutscene_image(
            self.base_path, "backgrounds", self.get_background_image(), convert_alpha=False)
        self.cityImg = _load_cutscene_image(
            self.base_path, "backgrounds", self.get_city_image())
        self.ground = _load_cutscene_image(
            self.base_path, "backgrounds", self.get_ground_image())

        self.background_rect = self.backgroundImg.get_rect(topleft=(0, 0))
        self.ground_rects = []
        for i in range(4):
            rect = self.ground.get_rect(bottomleft=(i * self.ground.get_width(), self.screen_height))
            self.ground_rects.append(rect)
        self.city_rect = self.cityImg.get_rect(bottomleft=(0, self.ground_rects[0].top))
        self.city_rect2 = self.cityImg.get_rect(bottomleft=(self.city_rect.right, self.ground_rects[0].top))

        if BaseCutscene._player_images_cache is None:
            BaseCutscene._player_images_cache = [
                _load_cutscene_image(self.base_path, "elements", "player1.png"),
                _load_cutscene_image(self.base_path, "elements", "player2.png"),
                _load_cutscene_image(self.base_path, "elements", "player3.png")
            ]
            BaseCutscene._player_images_flipped_cache = [
                pygame.transform.flip(img, True, False) for img in BaseCutscene._player_images_cache
            ]
        self.playerImg = BaseCutscene._player_images_cache
        self.playerImgFlipped = BaseCutscene._player_images_flipped_cache

        self.jefeImg = self.get_jefe_images()

        player_start = self.get_player_start_pos()
        jefe_start = self.get_jefe_start_pos()
        self.player_rect = self.playerImg[0].get_rect(bottomleft=(player_start[0], self.ground_rects[0].top))
        self.jefe_rect = self.jefeImg[0].get_rect(bottomleft=(jefe_start[0], self.ground_rects[0].top))

        self.player_animation_index = 0
        self.player_animation_timer = 0
        self.player_animation_delay = 8
        self.player_direction = 1

        self.jefe_animation_index = 0

        self.messages = self.get_messages()
        self.current_message_index = 0

        self.current_action = None

        self.ground_walk_sound = pygame.mixer.Sound(resource_path("assets/sounds/ground.mp3"))
        self.is_ground_sound_playing = False

        self.jefe_sounds = [
            pygame.mixer.Sound(resource_path("assets/sounds/jefe_1.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/jefe_2.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/jefe_3.mp3")),
        ]
        self.player_sounds = [
            pygame.mixer.Sound(resource_path("assets/sounds/player_1.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/player_2.mp3")),
        ]
        self.narrator_sounds = [
            pygame.mixer.Sound(resource_path("assets/sounds/narrator_1.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/narrator_2.mp3")),
            pygame.mixer.Sound(resource_path("assets/sounds/narrator_3.mp3")),
        ]

        self._init_timer(play_sound=False)

        self.clouds = []
        cloud_config = self.get_cloud_config()
        if cloud_config:
            screen_width = game.screen_width
            screen_height = game.screen_height
            num_clouds = cloud_config["count"]
            states = cloud_config["states"]
            for i in range(num_clouds):
                state = states[i % len(states)]
                cloud = RandomCloud(
                    x=random.randint(0, screen_width),
                    bottom_y=random.randint(50, int(screen_height * 0.4)),
                    state=state,
                    speed=random.uniform(0.3, 1.0),
                    level_width=screen_width + 200
                )
                self.clouds.append(cloud)

    def get_cloud_config(self):
        return None

    def get_jefe_images(self):
        raise NotImplementedError("Les sous-classes doivent implémenter get_jefe_images()")

    def get_background_image(self):
        return "background_polluted.png"

    def get_city_image(self):
        return "polluted.png"

    def get_ground_image(self):
        return "ground_1/clean/ground_mid_1.png"

    def get_player_start_pos(self):
        return -100, 0

    def get_jefe_start_pos(self):
        return 1000, 0

    def get_messages(self):
        raise NotImplementedError("Les sous-classes doivent implémenter get_messages()")

    def get_next_scene(self):
        raise NotImplementedError("Les sous-classes doivent implémenter get_next_scene()")

    def _init_timer(self, play_sound=True):
        if self.current_message_index < len(self.messages):
            timer_seconds = self.messages[self.current_message_index][2]
            self.timer = timer_seconds * 60
            if len(self.messages[self.current_message_index]) > 3:
                self.current_action = self.messages[self.current_message_index][3]
            else:
                self.current_action = None
            if play_sound:
                self._play_dialogue_sound()
        else:
            self.timer = 0
            self.current_action = None

    def _play_dialogue_sound(self):
        if self.current_message_index >= len(self.messages):
            return

        message = self.messages[self.current_message_index]
        text = message[0]
        position = message[1]

        if not text:
            return

        if position == "top_right":
            random.choice(self.jefe_sounds).play()
        elif position == "top_left":
            random.choice(self.player_sounds).play()
        elif position == "bottom_center":
            random.choice(self.narrator_sounds).play()

    def handle_events(self, event):
        super().handle_events(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if not self.current_action:
                self.next_message()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._stop_ground_sound()
            self.game.change_scene("pause_menu")
            return

    def enter(self):
        self._play_dialogue_sound()

    def exit(self):
        self._stop_ground_sound()

    def update(self):
        for cloud in self.clouds:
            cloud.update()

        action_complete = True
        if self.current_action:
            result = self.current_action()
            action_complete = result if result is not None else True

        self.timer -= 1
        if self.timer <= 0 and action_complete:
            self.next_message()

    def next_message(self):
        self.current_message_index += 1
        if self.current_message_index >= len(self.messages):
            self.game.change_scene(self.get_next_scene())
        else:
            self._init_timer()

    def move_player_to(self, target_x, speed=3):
        if self.player_rect.x < target_x:
            self.player_direction = 1
            self.player_rect.x += speed
            if not self.is_ground_sound_playing:
                self.ground_walk_sound.play(-1)
                self.is_ground_sound_playing = True
            if self.player_rect.x >= target_x:
                self.player_rect.x = target_x
                self._stop_ground_sound()
                return True
        elif self.player_rect.x > target_x:
            self.player_direction = -1
            self.player_rect.x -= speed
            if not self.is_ground_sound_playing:
                self.ground_walk_sound.play(-1)
                self.is_ground_sound_playing = True
            if self.player_rect.x <= target_x:
                self.player_rect.x = target_x
                self._stop_ground_sound()
                return True
        else:
            self._stop_ground_sound()
            return True

        self._animate_player()
        return False

    def _stop_ground_sound(self):
        if self.is_ground_sound_playing:
            self.ground_walk_sound.stop()
            self.is_ground_sound_playing = False

    def move_jefe_to(self, target_x, speed=3):
        if self.jefe_rect.x < target_x:
            self.jefe_rect.x += speed
            if not self.is_ground_sound_playing:
                self.ground_walk_sound.play(-1)
                self.is_ground_sound_playing = True
            if self.jefe_rect.x >= target_x:
                self.jefe_rect.x = target_x
                self._stop_ground_sound()
                return True
        elif self.jefe_rect.x > target_x:
            self.jefe_rect.x -= speed
            if not self.is_ground_sound_playing:
                self.ground_walk_sound.play(-1)
                self.is_ground_sound_playing = True
            if self.jefe_rect.x <= target_x:
                self.jefe_rect.x = target_x
                self._stop_ground_sound()
                return True
        else:
            self._stop_ground_sound()
            return True

        return False

    def set_player_animation(self, index):
        self.player_animation_index = index
        return True

    def set_jefe_animation(self, index):
        self.jefe_animation_index = index
        return True

    def _animate_player(self):
        self.player_animation_timer += 1
        if self.player_animation_timer >= self.player_animation_delay:
            self.player_animation_timer = 0
            self.player_animation_index = (self.player_animation_index + 1) % 3

    def draw(self, screen):
        screen.blit(self.backgroundImg, self.background_rect)

        screen.blit(self.cityImg, self.city_rect)
        screen.blit(self.cityImg, self.city_rect2)

        for cloud in self.clouds:
            cloud.draw(screen)

        for rect in self.ground_rects:
            screen.blit(self.ground, rect)

        if self.player_direction == 1:
            player_img = self.playerImg[self.player_animation_index]
        else:
            player_img = self.playerImgFlipped[self.player_animation_index]
        screen.blit(player_img, self.player_rect)

        screen.blit(self.jefeImg[self.jefe_animation_index], self.jefe_rect)

        if self.current_message_index < len(self.messages):
            text, position, _, *rest = self.messages[self.current_message_index]
            if text:
                if position == "top_left":
                    character_rect = self.player_rect
                elif position == "top_right":
                    character_rect = self.jefe_rect
                else:
                    character_rect = None
                self.textbox.draw(screen, text, position, character_rect)

        super().draw(screen)
