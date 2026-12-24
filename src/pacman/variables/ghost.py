import pygame
import random
from abc import ABC, abstractmethod
from src.pacman.models.bfs import Bfs # type: ignore
from src.pacman.models.bfs_cell import BfsCell # type: ignore
from src.pacman.models.directions import Directions # type: ignore
from src.pacman.models.rect import Rect # type: ignore
from src.pacman.tabs.game_tab.cell.cell import Cell
from src.pacman.tabs.game_tab.cell.wall import WALL_THICKNESS_RATIO
from src.pacman.tabs.game_tab.maze import MazeSurface
from src.pacman.variables.pacman import Pacman

class Ghost(ABC):
    ghosts = []
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        self.x = x
        self.y = y
        self.started = False
        self.moving = False
        self.direction: Directions = Directions.UP
        self.speed = cell_size * 2
        self.default_speed = cell_size * 2
        self.center = (self.x + cell_size / 2, self.y + cell_size / 2)
        self.cell_size = cell_size
        self.maze = maze
        self.pacman = pacman
        real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        self.ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        self.edible = False
        self.flashed_edible = False
        self.edibality_time = 0
        Ghost.ghosts.append(self)
        Ghost.bfs = Bfs(self.maze.maze_cells)
        self.spawn_value = {
            "x": self.x,
            "y": self.y,
            "direction": self.direction,
            "center": self.center
        }

    def get_next_direction(self, cell1: BfsCell, to_visit: BfsCell) -> Directions:
            if (
                cell1.row - to_visit.row == 1
                and cell1.column == to_visit.column
            ):
                return Directions.UP
            if (
                cell1.row - to_visit.row == -1
                and cell1.column == to_visit.column
            ):
                return Directions.DOWN
            if (
                cell1.column - to_visit.column == 1
                and cell1.row == to_visit.row
            ):
                return Directions.LEFT
            if (
                cell1.column - to_visit.column == -1
                and cell1.row == to_visit.row
            ):
                return Directions.RIGHT
            return Directions.UP

    def get_ghost_size(self) -> int:
        csize = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO)) - 4
        for size in range(60, 0, -6):
            if size < csize:
                return size
        return 6

    def respawn(self):
        self.x = self.spawn_value["x"]
        self.y = self.spawn_value["y"]
        self.direction: Directions= self.spawn_value["direction"]
        self.center = self.spawn_value["center"]
        self.started = False
        self.moving = False
        self.edible = False
        self.flashed_edible = False
        self.edibality_time = 0

    def move_forward(self, dt: float):
        pass

    def update_edibality(self, dt):
        if self.edible:
            self.edibality_time += dt
            if self.edibality_time >= 7800:
                self.edible = False
                self.edibality_time = 0
                self.speed = self.default_speed

    @abstractmethod
    def draw(self) -> bool:
        pass


class RedGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)
        self.speed = cell_size * 2.1
        self.default_speed = cell_size * 2.1

    def move_forward(self, dt: float):
        target = self.pacman.reached_cell
        if self.started:
            reached_cell = self.maze.get_cell(self.center, self.direction, self.speed * dt)
            self.started = True
        else:
            reached_cell = self.maze.maze_cells[1][0]
            return
        # for ghost in Ghost.ghosts:
        #     if not isinstance(ghost, RedGhost):
        #         if self.ghost_rect.colliderect(ghost.ghost_rect):
        #             # self.direction = Directions(self.direction.value * -1)
        #             # match self.direction:
        #             #     case Directions.UP:
        #             #         self.y -= self.speed * dt
        #             #     case Directions.DOWN:
        #             #         self.y += self.speed * dt
        #             #     case Directions.LEFT:
        #             #         self.x -= self.speed * dt
        #             #     case Directions.RIGHT:
        #             #         self.x += self.speed * dt
        #             return
        if not reached_cell:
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
            self.x = reached_cell.x
            self.y = reached_cell.y
            self.center = reached_cell.center
            path = self.bfs.reversed_bfs(reached_cell, target, "red") if self.edible else self.bfs.bfs(reached_cell, target, "red")
            if len(path) > 1:
                self.direction = self.get_next_direction(path[0], path[1])
                match self.direction:
                    case Directions.UP:
                        self.y -= self.speed * dt
                    case Directions.DOWN:
                        self.y += self.speed * dt
                    case Directions.LEFT:
                        self.x -= self.speed * dt
                    case Directions.RIGHT:
                        self.x += self.speed * dt
        self.center = (self.x + self.cell_size / 2, self.y + self.cell_size / 2)

    def draw(self):
        if not self.started:
            cell = self.maze.maze_cells[1][0]
            cell.gum = False
        size = self.get_ghost_size()


        # real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        # ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        self.ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        if self.edible:
            if self.edibality_time >= 7600:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png") 
            elif self.edibality_time >= 7400:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")       
            elif self.edibality_time >= 7000:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 6600:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 6200:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 5800:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 5400:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            else:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
        else:
            image = pygame.image.load(f"assets/red_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (self.ghost_rect.center[0] - (size/2), self.ghost_rect.center[1] - (size/2)))

        if self.ghost_rect.colliderect(self.pacman.pacman_rect):
            return True
        else:
            return False


class BlueGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)
        self.last_direction = self.direction

    def move_forward(self, dt: float):
        target = self.pacman.reached_cell
        if self.started:
            reached_cell = self.maze.get_cell(self.center, self.direction, self.speed * dt)
            self.started = True
        else:
            reached_cell = self.maze.maze_cells[-1][1]
            return
        if not reached_cell:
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
            self.x = reached_cell.x
            self.y = reached_cell.y
            self.center = reached_cell.center
            # path = self.bfs(reached_cell, target, "blue")
            # if len(path) > 1:
                # self.direction = self.get_next_direction(path[0], path[1])
            if not self.edible:
                opposite = {
                    Directions.UP: Directions.DOWN,
                    Directions.DOWN: Directions.UP,
                    Directions.LEFT: Directions.RIGHT,
                    Directions.RIGHT: Directions.LEFT
                }

                directions = []

                if not reached_cell.top_wall:
                    directions.append(Directions.UP)
                if not reached_cell.bottom_wall:
                    directions.append(Directions.DOWN)
                if not reached_cell.left_wall:
                    directions.append(Directions.LEFT)
                if not reached_cell.right_wall:
                    directions.append(Directions.RIGHT)

                if len(directions) > 1 and opposite[self.direction] in directions:
                    directions.remove(opposite[self.direction])

                if self.direction in directions and len(directions) > 1:
                    if random.random() < 0.7:
                        direction = self.direction
                    else:
                        directions.remove(self.direction)
                        direction = random.choice(directions)
                else:
                    direction = random.choice(directions)

                self.direction = direction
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
                path = self.bfs.reversed_bfs(reached_cell, target, "blue")
                if len(path) > 1:
                    self.direction = self.get_next_direction(path[0], path[1])
                    match self.direction:
                        case Directions.UP:
                            self.y -= self.speed * dt
                        case Directions.DOWN:
                            self.y += self.speed * dt
                        case Directions.LEFT:
                            self.x -= self.speed * dt
                        case Directions.RIGHT:
                            self.x += self.speed * dt
        
        self.center = (self.x + self.cell_size / 2, self.y + self.cell_size / 2)

    def draw(self):
        if not self.started:
            cell = self.maze.maze_cells[-1][1]
            cell.gum = False
        size = self.get_ghost_size()

        # real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        # ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        self.ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        if self.edible:
            if self.edibality_time >= 7600:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png") 
            elif self.edibality_time >= 7400:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")       
            elif self.edibality_time >= 7000:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 6600:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 6200:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 5800:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 5400:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            else:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
        else:
            image = pygame.image.load(f"assets/aqua_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (self.ghost_rect.center[0] - (size/2), self.ghost_rect.center[1] - (size/2)))
        if self.ghost_rect.colliderect(self.pacman.pacman_rect):
            return True
        else:
            return False


class PinkGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)

    def move_forward(self, dt: float):
        target = self.pacman.reached_cell
        if self.started:
            reached_cell = self.maze.get_cell(self.center, self.direction, self.speed * dt)
            self.started = True
        else:
            reached_cell = self.maze.maze_cells[-2][-1]
            return
        if not reached_cell:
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
            self.x = reached_cell.x
            self.y = reached_cell.y
            self.center = reached_cell.center
            path = self.bfs.reversed_bfs(reached_cell, target, "pink") if self.edible else self.bfs.bfs(reached_cell, target, "pink")
            if len(path) > 1:
                self.direction = self.get_next_direction(path[0], path[1])
                match self.direction:
                    case Directions.UP:
                        self.y -= self.speed * dt
                    case Directions.DOWN:
                        self.y += self.speed * dt
                    case Directions.LEFT:
                        self.x -= self.speed * dt
                    case Directions.RIGHT:
                        self.x += self.speed * dt
        self.center = (self.x + self.cell_size / 2, self.y + self.cell_size / 2)

    def draw(self):
        if not self.started:
            cell = self.maze.maze_cells[-2][-1]
            cell.gum = False
        size = self.get_ghost_size()

        # real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        # ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        self.ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        if self.edible:
            if self.edibality_time >= 7600:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png") 
            elif self.edibality_time >= 7400:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")       
            elif self.edibality_time >= 7000:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 6600:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 6200:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 5800:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 5400:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            else:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
        else:
            image = pygame.image.load(f"assets/pink_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (self.ghost_rect.center[0] - (size/2), self.ghost_rect.center[1] - (size/2)))

        if self.ghost_rect.colliderect(self.pacman.pacman_rect):
            return True
        else:
            return False

class YellowGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)
        self.speed = cell_size * 1.7
        self.default_speed = cell_size * 1.7

    def move_forward(self, dt: float):
        target = self.pacman.reached_cell
        if self.started:
            reached_cell = self.maze.get_cell(self.center, self.direction, self.speed * dt)
            self.started = True
        else:
            reached_cell = self.maze.maze_cells[0][-1]
            return
        if not reached_cell:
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
            self.x = reached_cell.x
            self.y = reached_cell.y
            self.center = reached_cell.center
            path = self.bfs.reversed_bfs(reached_cell, target, "yellow") if self.edible else self.bfs.bfs(reached_cell, target, "yellow")
            if len(path) > 1:
                self.direction = self.get_next_direction(path[0], path[1])
                match self.direction:
                    case Directions.UP:
                        self.y -= self.speed * dt
                    case Directions.DOWN:
                        self.y += self.speed * dt
                    case Directions.LEFT:
                        self.x -= self.speed * dt
                    case Directions.RIGHT:
                        self.x += self.speed * dt
        self.center = (self.x + self.cell_size / 2, self.y + self.cell_size / 2)

    def draw(self):
        if not self.started:
            cell = self.maze.maze_cells[0][-2]
            cell.gum = False
        size = self.get_ghost_size()

        # real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        # ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        self.ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        if self.edible:
            if self.edibality_time >= 7600:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png") 
            elif self.edibality_time >= 7400:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")       
            elif self.edibality_time >= 7000:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 6600:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 6200:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            elif self.edibality_time >= 5800:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
            elif self.edibality_time >= 5400:
                image = pygame.image.load(f"assets/edible_ghost_flash_{size}.png")
            else:
                image = pygame.image.load(f"assets/edible_ghost_{size}.png")
        else:
            image = pygame.image.load(f"assets/yellow_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (self.ghost_rect.center[0] - (size/2), self.ghost_rect.center[1] - (size/2)))

        if self.ghost_rect.colliderect(self.pacman.pacman_rect):
            return True
        else:
            return False
