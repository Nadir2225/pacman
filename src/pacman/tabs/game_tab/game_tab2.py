import pygame
from mazegenerator import MazeGenerator
from src.parse_validate_data.data_container import Data
from src.pacman.tabs.game_tab.maze import MazeSurface
from src.pacman.tabs.game_tab.cell.wall import (
    WALL_TOP,
    WALL_RIGHT,
    WALL_BOTTOM,
    WALL_LEFT,
    WALL_THICKNESS_RATIO,
)

# Extra bits added on top of the four wall bits to mark what a cell holds:
# every cell that is not fully closed gets a pacgum, and the four corner cells
# get a super-pacgum instead.
PACGUM_BIT = 16
SUPER_PACGUM_BIT = 32


class GameTab:
    def __init__(self, window_width: int, window_height: int, data: Data):
        self.tab_width = window_width
        self.tab_height = window_height
        self.data: Data = data
        self.levels = data.levels
        self.level = 0
        self.level_columns = self.levels[self.level].width
        self.level_rows = self.levels[self.level].height
        self.maze_grid = self.generate_maze(
            self.level_columns, self.level_rows, data.seed
        )
        self.bottom_banner_height = self.tab_height / 20
        cell_size_by_width = self.tab_width / self.level_columns
        cell_size_by_height = (
            (self.tab_height - self.bottom_banner_height) / self.level_rows
        )
        # Keep the maze square: fit it to whichever axis is the tightest, then
        # grow the cell by the wall it shares with its neighbour.
        if cell_size_by_width > cell_size_by_height:
            self.cell_size = cell_size_by_height + (
                cell_size_by_height / WALL_THICKNESS_RATIO
            )
        else:
            self.cell_size = cell_size_by_width + (
                cell_size_by_width / WALL_THICKNESS_RATIO
            )
        wall_thickness = (self.cell_size / WALL_THICKNESS_RATIO)
        self.maze_width = (
            ((self.cell_size - wall_thickness) * self.level_columns)
            + wall_thickness
        )
        self.maze_height = (
            ((self.cell_size - wall_thickness) * self.level_rows)
            + wall_thickness
        )
        self.maze_x = (self.tab_width - self.maze_width) / 2
        self.maze_y = (
            self.tab_height - (self.maze_height + self.bottom_banner_height)
        ) / 2
        self.maze = MazeSurface(
            self.maze_width,
            self.maze_height,
            self.maze_x,
            self.maze_y,
            self.bottom_banner_height,
            self.cell_size,
            self.maze_grid,
            (255, 255, 255)
        )

    def generate_maze(
        self, level_columns: int, level_rows: int, seed: int
    ) -> list[list[int]]:
        maze_generator = MazeGenerator((level_columns, level_rows), seed)
        maze_generator.generate()
        maze_grid = maze_generator.maze
        for row_bits in maze_grid:
            for column, cell_bits in enumerate(row_bits):
                if not (
                    cell_bits & WALL_TOP
                    and cell_bits & WALL_RIGHT
                    and cell_bits & WALL_BOTTOM
                    and cell_bits & WALL_LEFT
                ):
                    row_bits[column] += PACGUM_BIT
        maze_grid[0][0] += (SUPER_PACGUM_BIT - PACGUM_BIT)
        maze_grid[0][-1] += (SUPER_PACGUM_BIT - PACGUM_BIT)
        maze_grid[-1][0] += (SUPER_PACGUM_BIT - PACGUM_BIT)
        maze_grid[-1][-1] += (SUPER_PACGUM_BIT - PACGUM_BIT)
        return maze_grid



    def draw(self, surface: pygame.Surface) -> None:
        self.maze.draw(surface)
