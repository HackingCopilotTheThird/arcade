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

directions = {
    "Left": (0, -1),
    "Right": (0, 1),
    "Up": (-1, 0),
    "Down": (1, 0),
}

walls = set()
dots = set()
player = (0, 0)
chasers = []
direction = (0, 0)
score = 0
lives = starting_lives
game_state = "ready"

window = tk.Tk()
window.title("Pac-Man")
canvas = tk.Canvas(window,
                   width=len(level[0]) * tile,
                   height=len(level) * tile + 40,
                   bg="black")
canvas.pack()


def reset_positions():
    # puts the player and chasers (ghosts) on their starting squares
    global player, chasers, direction, game_state
    player = (7, 1)
    chasers = [(1, 15), (9, 15)]
    direction = (0, 0)
    game_state = "ready"


def start_game():
    # resets everything to the beginning
    global score, lives

    walls.clear()
    dots.clear()

    for row in range(len(level)):
        for col in range(len(level[row])):
            character = level[row][col]
            if character == "#":
                walls.add((row, col))
            elif character == ".":
                dots.add((row, col))

    score = 0
    lives = starting_lives
    reset_positions()


def distance(a, b):
    # how many squares apart two positions are (ignoring the walls)
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def move_player():
    # move the player one space unless there is a wall in the way
    global player, score

    new_position = (player[0] + direction[0], player[1] + direction[1])
    if new_position not in walls:
        player = new_position

    if player in dots:
        dots.remove(player)
        score += 10


def move_chaser(position):
    # return the new position for the chaser
    choices = []
    for row_change, col_change in directions.values():
        new_position = (position[0] + row_change, position[1] + col_change)
        if new_position not in walls:
            choices.append(new_position)

    if random.randint(1, 10) <= 7:
        best = choices[0]
        for choice in choices:
            if distance(choice, player) < distance(best, player):
                best = choice
        return best

    return random.choice(choices)


def check_for_end():
    # decides whether the player has won or lost
    global game_state, lives

    if player in chasers:
        lives -= 1
        if lives == 0:
            game_state = "lost"
        else:
            reset_positions()
    elif len(dots) == 0:
        game_state = "won"


def update():
    # do everything that happens at every tick
    global chasers

    move_player()
    check_for_end()
    if game_state != "playing":
        return

    new_chasers = []
    for chaser in chasers:
        new_chasers.append(move_chaser(chaser))
    chasers = new_chasers
    check_for_end()


def draw_maze():
    # draws walls and dots
    for (row, col) in walls:
        x = col * tile
        y = row * tile
        canvas.create_rectangle(x + 2, y + 2, x + tile - 2, y + tile - 2,
                                outline="blue", width=2)

    for (row, col) in dots:
        x = col * tile + tile // 2
        y = row * tile + tile // 2
        canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="white")


def draw_characters():
    # draw the player and the chasers
    row, col = player
    x = col * tile
    y = row * tile
    canvas.create_oval(x + 4, y + 4, x + tile - 4, y + tile - 4,
                       fill="yellow", outline="")
    canvas.create_oval(x + 18, y + 9, x + 23, y + 14, fill="black")

    for (row, col) in chasers:
        x = col * tile
        y = row * tile
        canvas.create_rectangle(x + 5, y + 5, x + tile - 5, y + tile - 5,
                                fill="red", outline="")


def draw_text():
    # draw the score and any other message at the bottom
    message = str(score)
    if game_state == "ready":
        message += "   Press an arrow key to start"
    elif game_state == "won":
        message += "   You win!!! Press r to play again"
    elif game_state == "lost":
        message += "   Game OVER. Press r to try again"

    canvas.create_text(10, len(level) * tile + 20, anchor="w",
                       fill="white", font=("Arial", 14), text=message)

    for i in range(lives):
        x = len(level[0]) * tile - 25 - i * 28
        y = len(level) * tile + 20
        canvas.create_oval(x - 9, y - 9, x + 9, y + 9,
                           fill="yellow", outline="")


def draw():
    # clear the screen and draw everything fresh
    canvas.delete("all")
    draw_maze()
    draw_characters()
    draw_text()


def on_key(event):
    # called whenever a key is pressed
    global direction, game_state

    if event.keysym in directions:
        direction = directions[event.keysym]
        if game_state == "ready":
            game_state = "playing"

    elif event.keysym.lower() == "r":
        start_game()


def game_loop():
    # runs forever: update, draw, wait, repeat
    if game_state == "playing":
        update()
    draw()
    window.after(speed, game_loop)


window.bind("<KeyPress>", on_key)
start_game()
game_loop()
window.mainloop()