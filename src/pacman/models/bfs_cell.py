from src.pacman.tabs.game_tab.cell.cell import Cell


class BfsCell():
    def __init__(self, cell: Cell, row: int, column: int, visited: bool = False):
        self.cell = cell
        self.row = row
        self.column = column
        self.visited = visited
