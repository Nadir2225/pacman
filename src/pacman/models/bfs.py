from src.pacman.models.bfs_cell import BfsCell # type: ignore
from src.pacman.models.directions import Directions
from src.pacman.tabs.game_tab.cell.cell import Cell


class Bfs:
    def __init__(self, maze: list[list[Cell]]):
        self.maze: list[list[BfsCell]] = []
        self.index: dict[str, BfsCell] = {}
        start: BfsCell | None = None
        r = 0
        for row in maze:
            c = 0
            new_row = []
            for cell in row:
                obj = BfsCell(
                    cell=cell,
                    row=r,
                    column=c
                )
                self.index[f"{cell.x}{cell.y}"] = obj
                # if cell == start_cell:
                #     obj.visited = True
                #     start = obj
                new_row.append(obj)
                c += 1
            self.maze.append(new_row)
            r += 1

    def get_neighbor(self, current: BfsCell, neighbor: tuple[int, int, str]) -> BfsCell | None:
        row = current.row + neighbor[0]
        column = current.column + neighbor[1]
        if column >= len(self.maze[0]) or column < 0:
            return None
        if row >= len(self.maze) or row < 0:
            return None
        return self.maze[row][column]

    def share_wall(self, cell1: Cell, cell2: Cell, cell2_pos: str):
        match cell2_pos:
            case "top":
                return cell1.top_wall and cell2.bottom_wall
            case "bottom":
                return cell1.bottom_wall and cell2.top_wall
            case "left":
                return cell1.left_wall and cell2.right_wall
            case "right":
                return cell1.right_wall and cell2.left_wall

    def cleaning(self):
        for row in self.maze:
            for cell in row:
                cell.visited = False

    def bfs(self, start_cell: Cell, end_cell: Cell, color: str) -> list:
        self.cleaning()
        ghost_neighbors = {
            "red": [
                (1, 0, "bottom"),
                (-1, 0, "top"),
                (0, 1, "right"),
                (0, -1, "left")
            ],
            "pink": [
                (0, -1, "left"),
                (0, 1, "right"),
                (-1, 0, "top"),
                (1, 0, "bottom")
            ],
            "blue": [
                (0, 1, "right"),
                (0, -1, "left"),
                (1, 0, "bottom"),
                (-1, 0, "top")
            ],
            "yellow": [
                (-1, 0, "top"),
                (1, 0, "bottom"),
                (0, -1, "left"),
                (0, 1, "right")
            ]
        }
        start = self.index[f"{start_cell.x}{start_cell.y}"]
        if not start:
            return []
        start.visited = True
        queue: list[list[BfsCell]] = [[start]]
        for path in queue:
            current = path.pop()
            for neighbor in ghost_neighbors[color]:
                path_copy = path.copy()
                neighbor_obj = self.get_neighbor(current, neighbor)
                if not neighbor_obj:
                    continue
                if self.share_wall(current.cell, neighbor_obj.cell, neighbor[2]):
                    continue
                if neighbor_obj.visited:
                    continue

                neighbor_obj.visited = True
                path_copy.append(current)
                path_copy.append(neighbor_obj)
                queue.append(path_copy)
                if neighbor_obj.cell == end_cell:
                    return path_copy
        return []


    def reversed_bfs(self, start_cell: Cell, end_cell: Cell, color: str) -> list:
        ghost_neighbors = {
            "red": [
                (1, 0, "bottom"),
                (-1, 0, "top"),
                (0, 1, "right"),
                (0, -1, "left")
            ],
            "pink": [
                (0, -1, "left"),
                (0, 1, "right"),
                (-1, 0, "top"),
                (1, 0, "bottom")
            ],
            "blue": [
                (0, 1, "right"),
                (0, -1, "left"),
                (1, 0, "bottom"),
                (-1, 0, "top")
            ],
            "yellow": [
                (-1, 0, "top"),
                (1, 0, "bottom"),
                (0, -1, "left"),
                (0, 1, "right")
            ]
        }
        start = self.index[f"{start_cell.x}{start_cell.y}"]
        if not start:
            return []
        neighbors = []
        for neighbor in ghost_neighbors[color]:
            neighbor_obj = self.get_neighbor(start, neighbor)
            if not neighbor_obj:
                continue
            if self.share_wall(start_cell, neighbor_obj.cell, neighbor[2]):
                continue
            neighbors.append(neighbor_obj)
        neighbors_w_length = []
        for neighbor in neighbors:
            path = self.bfs(neighbor.cell, end_cell, color)
            neighbors_w_length.append((len(path), neighbor))

        return [start, max(neighbors_w_length, key= lambda item: item[0])[1]]
