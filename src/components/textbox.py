import pygame

_unicode_font_cache = {}


def _get_unicode_font(size):
    if size in _unicode_font_cache:
        return _unicode_font_cache[size]

    target_height = pygame.font.Font(None, size).get_height()

    for name in ['segoeui', 'arial', 'freesans', 'dejavusans']:
        best_font = None
        best_diff = float('inf')
        for s in range(max(1, size - 20), size + 21):
            f = pygame.font.SysFont(name, s)
            diff = abs(f.get_height() - target_height)
            if diff < best_diff:
                best_diff = diff
                best_font = f
            if diff == 0:
                break
        if best_font is not None:
            _unicode_font_cache[size] = best_font
            return best_font

    _unicode_font_cache[size] = pygame.font.Font(None, size)
    return _unicode_font_cache[size]


def _render_line_mixed(text, ascii_font, unicode_font, color):
    line_height = ascii_font.get_linesize()

    segments = []
    current = ""
    current_is_unicode = None
    for char in text:
        char_is_unicode = ord(char) > 255
        if current_is_unicode is None:
            current_is_unicode = char_is_unicode
        if char_is_unicode != current_is_unicode:
            segments.append((current, current_is_unicode))
            current = char
            current_is_unicode = char_is_unicode
        else:
            current += char
    if current:
        segments.append((current, current_is_unicode))

    surfaces = []
    for seg_text, seg_is_unicode in segments:
        font = unicode_font if seg_is_unicode else ascii_font
        surfaces.append(font.render(seg_text, True, color))

    if not surfaces:
        return pygame.Surface((1, line_height), pygame.SRCALPHA)

    total_width = max(1, sum(s.get_width() for s in surfaces))
    result = pygame.Surface((total_width, line_height), pygame.SRCALPHA)
    x = 0
    for surf in surfaces:
        y = max(0, (line_height - surf.get_height()) // 2)
        result.blit(surf, (x, y))
        x += surf.get_width()
    return result


def _draw_rounded_rect(surface, rect, color, radius):
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def _render_multiline_text(lines, font, color, unicode_font=None):
    if not lines:
        return pygame.Surface((0, 0), pygame.SRCALPHA)

    line_height = font.get_linesize()

    line_surfaces = []
    for line in lines:
        has_unicode = unicode_font and any(ord(c) > 255 for c in line)
        if has_unicode:
            surf = _render_line_mixed(line, font, unicode_font, color)
        else:
            surf = font.render(line, True, color)
        line_surfaces.append(surf)

    max_width = max(s.get_width() for s in line_surfaces)
    total_height = line_height * len(line_surfaces)

    surface = pygame.Surface((max_width, total_height), pygame.SRCALPHA)
    for i, line_surface in enumerate(line_surfaces):
        x = (max_width - line_surface.get_width()) // 2
        surface.blit(line_surface, (x, i * line_height))

    return surface


def _wrap_text(text, font, max_width):
    words = text.split(' ')
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + (" " if current_line else "") + word
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


class TextBox:
    def __init__(self, game, font_size=36):
        self.game = game
        self.base_font_size = font_size
        self.font = pygame.font.Font(None, font_size)
        self.padding = 20
        self.margin = 20
        self.bubble_radius = 20
        self.tail_size = 20

    def _draw_speech_bubble(self, screen, text, position, character_rect=None):
        text_color = (50, 50, 50)

        max_bubble_width = self.game.screen_width - self.margin * 2 - self.padding * 2

        font_size = self.base_font_size
        font = pygame.font.Font(None, font_size)
        unicode_font = _get_unicode_font(font_size)

        lines = _wrap_text(text, font, max_bubble_width)
        text_surface = _render_multiline_text(lines, font, text_color, unicode_font)

        box_width = text_surface.get_width() + self.padding * 2
        box_height = text_surface.get_height() + self.padding * 2

        if character_rect:
            tail_target_x = character_rect.centerx
            tail_target_y = character_rect.top
        else:
            if position == 'top_left':
                tail_target_x = self.margin + 50
                tail_target_y = self.game.screen_height // 2
            else:
                tail_target_x = self.game.screen_width - self.margin - 50
                tail_target_y = self.game.screen_height // 2

        box_rect = pygame.Rect(0, 0, box_width, box_height)
        box_rect.midbottom = (tail_target_x, tail_target_y - self.tail_size - 5)

        if box_rect.left < self.margin:
            box_rect.left = self.margin
        if box_rect.right > self.game.screen_width - self.margin:
            box_rect.right = self.game.screen_width - self.margin

        if box_rect.top < self.margin:
            box_rect.top = self.margin

        tail_attach_x = max(box_rect.left + 30, min(tail_target_x, box_rect.right - 30))

        surface_width = box_rect.width + 20
        surface_height = box_rect.height + self.tail_size + 20
        bubble_surface = pygame.Surface((surface_width, surface_height), pygame.SRCALPHA)

        bubble_color = (255, 255, 255, 240)
        border_color = (180, 180, 180, 255)

        main_rect = pygame.Rect(10, 10, box_rect.width, box_rect.height)

        _draw_rounded_rect(bubble_surface, main_rect.inflate(4, 4),
                               border_color, self.bubble_radius)

        _draw_rounded_rect(bubble_surface, main_rect,
                               bubble_color, self.bubble_radius)

        local_tail_attach_x = tail_attach_x - box_rect.left + 10
        tail_points = [
            (local_tail_attach_x - 12, main_rect.bottom - 2),
            (local_tail_attach_x + 12, main_rect.bottom - 2),
            (local_tail_attach_x, main_rect.bottom + self.tail_size)
        ]

        pygame.draw.polygon(bubble_surface, bubble_color, tail_points)
        pygame.draw.line(bubble_surface, border_color, tail_points[0], tail_points[2], 2)
        pygame.draw.line(bubble_surface, border_color, tail_points[1], tail_points[2], 2)

        screen.blit(bubble_surface, (box_rect.left - 10, box_rect.top - 10))

        text_rect = text_surface.get_rect(center=box_rect.center)
        screen.blit(text_surface, text_rect)

    def draw(self, screen, text, position, character_rect=None):
        if position in ['top_left', 'top_right']:
            self._draw_speech_bubble(screen, text, position, character_rect)
        else:
            text_color = (255, 255, 255)

            max_width = self.game.screen_width - self.margin * 4
            font = pygame.font.Font(None, self.base_font_size)
            unicode_font = _get_unicode_font(self.base_font_size)
            lines = _wrap_text(text, font, max_width)
            text_surface = _render_multiline_text(lines, font, text_color, unicode_font)

            box_rect = text_surface.get_rect().inflate(self.padding * 2, self.padding * 2)

            if position == 'bottom_center':
                box_rect.midbottom = (self.game.screen_width / 2, self.game.screen_height - self.margin)
            else:
                box_rect.center = (self.game.screen_width / 2, self.game.screen_height / 2)

            background_surface = pygame.Surface(box_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(background_surface, (0, 0, 0, 200),
                           background_surface.get_rect(),
                           border_radius=15)

            pygame.draw.rect(background_surface, (100, 100, 100, 150),
                           background_surface.get_rect(),
                           width=2, border_radius=15)

            screen.blit(background_surface, box_rect.topleft)

            text_rect = text_surface.get_rect(center=box_rect.center)
            screen.blit(text_surface, text_rect)
