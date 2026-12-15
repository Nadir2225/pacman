import pygame
from src.pacman.tabs.tab import Tab
from src.pacman.text import Text
from src.pacman.variables.button import Button
from src.pacman.tabs.main_menu_tab import MainMenu
from pathlib import Path


class Instructions(Tab):
    def __init__(
        self,
        window_width: int,
        window_height: int,
        title: str,
        background_color: tuple[int, ...],
        text_color: tuple[int, int, int],
        main_menu_tab: MainMenu,
        content: str,
    ):
        self.tab_width = window_height - (window_height / 5)
        self.tab_height = window_height - (window_height / 6)
        self.x = (window_width - self.tab_width) / 2
        self.y = (window_height - self.tab_height) / 3
        self.tab_surface = pygame.Surface(
            (self.tab_width, self.tab_height), pygame.SRCALPHA
        )
        self.content = Text(content, Path("./src/fonts/Pixel-Game.otf"))
        self.top_banner_height = self.tab_height / 35
        self.title_bar = Button(
            self.tab_width,
            self.top_banner_height,
            0,
            0,
            title,
            (0, 0, 0),
            Path("./src/fonts/Pixel-Game.otf"),
            (255, 255, 255),
            (255, 255, 255),
            (255, 255, 255),
            )
        self.text_color = text_color
        self.background_color = background_color

        self.main_menu_tab = main_menu_tab
        self.exit_button = Button(
            self.top_banner_height,
            self.top_banner_height,
            self.tab_width - (self.tab_height / 35) + 1,
            0,
            "X",
            (0, 0, 0),
            None,
            (255, 107, 107),
            (255, 54, 54),
            (255, 0, 0)
        )

    def draw(self, surface: pygame.Surface) -> None:
        self.main_menu_tab.draw(surface)
        self.tab_surface.fill(self.background_color)
        self.title_bar.draw(self.tab_surface)
        self.exit_button.draw(self.tab_surface)
        content_width = self.tab_width * 8
        self.content.draw(
            self.tab_surface,
            content_width,
            None,
            self.tab_width / 20,
            self.top_banner_height * 2,
        )
        surface.blit(self.tab_surface, (self.x, self.y))
