import pygame
from src.pacman.tabs.tab import Tab
from src.pacman.text import Text
from pathlib import Path
from src.pacman.variables.button import Button


class MainMenu(Tab):
    def __init__(
        self,
        window_width: int,
        window_height: int,
        background_color: tuple[int, ...],
    ):
        self.background_color = background_color
        self.tab_width = window_height
        self.tab_height = window_height
        self.tab_surface = pygame.Surface((self.tab_width, self.tab_height))
        self.pacman_text = Text(
            "Pac9Man", Path("./src/fonts/PAC-FONT.TTF"), (255, 209, 0)
        )
        self.x = (window_width - window_height) / 2
        self.y = 0
        self.first_button_y = 2 * (self.tab_height / 5)
        # Vertical gap between the top of one button and the top of the next.
        self.button_spacing = (self.tab_height / 20) + 20
        self.buttons = [
            Button(
                self.tab_width / 2,
                self.tab_height / 20,
                self.tab_width / 4,
                self.first_button_y,
                "Start Game",
                (255, 255, 255),
                Path("./src/fonts/Pixel-Game.otf"),
                (255, 145, 0),
                (255, 200, 43),
                (247, 86, 40)
                ),
            Button(
                self.tab_width / 2,
                self.tab_height / 20,
                self.tab_width / 4,
                self.first_button_y + self.button_spacing * 1,
                "View Highscores",
                (255, 255, 255),
                Path("./src/fonts/Pixel-Game.otf"),
                (255, 145, 0),
                (255, 200, 43),
                (247, 86, 40)
                ),
            Button(
                self.tab_width / 2,
                self.tab_height / 20,
                self.tab_width / 4,
                self.first_button_y + self.button_spacing * 2,
                "Instructions",
                (255, 255, 255),
                Path("./src/fonts/Pixel-Game.otf"),
                (255, 145, 0),
                (255, 200, 43),
                (247, 86, 40)
                ),
            Button(
                self.tab_width / 2,
                self.tab_height / 20,
                self.tab_width / 4,
                self.first_button_y + self.button_spacing * 3,
                "Exit",
                (255, 255, 255),
                Path("./src/fonts/Pixel-Game.otf"),
                (255, 145, 0),
                (255, 200, 43),
                (247, 86, 40)
                )
        ]

    def draw(self, surface: pygame.Surface) -> None:
        self.tab_surface.fill(self.background_color)
        pacman_text_width = (self.tab_width) - (self.tab_width / 20)
        self.pacman_text.draw(
            self.tab_surface,
            pacman_text_width,
            None,
            (self.tab_width / 40),
            (self.tab_height / 40),
        )
        for button in self.buttons:
            button.draw(self.tab_surface)
        surface.blit(self.tab_surface, (self.x, self.y))

    # def window_size_update(self, window_width, window_height):
    #     super().window_size_update(window_width, window_height)
    #     self.tab_width = self.window_width / 2
    #     self.tab_height = window_height
    #     self.tab_surface = pygame.Surface((self.tab_width, self.tab_height))
    #     self.x = self.window_width / 4
    #     self.y = 0
    #     self.first_button_y = 2 * (self.tab_height / 5)
    #     self.button_spacing = (self.tab_height / 20) + 10
    #     for i, button in enumerate(self.buttons):
    #         button.window_size_update(
    #             self.tab_width / 2,
    #             self.tab_height / 20,
    #             self.tab_width / 4,
    #             self.first_button_y + self.button_spacing * i
    #         )
