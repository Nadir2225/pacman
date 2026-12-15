import pygame
from pathlib import Path


class Text:
    def __init__(
        self,
        text: str,
        font_path: Path | None = None,
        color: tuple[int, int, int] = (255, 255, 255),
        background_color: tuple[int, ...] | None = None,
    ):
        self.text = text
        self.font_path = font_path
        self.color = color
        self.text_surface: pygame.Surface | None = None
        self.font: pygame.font.Font | None = None
        self.background_color = background_color

    def fit_font(
        self, max_width: float, max_height: float | None
    ) -> tuple[int, int, int, pygame.font.Font]:
        """Grow the font size until the rendered text fills the given box.

        Returns the font size, the text width and height it reaches, and the
        font itself.
        """
        font_size = 1
        text_width = 1
        text_height = 1
        if max_height:
            while text_height < max_height:
                font = pygame.Font(self.font_path, font_size)
                text_width, text_height = font.size(self.text)
                font_size += 1
        else:
            while text_width < max_width:
                font = pygame.Font(self.font_path, font_size)
                text_width, text_height = font.size(self.text)
                font_size += 1
        self.font = font
        return (font_size, text_width, text_height, font)

    def _get_text_surface(
        self, max_width: float, max_height: float | None
    ) -> pygame.Surface:
        if not self.font:
            _, __, ___, self.font = self.fit_font(max_width, max_height)
        return self.font.render(self.text, True, self.color, self.background_color)

    def draw(
        self,
        surface: pygame.Surface,
        text_max_width: float,
        text_max_height: float | None,
        x: float,
        y: float,
    ) -> None:
        if not self.text_surface:
            self.text_surface = self._get_text_surface(text_max_width, text_max_height)
        if text_max_height:
            # Centre the text in the surface it is drawn on.
            surface_width = surface.get_width()
            surface_height = surface.get_height()
            text_width = self.text_surface.get_width()
            text_height = self.text_surface.get_height()
            x = (surface_width / 2) - (text_width / 2)
            y = (surface_height / 2) - (text_height / 3)
        surface.blit(self.text_surface, (x, y))
