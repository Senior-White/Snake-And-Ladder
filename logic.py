# logic.py
import random

SNAKES_LADDERS = {
    9: 27, 18: 37, 25: 54, 28: 51, 56: 64, 68: 88, 76: 97, 79: 100,
    16: 7, 59: 17, 63: 17, 67: 30, 87: 24, 93: 69, 95: 75, 99: 77
}

class GameLogic:
    def __init__(self, player_names):
        self.player_names = player_names
        self.reset_game()

    def reset_game(self):
        self.positions = [1, 1]
        self.prev_positions = [1, 1]
        self.visual_positions = [1, 1]
        self.current_player = 0
        self.game_over = False
        self.extra_roll = False
        self.last_moved_player = None

    def roll_dice(self):
        return random.randint(1, 6)

    def move_player(self, dice_value):
        self.prev_positions[self.current_player] = self.positions[self.current_player]
        new_pos = min(self.positions[self.current_player] + dice_value, 100)
        self.visual_positions[self.current_player] = new_pos
        self.positions[self.current_player] = SNAKES_LADDERS.get(new_pos, new_pos)
        self.last_moved_player = self.current_player

        if self.positions[self.current_player] == 100:
            self.game_over = True
            self.extra_roll = False
        elif dice_value == 6:
            self.extra_roll = True
        else:
            self.extra_roll = False
            self.current_player = 1 - self.current_player