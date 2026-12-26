import copy
import pygame
from mazegenerator import MazeGenerator
from src.pacman.variables.ghost import BlueGhost, PinkGhost, RedGhost, YellowGhost
from src.pacman.variables.pacman import Pacman
from src.parse_validate_data.data_container import Data
from src.pacman.tabs.game_tab.maze import MazeSurface
from src.pacman.tabs.game_tab.cell.wall import WALL_THICKNESS_RATIO

# Extra bits added on top of the four wall bits to mark what a cell holds:
# every cell that is not fully closed gets a pacgum, and the four corner cells
# get a super-pacgum instead.
# PACGUM_BIT = 16
# SUPER_PACGUM_BIT = 32


class GameTab:
    def __init__(self, window_width: int, window_height: int, data: Data):
        self.tab_width = window_width
        self.tab_height = window_height
        self.data: Data = data
        self.levels = data.levels
        self.lives = data.lives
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
        self.pacman = Pacman(
            x = self.maze.get_center_playable_cell()[0],
            y = self.maze.get_center_playable_cell()[1],
            direction=self.maze.get_center_playable_cell()[2],
            cell_size=self.cell_size,
            maze=self.maze,
            reached_cell=self.maze.get_center_playable_cell()[3]
        )
        self.ghosts = [
            RedGhost(
                x = self.maze.maze_cells[1][0].x,
                y = self.maze.maze_cells[1][0].y,
                # direction=self.maze.get_center_playable_cell()[2],
                cell_size=self.cell_size,
                maze=self.maze,
                pacman=self.pacman
            ),
            BlueGhost(
                x = self.maze.maze_cells[-1][1].x,
                y = self.maze.maze_cells[-1][1].y,
                # direction=self.maze.get_center_playable_cell()[2],
                cell_size=self.cell_size,
                maze=self.maze,
                pacman=self.pacman
            ),
            PinkGhost(
                x = self.maze.maze_cells[-2][-1].x,
                y = self.maze.maze_cells[-2][-1].y,
                # direction=self.maze.get_center_playable_cell()[2],
                cell_size=self.cell_size,
                maze=self.maze,
                pacman=self.pacman
            ),
            YellowGhost(
                x = self.maze.maze_cells[0][-2].x,
                y = self.maze.maze_cells[0][-2].y,
                # direction=self.maze.get_center_playable_cell()[2],
                cell_size=self.cell_size,
                maze=self.maze,
                pacman=self.pacman
            ),
        ]
        self.score = 0
        self.ate_paused = False
        self.eaten_paused = False
        self.eaten_ghost = None
        self.pause_time = 0
        self.game_over = False
        self.level_won_pause = False
        self.cheat_mode = False

    def generate_maze(
        self, level_columns: int, level_rows: int, seed: int
    ) -> list[list[int]]:
        maze_generator = MazeGenerator((level_columns, level_rows), seed = seed)
        maze_generator.generate()
        maze_grid = maze_generator.maze
        return maze_grid


    def update_pause(self, dt):
            self.pause_time += dt
            if self.pause_time >= 2000:
                if self.eaten_paused:
                    self.reinit_all()
                    self.pause_time = 0
                    self.eaten_paused = False
                elif self.ate_paused:
                    if self.eaten_ghost:
                        # self.pacman.respawn()
                        self.eaten_ghost.respawn()
                        self.eaten_ghost = None
                    self.pause_time = 0
                    self.ate_paused = False



    def reinit_all(self):
        self.pacman.respawn()
        for ghost in self.ghosts:
            ghost.respawn()

    def draw(self, surface: pygame.Surface) -> None:
        self.maze.draw()
        for ghost in self.ghosts:
            # if ghost.draw():
            if ghost.draw() and not self.cheat_mode:
                if ghost.edible:
                    if not self.ate_paused:
                        self.score += self.data.points_per_ghost
                    self.ate_paused = True
                    self.eaten_ghost = ghost
                else:
                    if not self.eaten_paused:
                        self.lives -= 1
                        if self.lives <= 0:
                            self.game_over = True
                    self.eaten_paused = True
                # pass
        ate_gum = self.pacman.draw()
        # self.ghosts.draw()
        all_eaten = ate_gum[0]
        if ate_gum[0]:
            self.score += self.data.points_per_super_pacgum if ate_gum[1] else self.data.points_per_pacgum
            for row in self.maze.maze_cells:
                for cell in row:
                    if cell.gum:
                        all_eaten = False
        if all_eaten:
            self.level_won_pause = True
            self.level += 1
        else:
            if ate_gum[1] and not all_eaten:
                for ghost in self.ghosts:
                    ghost.edible = True
                    ghost.speed = self.cell_size * 1.2
                    ghost.edibality_time = 0
        font = pygame.font.Font(None, 24)

        text = font.render(f"Score: {self.score} ### Lives: {self.lives}", True, "white")

        self.maze.maze_surface.blit(text, (0, self.tab_height - self.bottom_banner_height))
        surface.blit(self.maze.maze_surface, (self.maze.x, self.maze.y))
