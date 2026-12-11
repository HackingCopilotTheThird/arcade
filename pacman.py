import tkinter as tk
import random

tile = 32
speed = 250
starting_lives = 3

level = [
    "#################",
    "#.......#.......#",
    "#.##.##.#.##.##.#",
    "#...............#",
    "#.##.#.###.#.##.#",
    "#....#..#..#....#",
    "####.##.#.##.####",
    "#...............#",
    "#.##.##.#.##.##.#",
    "#...............#",
    "#################",
]

directions =  {
    "Left": (0,-1),
    "Right": (0,1),
    "Up":(-1,0),
    "Down":(1,0),
}


walls = set()
dots = set()
player = (0,0)
chasers = []
direction = (0,0)
score = 0
lives = starting_lives
game_state = "ready"

window = tk.Tk()
window.title("Pac-Man")
canvas = tk.Canvas(window,
            width = len(level[0]) * tile,
            height = len(level) * tile + 40,
            bg = "black")
canvas.pack()
def reset_position():
    #puts the player and chasers(ghosts) on their starting squares
    player = (7,1)
    chasers = [(1,15), (9,15)]
    direction = 0
    game_state = "ready"

def start_game():
    #resets everything to the beginning
    global score, lives
    
    walls.clear()
    dots.clear()

    for row in range(len(level)):
        for col in range(len(len[row])):
            character = 