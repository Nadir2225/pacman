import pygame
from enum import Enum

from src.pacman.models.rect import Rect # type: ignore

# Bit flags set by the maze generator to tell which sides of a cell are closed
# by a wall. A cell value is an OR of these four bits (0 = open on every side,
# 15 = fully closed).
class Sides(Enum):
    WALL_TOP = 1
    WALL_RIGHT = 2
    WALL_BOTTOM = 3
    WALL_LEFT = 4

# WALL_SIDES = [WALL_TOP, WALL_RIGHT, WALL_BOTTOM, WALL_LEFT]

# A wall bar is one tenth of a cell thick. Neighbouring cells overlap by that
# same amount so two touching cells share a single wall instead of drawing two.
WALL_THICKNESS_RATIO = 10


class Wall:
    def __init__(self, cell_size: float, side: Sides, color: tuple[int, int, int]):
        self.width: float = cell_size
        self.height: float = cell_size
        self.x: float = 0
        self.y: float = 0
        self.color = color
        if side == Sides.WALL_TOP or side == Sides.WALL_BOTTOM:
            self.height = cell_size / WALL_THICKNESS_RATIO
            if side == Sides.WALL_BOTTOM:
                self.y = cell_size - self.height
        elif side == Sides.WALL_RIGHT or side == Sides.WALL_LEFT:
            self.width = cell_size / WALL_THICKNESS_RATIO
            if side == Sides.WALL_RIGHT:
                self.x = cell_size - self.width
        self.wall_rect = Rect(self.x, self.y, self.width, self.height)

    def draw(self, cell_surface: pygame.Surface) -> None:
        pygame.draw.rect(cell_surface, self.color, self.wall_rect.get())
