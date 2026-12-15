import pygame


class Tab:
    def __init__(
        self,
        window_width: int,
        window_height: int,
        background_color: tuple[int, ...],
    ):
        self.tab_surface = pygame.Surface((window_width, window_height))
        self.window_width = window_width
        self.window_height = window_height
        self.background_color = background_color

    def draw(self, surface: pygame.Surface, x: float, y: float) -> None:
        self.tab_surface.fill(self.background_color)
        surface.blit(self.tab_surface, (x, y))

    # def window_size_update(self, window_width, window_height):
    #     self.window_width = window_width
    #     self.height = window_height
