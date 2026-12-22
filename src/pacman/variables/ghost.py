import pygame
from abc import ABC, abstractmethod
from src.pacman.models.directions import Directions # type: ignore
from src.pacman.models.rect import Rect # type: ignore
from src.pacman.tabs.game_tab.cell.cell import Cell
from src.pacman.tabs.game_tab.cell.wall import WALL_THICKNESS_RATIO
from src.pacman.tabs.game_tab.maze import MazeSurface
from src.pacman.variables.pacman import Pacman

class Ghost(ABC):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        self.x = x
        self.y = y
        self.started = False
        self.moving = False
        self.direction = Directions.UP
        self.speed = cell_size * 2
        self.center = (self.x + cell_size / 2, self.y + cell_size / 2)
        self.cell_size = cell_size
        self.maze = maze
        self.pacman = pacman


    def bfs(self, start_cell: Cell, end_cell: Cell) -> list:
        def get_neighbor(current: dict, neighbor: tuple[int, int, str], maze: list[list[dict]]) -> dict | None:
            row = current["row"] + neighbor[0]
            column = current["column"] + neighbor[1]
            if column >= len(maze[0]) or column < 0:
                return None
            if row >= len(maze) or row < 0:
                return None
            return maze[row][column]

        def share_wall(cell1: Cell, cell2: Cell, cell2_pos: str):
            match cell2_pos:
                case "top":
                    return cell1.top_wall and cell2.bottom_wall
                case "bottom":
                    return cell1.bottom_wall and cell2.top_wall
                case "left":
                    return cell1.left_wall and cell2.right_wall
                case "right":
                    return cell1.right_wall and cell2.left_wall


        neighbors = [
            (1, 0, "bottom"),
            (-1, 0, "top"),
            (0, 1, "right"),
            (0, -1, "left")
        ]
        searchable_maze = []
        start = {}
        r = 0
        for row in self.maze.maze_cells:
            c = 0
            new_row = []
            for cell in row:
                obj = {
                    "cell": cell,
                    "row": r,
                    "column": c,
                    "visited": False
                }
                if cell == start_cell:
                    obj["visited"] = True
                    start = obj
                new_row.append(obj)
                c += 1
            searchable_maze.append(new_row)
            r += 1
        queue = [[start]]
        for path in queue:
            current = path.pop()
            for neighbor in neighbors:
                path_copy = path.copy()
                neighbor_obj = get_neighbor(current, neighbor, searchable_maze)
                if not neighbor_obj:
                    continue
                if share_wall(current["cell"], neighbor_obj["cell"], neighbor[2]):
                    continue
                if neighbor_obj["visited"]:
                    continue

                neighbor_obj["visited"] = True
                path_copy.append(current)
                path_copy.append(neighbor_obj)
                queue.append(path_copy)
                if neighbor_obj["cell"] == end_cell:
                    return path_copy
        return []

    def get_next_direction(self, cell1: dict, to_visit: dict):
            if (
                cell1["row"] - to_visit["row"] == 1
                and cell1["column"] == to_visit["column"]
            ):
                return Directions.UP
            if (
                cell1["row"] - to_visit["row"] == -1
                and cell1["column"] == to_visit["column"]
            ):
                return Directions.DOWN
            if (
                cell1["column"] - to_visit["column"] == 1
                and cell1["row"] == to_visit["row"]
            ):
                return Directions.LEFT
            if (
                cell1["column"] - to_visit["column"] == -1
                and cell1["row"] == to_visit["row"]
            ):
                return Directions.RIGHT

    def get_ghost_size(self) -> int:
        csize = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO)) - 4
        for size in range(60, 0, -6):
            if size < csize:
                return size
        return 6

    def move_forward(self, dt: float):
        pass

    @abstractmethod
    def draw(self):
        pass


class RedGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)

    def move_forward(self, dt: float):
        target = self.pacman.reached_cell
        if self.started:
            reached_cell = self.maze.get_cell(self.center, self.direction, self.speed * dt)
            self.started = True
        else:
            reached_cell = self.maze.maze_cells[1][0]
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
            path = self.bfs(reached_cell, target)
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

        real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        image = pygame.image.load(f"assets/red_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (ghost_rect.center[0] - (size/2), ghost_rect.center[1] - (size/2)))


class BlueGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)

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
            path = self.bfs(reached_cell, target)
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

        real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        image = pygame.image.load(f"assets/aqua_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (ghost_rect.center[0] - (size/2), ghost_rect.center[1] - (size/2)))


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
            path = self.bfs(reached_cell, target)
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

        real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        image = pygame.image.load(f"assets/pink_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (ghost_rect.center[0] - (size/2), ghost_rect.center[1] - (size/2)))

class YellowGhost(Ghost):
    def __init__(self, x: float, y: float, cell_size: float, maze: MazeSurface, pacman: Pacman):
        super().__init__(x, y, cell_size, maze, pacman)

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
            path = self.bfs(reached_cell, target)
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

        real_cell_size = self.cell_size - (2 * (self.cell_size / WALL_THICKNESS_RATIO))
        ghost_rect = Rect(0, 0, real_cell_size * 0.92, real_cell_size  * 0.92)
        ghost_rect.center = (self.x + (self.cell_size / 2), self.y + (self.cell_size / 2))

        image = pygame.image.load(f"assets/yellow_ghost_{size}.png")
        self.maze.maze_surface.blit(image, (ghost_rect.center[0] - (size/2), ghost_rect.center[1] - (size/2)))
