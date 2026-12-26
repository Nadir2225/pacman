import pygame
from src.pacman.models.directions import Directions # type: ignore
from src.pacman.models.rect import Rect # type: ignore
from src.pacman.tabs.game_tab.cell.cell import Cell

from src.pacman.tabs.game_tab.cell.wall import WALL_THICKNESS_RATIO

from src.pacman.tabs.game_tab.maze import MazeSurface

class Pacman:
    def __init__(self, x: float, y: float, direction: Directions, cell_size: float, maze: MazeSurface, reached_cell: Cell):
        self.x = x
        self.y = y
        self.started = False
        self.moving = False
        self.direction = direction
        # self.speed = min(cell_size * 5, 400)
        self.speed = cell_size * 5
        self.center = (self.x + cell_size / 2, self.y + cell_size / 2)
        self.cell_size = cell_size
        self.maze = maze
        self.next_move: Directions | None = None
        self.open_mouth = False
        self.animation_time = 0
        self.reached_cell = reached_cell
        real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        self.pacman_rect = Rect(0, 0, real_cell_size * 0.8, real_cell_size  * 0.8)
        self.spawn_value = {
            "x": self.x,
            "y": self.y,
            "direction": self.direction,
            "center": self.center,
            "reached_cell": reached_cell,
        }


    def respawn(self):
        self.x = self.spawn_value["x"]
        self.y = self.spawn_value["y"]
        self.direction: Directions= self.spawn_value["direction"]
        self.center = self.spawn_value["center"]
        self.reached_cell = self.spawn_value["reached_cell"]
        self.next_move: Directions | None = None
        self.started = False
        self.moving = False
        self.open_mouth = False
        self.animation_time = 0


    def move_forward(self, dt: float):
        # if not self.started:
        #     self.started = True
        reached_cell = self.maze.get_cell(self.center, self.direction, self.speed * dt)
        if not self.moving:
            return
        if not reached_cell:
            # self.moving = False
            # return
            match self.direction:
                case Directions.UP:
                    self.y -= self.speed * dt
                case Directions.DOWN:
                    self.y += self.speed * dt
                case Directions.LEFT:
                    self.x -= self.speed * dt
                case Directions.RIGHT:
                    self.x += self.speed * dt
        else:
            self.reached_cell = reached_cell
            self.x = reached_cell.x
            self.y = reached_cell.y
            self.center = reached_cell.center
            if self.next_move:
                match self.next_move:
                    case Directions.UP:
                        if not reached_cell.top_wall:
                            self.direction = self.next_move
                            self.next_move = None
                    case Directions.DOWN:
                        if not reached_cell.bottom_wall:
                            self.direction = self.next_move
                            self.next_move = None
                    case Directions.LEFT:
                        if not reached_cell.left_wall:
                            self.direction = self.next_move
                            self.next_move = None
                    case Directions.RIGHT:
                        if not reached_cell.right_wall:
                            self.direction = self.next_move
                            self.next_move = None
            match self.direction:
                case Directions.UP:
                    if reached_cell.top_wall:
                        self.moving = False
                        self.next_move = None
                    else:
                        self.y -= self.speed * dt
                case Directions.DOWN:
                    if reached_cell.bottom_wall:
                        self.moving = False
                        self.next_move = None
                    else:
                        self.y += self.speed * dt
                case Directions.LEFT:
                    if reached_cell.left_wall:
                        self.moving = False
                        self.next_move = None
                    else:
                        self.x -= self.speed * dt
                case Directions.RIGHT:
                    if reached_cell.right_wall:
                        self.moving = False
                        self.next_move = None
                    else:
                        self.x += self.speed * dt
            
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

    def get_pacman_size(self) -> int:
        csize = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO)) - 4
        for size in range(60, 0, -6):
            if size < csize:
                return size
        return 6

    def draw(self) -> tuple:
        match self.direction:
            case Directions.UP:
                direction = "up"
            case Directions.DOWN:
                direction = "down"
            case Directions.LEFT:
                direction = "left"
            case Directions.RIGHT:
                direction = "right"
        ate_gum = (False, False)

        pacman_x = self.x + self.cell_size / 2
        pacman_y = self.y + self.cell_size / 2

        
        self.pacman_rect.center = (pacman_x, pacman_y)
        
        for row in self.maze.maze_cells:
            for cell in row:
                if self.pacman_rect.colliderect(cell.gum_rect):
                    if cell.gum:
                        cell.gum = False
                        ate_gum = (True, cell.is_super)      

        # pygame.draw.circle(maze_surface, "yellow", pacman_rect.center, radius)
        # self.draw_pacman(maze_surface, pacman_rect.center, radius)
        size = self.get_pacman_size()
        if self.moving and self.open_mouth:
            # pygame.draw.polygon(
            #     maze_surface,
            #     MAZE_BACKGROUND_COLOR,
            #     self.get_mouth_coords(pacman_rect.center[0], pacman_rect.center[1], radius)
            # )
            image = pygame.image.load(f"assets/open_{self.get_pacman_size()}_{direction}.png") # type: ignore
            # image = pygame.image.load(f"assets/open_mouth_6.png")
            self.maze.maze_surface.blit(image, (self.pacman_rect.center[0] - (size/2), self.pacman_rect.center[1] - (size/2)))
        else:
            image = pygame.image.load(f"assets/close_{self.get_pacman_size()}_{direction}.png")
            # image = pygame.image.load(f"assets/circle_6.png")
            self.maze.maze_surface.blit(image, (self.pacman_rect.center[0] - (size/2), self.pacman_rect.center[1] - (size/2)))
        return ate_gum
