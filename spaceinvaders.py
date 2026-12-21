""" 
SPACE INVADERSSSS
HOW TO PLAY:
    python3 space_invaders.py
    (IF ON WINDOWS RUN pip.install windows-curses first)

Controls:
    left/right arrows or a/d to move left/right
    space -> shoot
    p -> pause
    q -> quit

make sure your terminal window is at least 74x24 or it wont fit
"""

import curses
import os
import random
import time


#game settings (tweak later to make the game better)
game_w = 70
game_h = 20
fps = 60
frame_time = 1.0 / fps

player_y = game_h - 2 #row where the ship is
player_w = 3
player_sprite = "/^\\"
player_speed = 2 #how fast you move per button press
start_lives = 3
max_player_bullets = 3
shoot_cooldown = 8 #how long you have to wait between shots so you cant

alien_w = 3
alien_cols = 11
alien_rows = 5
alien_spacing_x = 5
alien_spacing_y = 2
alien_start_x = 6
alien_start_y = 1   

#2 frames per alien so they look like theyre walking
alien_sprites = [
    ("/M\\", "\\M/"), #top row
    ("<W>", "(W)"), #middle row
    ("{0}", "[O]"), #bottom row
]

row_kind = [0,1,1,2,2]
row_points = [30,20,20,10,10]

#shield layout (# = a block)
shield_shape = [
    "  #####  ",
    " ####### ",
    "#########",
    "###  ###",
]

shield_y = 14
shield_x_positions = [8, 24, 42, 59]
shield_hp = 3
shield_chars = {3: "#", 2: "=", 1: "-"} #changes the look as it gets more beat up

ufo_sprite = "<=>"
ufo_points = [50, 100, 150, 300]

#save high score in the same folder as this code
high_score_file = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "highscore.txt")

#color ids (actual colors are set up later)
c_player = 1
c_alien_top = 2
c_alien_mid = 3
c_alien_low = 4
c_shield = 5
c_bullet = 6
c_bomb = 7
c_ufo = 8
c_text = 9
c_explosion = 10

alien_colors = [c_alien_top, c_alien_mid, c_alien_low]

#classes

class Alien:
    def __init__(self, x, y, row):
        self.x = x
        self.y = y
        self.row = row
        self.kind = row_kind[row]
        self.points = row_points[row]
    
    def sprite(self, frame):
        #returns 1 or 0 for animation
        return alien_sprites[self.kind][frame]
    
    def covers(self, x, y):
        #checks if a bullet hits the alien hitbox
        return self.y == y and self.x <= x <= self.x + alien_w
    
class Projectile:
    #used for both my bullets and the alien bombs
    def __init__(self, x, y, char):
        self.x = x
        self.y = y
        self.char = char

class Shield:
    #stores each block in a dictionary like {(x, y): health}
    def __init__(self, left_x):
        self.cells = {}
        for row_number, line in enumerate(shield_shape):
            for col_number, char in enumerate(line):
                if char == "#":
                    self.cells[(left_x + col_number, shield_y + row_number)] = shield_hp
    
    def hit(self, x, y):
        #lowers health by 1 if there's a block there, deletes it at zero
        if (x, y) in self.cells:
            self.cells[(x, y)] = -1
            if self.cells[(x, y)] <= 0:
                del self.cells[(x, y)]
            return True
        return False
    
    def destroy(self, x, y):
        #instantly deletes the block (when aliens run into it)
        if (x, y) in self.cells:
            del self.cells[(x, y)]

class Ufo:
    #the bonus ship on the top that randomly appears for extra points
    def __init__(self):
        if random.random() < 0.5:
            self.x = 0
            self.dx = 1
        else:
            self.x = game_w - len(ufo_sprite)
            self.dx = -1
        
        self.points = random.chocie(ufo_points)

class Explosion:
    #quick explosion effect that disappears after 10 frames
    def __init__(self, x, y, text="\\|/"):
        self.x = x
        self.y = y
        self.text = text
        self.timer = 10

#main game
class Game:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.running = True
        self.state = "title" #title, playing, paused, gameover
        self.high_score = self.load_high_score()
        self.off_x = 0 #used to center the game in the terminal
        self.off_y = 0
        self.reset_game()
    
    def reset_game():
        #sets everything back to the start
        self.score = 0
        self.lives = start_lives
        self.level = 1
        self.frame = 0
        self,player_x = game_w // 2 - 1
        self.shoot_timer = 0
        self.respawn_timer = 0 #counts down while ship is dead
        self.invulerable_timer = 0 #blinking time after you repsawn
        self.banner_text = ""
        sekf