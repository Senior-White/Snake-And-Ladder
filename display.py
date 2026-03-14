import pygame
import random

# Constants (unchanged)
CELL_SIZE = 71
START_X, START_Y = 248, 667
BOARD_COORDS = {
    i + 1: (
        START_X + (i % 10 if i // 10 % 2 == 0 else 9 - i % 10) * CELL_SIZE,
        START_Y - (i // 10) * CELL_SIZE
    )
    for i in range(100)
}

avater_OPTIONS = [
    {'name': 'Red Circle', 'type': 'color', 'value': (255, 0, 0)},
    {'name': 'Blue Circle', 'type': 'color', 'value': (0, 0, 255)},
    {'name': 'boy', 'type': 'image', 'path': 'images/boy.png'},
    {'name': 'girl', 'type': 'image', 'path': 'images/girl.png'},
    {'name': 'dog', 'type': 'image', 'path': 'images/dog.png'},
    {'name': 'cat', 'type': 'image', 'path': 'images/cat.png'},
    {'name': 'padoru', 'type': 'image', 'path': 'images/padoru.png'},
    {'name': 'umaru', 'type': 'image', 'path': 'images/umaru.png'},
    {'name': 'cloud', 'type': 'image', 'path': 'images/cloud.png'},
    {'name': 'sun', 'type': 'image', 'path': 'images/sun.png'},
]

GAME_THEMES = [
    {'name': 'Green', 'background_color': (179, 243, 133)},
    {'name': 'Red', 'background_color': (231, 76, 60)},
    {'name': 'yellow', 'background_color': (247, 220, 111)},
    {'name': 'blue', 'background_color': (33, 97, 140)},
    {'name': 'orange', 'background_color': (211, 84, 0)},
    {'name': 'grey', 'background_color': (208, 211, 212)},
    {'name': 'pink', 'background_color': (240, 98, 146)},
    {'name': 'bright_green', 'background_color': (0, 255, 0)},
]

class Graphics:
    def __init__(self, screen, player_names):
        self.screen = screen
        self.font = pygame.font.SysFont(None, 50)
        self.name_font = pygame.font.SysFont(None, 30)
        self.ingame_font = pygame.font.SysFont(None, 60)
        self.bg_board = pygame.image.load("images/Board.png")
        self.bg_game = pygame.image.load("images/Background.png")
        self.dice_imgs = [pygame.image.load(f"images/dice{i}.png") for i in range(1, 7)]

        self.player_names = player_names
        self.loaded_avater_images = {}
        for avater_info in avater_OPTIONS:
            if avater_info['type'] == 'image':
                try:
                    img = pygame.image.load(avater_info['path']).convert_alpha()
                    self.loaded_avater_images[avater_info['name']] = pygame.transform.smoothscale(img, (40, 40))
                except pygame.error as e:
                    print(f"Warning: Could not load avater image {avater_info['path']}: {e}")
                    self.loaded_avater_images[avater_info['name']] = None

        self.player_avaters = [avater_OPTIONS[i % len(avater_OPTIONS)] for i in range(len(self.player_names))]
        self.current_customizing_player = 0

        self.selected_theme = GAME_THEMES[0]
        self.avater_option_rects = []
        self.theme_option_rects = []
        self.next_player_btn_rect = None

    def draw_name_input_screen(self, textinput1, textinput2, current_input, single_player):
        name_font_big = pygame.font.SysFont(None, 60)
        title_surface = name_font_big.render("Enter Player Names", True, (255, 255, 255))
        self.screen.blit(title_surface, (self.screen.get_width() // 2 - title_surface.get_width() // 2, 460))

        def draw_input_box(label, y_pos, text_input, focused):
            label_surface = self.name_font.render(label, True, (255, 255, 255))
            box_rect = pygame.Rect(self.screen.get_width() // 2 - 150, y_pos, 300, 40)
            
            pygame.draw.rect(self.screen, (255, 255, 255), box_rect, border_radius=5)
            pygame.draw.rect(self.screen, (0, 0, 255) if focused else (0, 0, 0), box_rect, 2, border_radius=5)
            
            self.screen.blit(label_surface, (box_rect.x - 180, y_pos + 5))
            self.screen.blit(text_input.surface, (box_rect.x + 5, y_pos + 5))
            return box_rect

        rect1 = draw_input_box("Player 1 Name:", 530, textinput1, current_input == 1)
        rect2 = None
        if not single_player:
            rect2 = draw_input_box("Player 2 Name:", 580, textinput2, current_input == 2)
        else:
            label_surface = self.name_font.render("Player 2:", True, (255, 255, 255))
            self.screen.blit(label_surface, (rect1.x - 180, 600))
            computer_name_surface = self.font.render("Computer", True, (220, 220, 220))
            self.screen.blit(computer_name_surface, (self.screen.get_width() // 2 - 145, 600))

        btn_rect = pygame.Rect(self.screen.get_width() // 2 - 100, 650, 200, 50)
        pygame.draw.rect(self.screen, (76, 175, 80), btn_rect, border_radius=10)
        self.screen.blit(self.font.render("Continue", True, (255, 255, 255)), (btn_rect.x + 35, btn_rect.y + 10))

        back_btn_rect = pygame.Rect(1200, 50, 100, 50) 
        pygame.draw.rect(self.screen, (244, 67, 54), back_btn_rect, border_radius=10)
        back_text = self.font.render("Back", True, (255, 255, 255))
        self.screen.blit(back_text, (back_btn_rect.centerx - back_text.get_width() // 2, back_btn_rect.centery - back_text.get_height() // 2))

        return rect1, rect2, btn_rect, back_btn_rect
    
    def draw_board(self, player_names, current_player, dice_val, extra_roll, game_over):
        self.screen.fill(self.selected_theme['background_color'])
        self.screen.blit(self.bg_board, (230, 15))
        
        turn_text = f"{player_names[current_player]}'s turn to Roll"
        turn_surface = self.font.render(turn_text, True, (0, 0, 0))
        self.screen.blit(turn_surface, (1165 - turn_surface.get_width() // 2, 250))
        
        if dice_val is not None:
            self.screen.blit(self.dice_imgs[dice_val - 1], (1050, 300))

        for i in range(len(player_names)):
            color = (0, 0, 0) if i == current_player else (255, 255, 255)
            text = self.ingame_font.render(player_names[i], True, color)
            self.screen.blit(text, (10, 10 + i * 500))

        if extra_roll and not game_over:
            self.screen.blit(self.font.render(f"{player_names[current_player]} rolled a 6!", True, (0, 0, 0)), (1000, 50))
            self.screen.blit(self.font.render("Roll again!", True, (0, 0, 0)), (1000, 80))

    def draw_players(self, positions):
        for i, pos in enumerate(positions):
            if pos in BOARD_COORDS:
                x, y = BOARD_COORDS[pos]
                avater_info = self.player_avaters[i]
                center_x = x + CELL_SIZE // 2
                center_y = y + CELL_SIZE // 2 + (-10 if i == 0 else 10)

                if avater_info['type'] == 'color':
                    pygame.draw.circle(self.screen, avater_info['value'], (center_x, center_y), 20)
                elif avater_info['type'] == 'image' and self.loaded_avater_images.get(avater_info['name']):
                    avater_img = self.loaded_avater_images[avater_info['name']] 
                    img_rect = avater_img.get_rect(center=(center_x, center_y))
                    self.screen.blit(avater_img, img_rect)

    def draw_dotted_line(self, start, end, color, width=10, length=20):
        x1, y1 = start
        x2, y2 = end
        dx, dy = (x2 - x1), (y2 - y1)
        dist = (dx ** 2 + dy ** 2) ** 0.5
        if not dist:
            return
        dx, dy = dx / dist, dy / dist
        for i in range(0, int(dist / length), 2):
            p1 = (int(x1 + dx * length * i), int(y1 + dy * length * i))
            p2 = (int(x1 + dx * length * (i + 1)), int(y1 + dy * length * (i + 1)))
            pygame.draw.line(self.screen, color, p1, p2, width)

    def draw_dotted_path(self, start, end, player_index):
        avater_info = self.player_avaters[player_index]
        if avater_info['type'] == 'color':
            color = avater_info['value']
        else:
            color = (150, 150, 150)
        
        path = range(start, end + 1) if start <= end else range(start, end - 1, -1)
        for i in range(len(path) - 1):
            s = BOARD_COORDS[path[i]]
            e = BOARD_COORDS[path[i + 1]]
            self.draw_dotted_line((s[0] + CELL_SIZE // 2, s[1] + CELL_SIZE // 2),
                                  (e[0] + CELL_SIZE // 2, e[1] + CELL_SIZE // 2), color)

    def draw_victory(self, winner_name):
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        box = pygame.Rect(350, 250, 500, 200)
        pygame.draw.rect(self.screen, (240, 240, 240), box, border_radius=15)
        pygame.draw.rect(self.screen, (0, 0, 0), box, 3, border_radius=15)

        win_text = self.ingame_font.render(f"{winner_name} Wins!", True, (30, 30, 30))
        self.screen.blit(win_text, (box.centerx - win_text.get_width() // 2, box.y + 30))

        play_rect = pygame.Rect(box.x + 60, box.y + 120, 220, 50)
        quit_rect = pygame.Rect(box.x + 300, box.y + 120, 160, 50)

        pygame.draw.rect(self.screen, (76, 175, 80), play_rect, border_radius=10)
        pygame.draw.rect(self.screen, (244, 67, 54), quit_rect, border_radius=10)

        self.screen.blit(self.font.render("Play Again", True, (255, 255, 255)), (play_rect.x + 20, play_rect.y + 10))
        self.screen.blit(self.font.render("Quit", True, (255, 255, 255)), (quit_rect.x + 45, quit_rect.y + 10))

        return play_rect, quit_rect

    def roll_dice_animation(self, player_names, current_player, game_logic_positions, game_over, extra_roll):
        for _ in range(10):
            val = random.randint(1, 6)
            self.draw_board(player_names, current_player, val, extra_roll, game_over)
            self.draw_players(game_logic_positions)
            self.draw_game_ui_buttons() 
            pygame.display.update()
            pygame.time.delay(80)
        return random.randint(1, 6)

    def draw_avater_customization_screen(self):
        box_width = 820
        box_height = 600
        box_x = (self.screen.get_width() - box_width) // 2
        box_y = (self.screen.get_height() - box_height) // 2 - 30 
        customization_box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        
        pygame.draw.rect(self.screen, (204, 153, 51), customization_box_rect, border_radius=15)
        pygame.draw.rect(self.screen, (0, 0, 0), customization_box_rect, 3, border_radius=15)

        title_surface = self.ingame_font.render("Customize Player avaters", True, (30, 30, 30))
        self.screen.blit(title_surface, (customization_box_rect.centerx - title_surface.get_width() // 2, customization_box_rect.y + 20))
        
        player_label_text = self.font.render(
            f"{self.player_names[self.current_customizing_player]}'s avater", True, (30, 30, 30))
        self.screen.blit(player_label_text, (customization_box_rect.centerx - player_label_text.get_width() // 2, customization_box_rect.y + 80))

        current_avater_info = self.player_avaters[self.current_customizing_player]
        current_avater_x = customization_box_rect.centerx
        current_avater_y = customization_box_rect.y + 150
        
        if current_avater_info['type'] == 'color':
            pygame.draw.circle(self.screen, current_avater_info['value'], (current_avater_x, current_avater_y), 30)
        elif current_avater_info['type'] == 'image' and self.loaded_avater_images.get(current_avater_info['name']):
            avater_img = self.loaded_avater_images[current_avater_info['name']]
            display_img = pygame.transform.smoothscale(avater_img, (60, 60))
            img_rect = display_img.get_rect(center=(current_avater_x, current_avater_y))
            self.screen.blit(display_img, img_rect)
        
        next_player_button_text = "Done"
        if self.current_customizing_player < len(self.player_names) - 1:
            next_player_button_text = "Next Player"
        
        avater_options_start_x = customization_box_rect.x + 50
        avater_options_start_y = customization_box_rect.y + 250
        col_gap = 120
        row_gap = 100
        avaters_per_row = 5
        self.avater_option_rects = []

        for i, avater_info in enumerate(avater_OPTIONS):
            x = avater_options_start_x + (i % avaters_per_row) * col_gap
            y = avater_options_start_y + (i // avaters_per_row) * row_gap
            
            option_rect = pygame.Rect(x, y, 60, 60)
            self.avater_option_rects.append({'rect': option_rect, 'avater_info': avater_info})

            if avater_info['type'] == 'color':
                pygame.draw.circle(self.screen, avater_info['value'], option_rect.center, 25)
            elif avater_info['type'] == 'image' and self.loaded_avater_images.get(avater_info['name']):
                avater_img = self.loaded_avater_images[avater_info['name']]
                display_img = pygame.transform.smoothscale(avater_img, (50, 50))
                img_rect = display_img.get_rect(center=option_rect.center)
                self.screen.blit(display_img, img_rect)
            
            if self.player_avaters[self.current_customizing_player] == avater_info:
                pygame.draw.rect(self.screen, (255, 255, 0), option_rect, 3, border_radius=5)

        theme_title_surface = self.font.render("Choose Game Theme:", True, (30, 30, 30))
        theme_title_y = avater_options_start_y + (len(avater_OPTIONS) // avaters_per_row + (1 if len(avater_OPTIONS) % avaters_per_row != 0 else 0)) * row_gap + 30
        self.screen.blit(theme_title_surface, (customization_box_rect.x + 50, theme_title_y))

        theme_options_start_x = customization_box_rect.x + 50
        theme_options_start_y = theme_title_y + 50
        theme_col_gap = 100
        theme_swatch_size = 40
        self.theme_option_rects = []

        for i, theme_info in enumerate(GAME_THEMES):
            theme_x = theme_options_start_x + i * theme_col_gap
            theme_y = theme_options_start_y
            theme_rect = pygame.Rect(theme_x, theme_y, theme_swatch_size, theme_swatch_size)
            self.theme_option_rects.append({'rect': theme_rect, 'theme_info': theme_info})

            pygame.draw.rect(self.screen, theme_info['background_color'], theme_rect, border_radius=5)
            pygame.draw.rect(self.screen, (0, 0, 0), theme_rect, 2, border_radius=5)

            if self.selected_theme == theme_info:
                pygame.draw.rect(self.screen, (255, 255, 0), theme_rect, 4, border_radius=5)
        
        self.next_player_btn_rect = pygame.Rect(self.screen.get_width() // 2 - 100, customization_box_rect.bottom + 30, 200, 50)
        pygame.draw.rect(self.screen, (76, 175, 80), self.next_player_btn_rect, border_radius=10)
        next_text_surface = self.font.render(next_player_button_text, True, (255, 255, 255))
        self.screen.blit(next_text_surface, (self.next_player_btn_rect.centerx - next_text_surface.get_width() // 2, self.next_player_btn_rect.centery - next_text_surface.get_height() // 2))

    def draw_game_ui_buttons(self):
        back_to_menu_btn_rect = pygame.Rect(1050, 150, 200, 50) 
        
        pygame.draw.rect(self.screen, (244, 67, 54), back_to_menu_btn_rect, border_radius=10)
        back_text = self.font.render("Main Menu", True, (255, 255, 255))
        self.screen.blit(back_text, (back_to_menu_btn_rect.centerx - back_text.get_width() // 2, back_to_menu_btn_rect.centery - back_text.get_height() // 2))
        
        return back_to_menu_btn_rect