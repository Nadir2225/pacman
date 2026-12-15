from src.pacman.tabs.instructions_tab import Instructions
from src.pacman.tabs.main_menu_tab import MainMenu
from pathlib import Path
import json
from sys import exit
from src.pacman.text import Text
import pygame

MAX_HIGH_SCORES = 10


class ContentError(Exception):
    pass


class ViewHighScores(Instructions):
    def __init__(
        self,
        window_width: int,
        window_height: int,
        title: str,
        background_color: tuple[int, ...],
        text_color: tuple[int, int, int],
        main_menu_tab: MainMenu,
        highscore_filename: str,
    ):
        super().__init__(
            window_width,
            window_height,
            title,
            background_color,
            text_color,
            main_menu_tab,
            highscore_filename,
        )
        self.text = ""
        self.path = Path(f"./src/cache/{highscore_filename}")
        self._load_high_scores()
        self.content = Text(self.text, Path("./src/fonts/Pixel-Game.otf"))

    def _valid_name(self, name: str) -> bool:
        if not name:
            return False
        allowed_characters = "abcdefghijklmnopqrstuvwxyz0123456789 "
        name = name.lower()
        for character in name:
            if character not in allowed_characters:
                return False
        return True

    def _is_list_sorted(self, scores: list[int]) -> bool:
        if not scores:
            return True
        previous_score = scores[0]
        for score in scores:
            if score > previous_score:
                return False
            else:
                previous_score = score
        return True

    def _load_high_scores(self) -> None:
        try:
            with self.path.open("r", encoding="utf-8") as highscore_file:
                high_scores = json.load(highscore_file)
                scores = []
                rank = 0
                for rank, (name, score) in enumerate(high_scores.items()):
                    if rank == MAX_HIGH_SCORES:
                        break
                    if self._valid_name(name) and isinstance(score, int) and score >= 0:
                        self.text += f"{rank + 1} - {name} : {score}\n"
                        scores.append(score)
                    else:
                        raise ContentError("Error: high scores content is currupted")
                if not self._is_list_sorted(scores):
                    raise ContentError("Error: high scores content is not sorted")
                # Pad the list so the tab always has the same height.
                for rank in range(rank, MAX_HIGH_SCORES):
                    self.text += "                             \n"
        except FileNotFoundError:
            print("Error: high scores file does not exist")
            exit(1)
        except json.decoder.JSONDecodeError:
            print("Error: high scores file is currupted")
            exit(1)
        except ContentError as error:
            print(error)
            exit(1)

    def draw(self, surface: pygame.Surface) -> None:
        self.main_menu_tab.draw(surface)
        self.tab_surface.fill(self.background_color)
        self.title_bar.draw(self.tab_surface)
        self.exit_button.draw(self.tab_surface)
        content_width = self.tab_width * 5.5
        self.content.draw(
            self.tab_surface,
            content_width,
            None,
            self.tab_width / 20,
            self.top_banner_height * 2,
        )
        surface.blit(self.tab_surface, (self.x, self.y))
