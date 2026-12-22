import pygame
from src.pacman.models.rect import Rect # type: ignore
from src.pacman.tabs.game_tab.cell.wall import Wall, Sides

# Cells closed on all four sides are not part of the corridors (they make up
# the solid "42" block in the middle of the maze), so they are filled in.
CLOSED_CELL_COLOR = (14, 18, 65)

GUMS = {
    "gum": pygame.image.load("assets/pacgum.png"),
    "supergum": pygame.image.load("assets/supergum.png")
}


class Cell:
    def __init__(
        self,
        cell_size: float,
        x: float,
        y: float,
        top_wall: bool,
        bottom_wall: bool,
        left_wall: bool,
        right_wall: bool,
        gum: bool,
        is_super: bool,
        wall_color: tuple[int, int, int],
    ):
        self.cell_size = cell_size
        self.x = x
        self.y = y
        self.top_wall = top_wall
        self.bottom_wall = bottom_wall
        self.left_wall = left_wall
        self.right_wall = right_wall
        self.gum = gum
        self.is_super = is_super
        self.wall_color = wall_color
        self.cell_surface = pygame.Surface(
            (self.cell_size, self.cell_size), pygame.SRCALPHA
        )
        self.walls: list[Wall] = self.make_walls()
        self.center = (self.x + self.cell_size / 2, self.y + self.cell_size / 2)
        # noticeeee
        size = 16 if self.is_super else 6
        size = 16 if self.is_super else 6
        self.gum_rect = Rect(0, 0, size, size)
        self.gum_rect.center = self.center

    def make_walls(self) -> list[Wall]:
        walls = []
        if self.top_wall:
            walls.append(Wall(self.cell_size, Sides.WALL_TOP, self.wall_color))
        if self.bottom_wall:
            walls.append(Wall(self.cell_size, Sides.WALL_BOTTOM, self.wall_color))
        if self.left_wall:
            walls.append(Wall(self.cell_size, Sides.WALL_LEFT, self.wall_color))
        if self.right_wall:
            walls.append(Wall(self.cell_size, Sides.WALL_RIGHT, self.wall_color))
        return walls

    def draw(self, maze_surface: pygame.Surface) -> None:
        if len(self.walls) == 4:
            self.cell_surface.fill(CLOSED_CELL_COLOR)
            self.gum = False
        for wall in self.walls:
            wall.draw(self.cell_surface)
        maze_surface.blit(self.cell_surface, (self.x, self.y))
        if self.gum:
            size = 16 if self.is_super else 6
            size = 16 if self.is_super else 6
            self.gum_rect = Rect(0, 0, size, size)
            self.gum_rect.center = self.center
            # pygame.draw.circle(
            #     maze_surface,
            #     "white",
            #     self.gum_rect.center,
            #     size / 2
            # )
            image = GUMS["supergum"] if self.is_super else GUMS["gum"]
            maze_surface.blit(image, (self.gum_rect.left, self.gum_rect.top))


    def __eq__(self, value):
        return self.x == value.x and self.y == value.y
