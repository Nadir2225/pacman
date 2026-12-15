import pygame
from src.pacman.tabs.game_tab.cell.cell import Cell
from enum import Enum

from src.pacman.tabs.game_tab.cell.wall import WALL_THICKNESS_RATIO

class Directions(Enum):
    UP = 1
    DOWN = -1
    RIGHT = 2
    LEFT = -2

from src.pacman.tabs.game_tab.maze import MAZE_BACKGROUND_COLOR, MazeSurface

class Pacman:
    def __init__(self, x: float, y: float, direction: Directions, cell_size: float, maze: MazeSurface):
        self.x = x
        self.y = y
        self.started = False
        self.moving = False
        self.direction = direction
        self.speed = 3
        self.center = (self.x + cell_size / 2, self.y + cell_size / 2)
        self.cell_size = cell_size
        self.maze = maze
        self.next_move: Directions | None = None
        self.open_mouth = False
        self.animation_time = 0


    def move_forward(self):
        reached_celll = self.maze.get_cell(self.center, self.speed)
        if not self.moving:
            return
        if not reached_celll:
            match self.direction:
                case Directions.UP:
                    self.y -= self.speed
                case Directions.DOWN:
                    self.y += self.speed
                case Directions.LEFT:
                    self.x -= self.speed
                case Directions.RIGHT:
                    self.x += self.speed
        else:
            # self.x = reached_celll.x
            # self.y = reached_celll.y
            # self.center = reached_celll.center
            if self.next_move:
                match self.next_move:
                    case Directions.UP:
                        if not reached_celll.top_wall:
                            self.direction = self.next_move
                            self.next_move = None
                    case Directions.DOWN:
                        if not reached_celll.bottom_wall:
                            self.direction = self.next_move
                            self.next_move = None
                    case Directions.LEFT:
                        if not reached_celll.left_wall:
                            self.direction = self.next_move
                            self.next_move = None
                    case Directions.RIGHT:
                        if not reached_celll.right_wall:
                            self.direction = self.next_move
                            self.next_move = None
            match self.direction:
                case Directions.UP:
                    if reached_celll.top_wall:
                        self.moving = False
                    else:
                        self.y -= self.speed
                case Directions.DOWN:
                    if reached_celll.bottom_wall:
                        self.moving = False
                    else:
                        self.y += self.speed
                case Directions.LEFT:
                    if reached_celll.left_wall:
                        self.moving = False
                    else:
                        self.x -= self.speed
                case Directions.RIGHT:
                    if reached_celll.right_wall:
                        self.moving = False
                    else:
                        self.x += self.speed
        self.center = (self.x + self.cell_size / 2, self.y + self.cell_size / 2)

    def get_mouth_coords(self, x: float, y: float, radius: float):
        wide = radius * .8
        match self.direction:
            case Directions.UP:
                return [
                    (x, y),
                    (x - wide, y - radius),
                    (x + wide, y - radius),
                ]
            case Directions.DOWN:
                return [
                    (x, y),
                    (x - wide, y + radius),
                    (x + wide, y + radius),
                ]
            case Directions.LEFT:
                return [
                    (x, y),
                    (x - radius, y - wide),
                    (x - radius, y + wide),
                ]
            case Directions.RIGHT:
                return [
                    (x, y),
                    (x + radius, y - wide),
                    (x + radius, y + wide),
                ]

    def update_animation(self, dt):
        self.animation_time += dt
        if self.animation_time >= 100:
            self.animation_time = 0
            self.open_mouth = not self.open_mouth



    def draw(self, maze_surface: pygame.Surface, cell_size: float) -> tuple:
        ate_gum = (False, False)
        vertical_position = 0
        horizontal_position = 0
        if not self.started:
            vertical_position = cell_size / 2
            horizontal_position = cell_size / 2
        else:
            if abs(self.direction.value) == 1:
                horizontal_position = cell_size / 2
            else:
                vertical_position = cell_size / 2

        pacman_x = self.x + horizontal_position
        pacman_y = self.y + vertical_position

        real_cell_size = cell_size - (2 * (cell_size / WALL_THICKNESS_RATIO))
        pacman_rect = pygame.Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        pacman_rect.center = (pacman_x, pacman_y)

        radius = real_cell_size  * 0.92 / 2
        
        for row in self.maze.maze_cells:
            for cell in row:
                if pacman_rect.colliderect(cell.gum_rect):
                    if cell.gum:
                        cell.gum = False
                        ate_gum = (True, cell.is_super)
                    

        pygame.draw.circle(maze_surface, "yellow", pacman_rect.center, radius)

        if self.moving and self.open_mouth:
            pygame.draw.polygon(
                maze_surface,
                MAZE_BACKGROUND_COLOR,
                self.get_mouth_coords(pacman_rect.center[0], pacman_rect.center[1], radius)
            )
        return ate_gum