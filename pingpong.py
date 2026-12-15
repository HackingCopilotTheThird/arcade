import curses
import random
import time

#game settings
paddle_height = 5
win_score = 7
fps = 60

ball_speed = 36.0
max_speed = 90.0
ball_up_down_speed = 22.0
cpu_speed = 15.0
player_speed = 2

min_width = 40
min_height = 12

#helps stop errors if the ball goes offscreen
def safe_add(win, y, x, text, attr = 0):
    try:
        win.addstr(y, x, text, attr)
    except curses.error:
        pass

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.reset_game()

    #gets the size of the terminal
    def get_size(self):
        height, width = self.screen.getmaxyx()

        self.height = height
        self.width = width

        self.top = 2
        self.bottom = height - 2
        self.field_height = self.bottom - self.top + 1
        self.player_x = 2
        self.cpu_x = width - 3
    
    #starts a new game
    def reset_game(self):
        self.get_size()
        self.score = [0,0]
        middle = (self.field_height - paddle_height) / 2

        self.player_y = middle
        self.cpu_y = middle

        self.paused = False
        self.game_over = False

        self.reset_ball(random.choice([-1,1]))
    
    #puts the ball back in the middle
    def reset_ball(self, direction):
        self.ball_x