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
game_width = 70
game_height = 20
fps = 60
frame_time = 1.0 / fps

player_y = game_height - 2 #row where the ship is
player_w = 3
player_sprite = "/^\\"
player_speed = 2 #how fast you move per button press
start_lives = 3
max_player_bullets = 3
shoot_cooldown = 8 #how long you have to wait between shots so you cant

alien_width = 3
alien_columns = 11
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