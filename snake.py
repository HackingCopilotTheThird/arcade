import curses 
import random

#screen setup
screen = curses.initscr()
curses.noecho()
curses.curs_set(0)

window = curses.newwin(20, 60, 0, 0)
window.keypad(True)
window.timeout(75)

snake = [[10, 30], [10, 31], [10, 32]]

direction = [0, -1]

score = 0
game_over = False

food = [random.randint(1, 18), random.randint(1, 58)] # put the food inside the border 
while food in snake:
    food = [random.randint(1, 18), random.randint(1, 58)]


try:
    while game_over == False:

        window.clear()
        window.border(0)
        window.addstr(0, 2, " Score + " + str(score) + "")
        window.addstr(food[0], food[1], "*")

        #draw snake
        window.addstr
