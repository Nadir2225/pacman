import pygame
from src.pacman.models.directions import Directions # type: ignore
from src.pacman.tabs.main_menu_tab import MainMenu
from src.pacman.tabs.view_highscores_tab import ViewHighScores
from src.pacman.tabs.instructions_tab import Instructions
from src.pacman.tabs.game_tab.game_tab import GameTab
from src.parse_validate_data.data_container import Data

# Index of each tab in self.tabs, used by self.current_tab.
MAIN_MENU_TAB = 0
HIGH_SCORES_TAB = 1
INSTRUCTIONS_TAB = 2
GAME_TAB = 3


class Game:
    def __init__(self, data: Data):
        self.data = data
        pygame.init()
        screen_info = pygame.display.Info()
        self.window_width = screen_info.current_w - 200
        self.window_height = screen_info.current_h - 200
        # self.window_width = 1000
        # self.window_height = 600
        self.window_surface = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Pac-Man")
        self.running = True
        self.clock = pygame.time.Clock()
        self.current_tab = MAIN_MENU_TAB
        main_menu_tab = MainMenu(
                        self.window_width,
                        self.window_height,
                        (40, 40, 40)
                        )
        self.tabs = [
            main_menu_tab,
            ViewHighScores(
                self.window_width,
                self.window_height,
                "High Scores",
                (0, 0, 0, 200),
                (255, 255, 255),
                main_menu_tab,
                self.data.highscore_filename),
            Instructions(
                self.window_width,
                self.window_height,
                "Instructions",
                (0, 0, 0, 200),
                (255, 255, 255),
                main_menu_tab,
                (
                    "CONTROLS:\n"
                    "   Movement:\n"
                    "       Arrow Keys ( Up, Down, Left, Right ) or ( w, s, a, d ) or ( W, S, A, D )\n"
                    "Menu Navigation:\n"
                    "   mouse\n"
                    "Pause / Back:\n"
                    "   ESC key.\n"
                    "RULES:\n"
                    "   Objective:\n"
                    "       Navigate through the corridors and eat\n"
                    "       all the pacgums in the maze to complete the level.\n"
                    "   Danger:\n"
                    "       Avoid the ghosts at all costs.\n"
                    "       If a ghost catches you, you lose a life.\n"
                    "   Super-Pacgums:\n"
                    "       Eat a super-pacgum to temporarily\n"
                    "       turn the ghosts vulnerable,\n"
                    "       allowing you to eat them for bonus points.\n"
                    "   Scoring:\n"
                    "       Your score increases by eating standard\n"
                    "       pacgums and super-pacgums.\n"
                    "   Time Limit:\n"
                    "       You must finish the maze before\n"
                    "       the level maximum time runs out.\n"
                    )),
            GameTab(
                self.window_width,
                self.window_height,
                self.data
                )
            ]

    def events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            # if event.type == pygame.VIDEORESIZE:
            #     self.window_width = event.w
            #     self.window_height = event.h
            #     for tab in self.tabs:
            #         tab.window_size_update(event.w, event.h)
            if event.type == pygame.MOUSEMOTION:
                if self.current_tab == MAIN_MENU_TAB:
                    tab = self.tabs[MAIN_MENU_TAB]
                    for button in tab.buttons:
                        if button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            button.mouse_inside = True
                        else:
                            button.mouse_inside = False
                if self.current_tab == HIGH_SCORES_TAB:
                    tab = self.tabs[HIGH_SCORES_TAB]
                    exit_button = tab.exit_button
                    if exit_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                        exit_button.mouse_inside = True
                    else:
                        exit_button.mouse_inside = False
                if self.current_tab == INSTRUCTIONS_TAB:
                    tab = self.tabs[INSTRUCTIONS_TAB]
                    exit_button = tab.exit_button
                    if exit_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                        exit_button.mouse_inside = True
                    else:
                        exit_button.mouse_inside = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if self.current_tab == MAIN_MENU_TAB:
                        tab = self.tabs[MAIN_MENU_TAB]
                        start_game_button = tab.buttons[0]
                        if start_game_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            start_game_button.mouse_clicked = True
                            self.current_tab = GAME_TAB
                        high_scores_button = tab.buttons[1]
                        if high_scores_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            high_scores_button.mouse_clicked = True
                            self.current_tab = HIGH_SCORES_TAB
                        instructions_button = tab.buttons[2]
                        if instructions_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            instructions_button.mouse_clicked = True
                            self.current_tab = INSTRUCTIONS_TAB
                        exit_button = tab.buttons[3]
                        if exit_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            exit_button.mouse_clicked = True
                            self.running = False
                    if self.current_tab == HIGH_SCORES_TAB:
                        tab = self.tabs[HIGH_SCORES_TAB]
                        exit_button = tab.exit_button
                        if exit_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            exit_button.mouse_clicked = True
                            self.current_tab = MAIN_MENU_TAB
                    if self.current_tab == INSTRUCTIONS_TAB:
                        tab = self.tabs[INSTRUCTIONS_TAB]
                        exit_button = tab.exit_button
                        if exit_button.mouse_is_inside(event.pos[0], event.pos[1], tab.x, tab.y):
                            exit_button.mouse_clicked = True
                            self.current_tab = MAIN_MENU_TAB
            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    if self.current_tab == MAIN_MENU_TAB:
                        tab = self.tabs[MAIN_MENU_TAB]
                        for button in tab.buttons:
                            button.mouse_clicked = False
                    if self.current_tab == HIGH_SCORES_TAB:
                        tab = self.tabs[HIGH_SCORES_TAB]
                        exit_button = tab.exit_button
                        exit_button.mouse_clicked = False
                    if self.current_tab == INSTRUCTIONS_TAB:
                        tab = self.tabs[INSTRUCTIONS_TAB]
                        exit_button = tab.exit_button
                        exit_button.mouse_clicked = False
            # if event.type == pygame.KEYDOWN:
            #     if self.current_tab == GAME_TAB:
            #         if event.key == pygame.K_SPACE:
            #             self.go = True
            #         if event.key == pygame.K_p:
            #             self.running = False




    def draw(self) -> None:
        self.window_surface.fill((0, 0, 0))
        self.tabs[self.current_tab].draw(self.window_surface)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(60)
            self.events()
            
            if self.current_tab == GAME_TAB:
                keys = pygame.key.get_pressed()
                game_tab: GameTab = self.tabs[self.current_tab]
                game_tab.pacman.update_animation(dt)
                for ghost in game_tab.ghosts:
                    ghost.update_edibality(dt)
                if keys[pygame.K_UP]:
                    game_tab.pacman.moving = True
                    for ghost in game_tab.ghosts:
                        if not ghost.started:
                            ghost.started = True
                    if abs(game_tab.pacman.direction.value) == 1:
                        if game_tab.pacman.direction == Directions.DOWN:
                            game_tab.pacman.direction = Directions.UP
                    else:
                        game_tab.pacman.next_move = Directions.UP
                if keys[pygame.K_DOWN]:
                    game_tab.pacman.moving = True
                    for ghost in game_tab.ghosts:
                        if not ghost.started:
                            ghost.started = True
                    if abs(game_tab.pacman.direction.value) == 1:
                        if game_tab.pacman.direction == Directions.UP:
                            game_tab.pacman.direction = Directions.DOWN
                    else:
                        game_tab.pacman.next_move = Directions.DOWN
                if keys[pygame.K_LEFT]:
                    game_tab.pacman.moving = True
                    for ghost in game_tab.ghosts:
                        if not ghost.started:
                            ghost.started = True
                    if abs(game_tab.pacman.direction.value) == 2:
                        if game_tab.pacman.direction == Directions.RIGHT:
                            game_tab.pacman.direction = Directions.LEFT
                    else:
                        game_tab.pacman.next_move = Directions.LEFT
                if keys[pygame.K_RIGHT]:
                    game_tab.pacman.moving = True
                    for ghost in game_tab.ghosts:
                        if not ghost.started:
                            ghost.started = True
                    if abs(game_tab.pacman.direction.value) == 2:
                        if game_tab.pacman.direction == Directions.LEFT:
                            game_tab.pacman.direction = Directions.RIGHT
                    else:
                        game_tab.pacman.next_move = Directions.RIGHT
                game_tab.pacman.move_forward(dt / 1000)
                for ghost in game_tab.ghosts:
                    ghost.move_forward(dt / 1000)
            self.draw()
