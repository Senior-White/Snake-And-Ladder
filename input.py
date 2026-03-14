# input.py
import pygame
import pygame_textinput

class UserInput:
    def __init__(self):
        self.textinput1 = pygame_textinput.TextInputVisualizer()
        self.textinput2 = pygame_textinput.TextInputVisualizer()
        self.current_input = 1

    def handle_mode_selection(self, events):
        for e in events:
            if e.type == pygame.QUIT:
                return "QUIT"
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if 400 < e.pos[0] < 800 and 400 < e.pos[1] < 480:
                    return "SINGLE_PLAYER"
                elif 400 < e.pos[0] < 800 and 500 < e.pos[1] < 580:
                    return "MULTI_PLAYER"
        return None

    def handle_name_input(self, events, rect1, rect2, btn_rect, single_player, back_btn_rect):
        for e in events:
            if e.type == pygame.QUIT:
                return "QUIT"
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if rect1.collidepoint(e.pos):
                    self.current_input = 1
                elif rect2 and rect2.collidepoint(e.pos):
                    self.current_input = 2
                elif btn_rect.collidepoint(e.pos) and self.textinput1.value and (single_player or self.textinput2.value):
                    return "CONTINUE"
                elif back_btn_rect.collidepoint(e.pos):
                    return "BACK"
        
        if self.current_input == 1:
            self.textinput1.update(events)
        elif self.current_input == 2 and not single_player:
            self.textinput2.update(events)
            
        return None

    def handle_game_input(self, events, single_player, current_player, bot_player):
        for e in events:
            if e.type == pygame.QUIT:
                return "QUIT"
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    if not single_player or current_player != bot_player:
                        return "ROLL"
        return None