import pygame
from src.pacman.tabs.game_tab.cell.cell import Cell
from src.pacman.tabs.game_tab.cell.wall import WALL_THICKNESS_RATIO
from src.pacman.variables.pacman import Directions

MAZE_BACKGROUND_COLOR = (15, 40, 50)


class MazeSurface:
    def __init__(
        self,
        width: float,
        height: float,
        x: float,
        y: float,
        bottom_banner_height: float,
        cell_size: float,
        maze_grid: list[list[int]],
        wall_color: tuple[int, int, int],
    ):
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.bottom_banner_height = bottom_banner_height
        self.cell_size = cell_size
        self.maze_surface = pygame.Surface(
            (width, height + self.bottom_banner_height)
        )
        self.maze_grid = maze_grid
        self.wall_color = wall_color
        self.maze_cells = self.make_cells()

    def get_cell(self, center: tuple[float, float], speed: int) -> Cell | None:
        for row in self.maze_cells:
            for cell in row:
                x_scope = center[0] >= cell.center[0] - speed and center[0] <= cell.center[0]
                y_scope = center[1] >= cell.center[1] - speed and center[1] <= cell.center[1]
                if x_scope and y_scope:
                    return cell
        return None

    def make_cells(self) -> list[list[Cell]]:
        maze_cells = []
        y: float = 0
        i = 0
        for row_bits in self.maze_grid:
            k = 0
            row_cells = []
            x: float = 0
            for cell_bits in row_bits:
                bits = format(cell_bits, "04b")
                # left bottom right top
                is_first_last_row = i == 0 or i == len(self.maze_grid) - 1
                is_first_last_cell = k == 0 or k == len(row_bits) - 1
                row_cells.append(
                    Cell(
                        cell_size=self.cell_size,
                        x=x,
                        y=y,
                        top_wall=bits[3] == "1",
                        bottom_wall=bits[1] == "1",
                        left_wall=bits[0] == "1",
                        right_wall=bits[2] == "1",
                        gum=True,
                        is_super=is_first_last_row and is_first_last_cell,
                        wall_color=self.wall_color
                    )
                )
                x += self.cell_size - (self.cell_size / WALL_THICKNESS_RATIO)
                k += 1
            y += self.cell_size - (self.cell_size / WALL_THICKNESS_RATIO)
            maze_cells.append(row_cells)
            i += 1
        return maze_cells

    def get_center_playable_cell(self) -> tuple:
        rows = len(self.maze_cells)
        columns = len(self.maze_cells[0])

        center_y = (rows - 1) / 2
        center_x = (columns - 1) / 2

        playable_cells: list[tuple[float, Cell]] = []

        for row_index, row in enumerate(self.maze_cells):
            for col_index, cell in enumerate(row):

                # A cell is closed if all four walls exist
                if not (
                    cell.top_wall and
                    cell.right_wall and
                    cell.bottom_wall and
                    cell.left_wall
                ):
                    distance = (
                        abs(row_index - center_y) +
                        abs(col_index - center_x)
                    )

                    playable_cells.append((distance, cell))

        if not playable_cells:
            return (0, 0, Directions.RIGHT)

        center = min(playable_cells, key=lambda item: item[0])[1]
        center.gum = False
        if not center.top_wall:
            direction = Directions.UP
        elif not center.bottom_wall:
            direction = Directions.DOWN
        elif not center.left_wall:
            direction = Directions.LEFT
        else:
            direction = Directions.RIGHT
        return (center.x, center.y, direction)

    def draw(self) -> None:
        self.maze_surface.fill(MAZE_BACKGROUND_COLOR)
        center = self.get_center_playable_cell()
        for row_cells in self.maze_cells:
            for cell in row_cells:
                cell.draw(self.maze_surface)
        # tab_surface.blit(self.maze_surface, (self.x, self.y))
