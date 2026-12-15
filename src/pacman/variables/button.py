import pygame
from src.pacman.text import Text
from pathlib import Path


class Button:
    def __init__(
        self,
        width: float,
        height: float,
        x: float,
        y: float,
        text: str,
        text_color: tuple[int, int, int],
        font_path: Path | None,
        idle_color: tuple[int, int, int],
        hovered_color: tuple[int, int, int],
        clicked_color: tuple[int, int, int],
        transparency: int | None = None,
    ):
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.idle_color = idle_color
        self.hovered_color = hovered_color
        self.clicked_color = clicked_color
        self.button_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self.button_text = Text(text, font_path, text_color)
        self.mouse_inside = False
        self.mouse_clicked = False
        self.flag = True
        self.text_height: float | None = None
        self.text_width: float | None = None
        self.text_x: float = 0
        self.text_y: float = 0
        self.transparency = transparency

    def mouse_is_inside(
        self, mouse_x: int, mouse_y: int, tab_x: float, tab_y: float
    ) -> bool:
        x = self.x + tab_x
        y = self.y + tab_y
        left = x
        right = x + self.width
        top = y
        bottom = y + self.height
        return left <= mouse_x <= right and top <= mouse_y <= bottom

    def draw(self, surface: pygame.Surface) -> None:
        color = self.idle_color
        if self.mouse_inside:
            color = self.hovered_color
            if self.mouse_clicked:
                color = self.clicked_color
        if self.transparency:
            color_with_alpha = list(color)
            color_with_alpha.append(self.transparency)
            self.button_surface.fill(tuple(color_with_alpha))
        else:
            self.button_surface.fill(color)
        self.text_height = self.height * 2
        if not self.text_height:
            _, self.text_width, self.text_height, _ = self.button_text.fit_font(
                self.width / 2, self.height
            )
        self.button_text.draw(
            self.button_surface,
            self.text_width,
            self.text_height - (self.text_height / 1.55),
            0,
            0,
        )
        surface.blit(self.button_surface, (self.x, self.y))

    def window_size_update(
        self, width: float, height: float, x: float, y: float
    ) -> None:
        self.button_surface = pygame.Surface((width, height))
        self.width = width
        self.height = height
        self.x = x
        self.y = y
