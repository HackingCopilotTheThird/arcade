import curses
import random

# screen setup
screen = curses.initscr()
curses.noecho()
curses.cbreak()
curses.curs_set(0)

window = curses.newwin(25, 60, 0, 0)
window.keypad(True)
window.timeout(75)

snake = [[10, 30], [10, 31], [10, 32]]
direction = [0, -1]

score = 0
game_over = False

# put the food inside the border
food = [random.randint(1, 23), random.randint(1, 58)]
while food in snake:
    food = [random.randint(1, 23), random.randint(1, 58)]

try:
    while not game_over:
        window.erase()
        window.border(0)
        window.addstr(0, 2, " Score: " + str(score) + " ")
        window.addstr(food[0], food[1], "*")

        # draw snake
        window.addstr(snake[0][0], snake[0][1], "O")
        for part in snake[1:]:
            window.addstr(part[0], part[1], "o")

        key = window.getch()

        if (key == curses.KEY_UP or key == ord("w")) and direction != [1, 0]:
            direction = [-1, 0]
        if (key == curses.KEY_DOWN or key == ord("s")) and direction != [-1, 0]:
            direction = [1, 0]
        if (key == curses.KEY_LEFT or key == ord("a")) and direction != [0, 1]:
            direction = [0, -1]
        if (key == curses.KEY_RIGHT or key == ord("d")) and direction != [0, -1]:
            direction = [0, 1]          
        if key == ord("q"):
            game_over = True

        new_row = snake[0][0] + direction[0]
        new_column = snake[0][1] + direction[1]
        new_head = [new_row, new_column]

        if new_row == 0 or new_row == 24 or new_column == 0 or new_column == 59:
            game_over = True
        elif new_head in snake:
            game_over = True
        else:
            snake.insert(0, new_head)
            if new_head == food:
                score += 1
                food = [random.randint(1, 23), random.randint(1, 58)]
                while food in snake:
                    food = [random.randint(1, 23), random.randint(1, 58)]
            else:
                snake.pop()

    # game over screen (runs once, after the loop)
    window.erase()
    window.border(0)
    window.addstr(9, 20, f"Game Over! Score: {score}")
    window.refresh()
    curses.napms(3000)

finally:
    curses.endwin()
    print("Final Score:", score)