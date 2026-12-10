import random

# --- setup ---
width  = 20
height = 10

# the snake is a  list of [x, y] spots. the first spot  is the head.
snake = [[10, 5], [11, 5], [12, 5]]

direction = "a"   # w = up, a = left, s = down, d = right
score = 0
playing  = True

# put the first food somewhere  that is  not on the snake
food = [random.randint(0, width - 1), random.randint(0, height - 1)]
while food in snake:
    food = [random.randint(0, width - 1), random.randint(0, height - 1)]

print("SNAKE!")
print("Type w, a, s or d and press Enter to move.")
print("Just press Enter to keep going the same way. Type q to quit.")

# --- main game loop ---
while playing:

    # 1. draw the board
    print()
    print("+" + "-" * width + "+")
    for y in range(height):
        row = ""
        for x in range(width):
            if [x, y] == snake[0]:
                row = row+"O"      # head
            elif [x, y] in snake:
                row = row + "o"      # body
            elif [x, y] == food:
                row = row+"*"      # food
            else:
                row = row + " "      #  empty
        print("|" + row + "|")
    print("+" + "-" * width + "+")
    print("Score:", score)

    # 2. ask  the player for  a move
    move = input("Move: ")

    if move == "q":
        print("You quit. Final score:", score)
        break

    # 3. change direction (but not straight backwards)
    if move == "w" and direction != "s":
        direction = "w"
    if move == "s" and direction != "w":
        direction = "s"
    if move == "a" and direction != "d":
        direction = "a"
    if move == "d" and direction != "a":
        direction = "d"   

    # 4. work out where the head will be after  this  step
    x = snake[0][0]
    y  = snake[0][1]

    if direction == "w":
        y = y - 1 
    if direction == "s":
        y = y + 1
    if direction == "a":
        x = x - 1
    if direction == "d":
        x = x + 1

    new_head = [x, y] 

    # 5. check if the snake  hit a  wall  or itself
    if x < 0 or x >= width or y < 0 or y >= height:
        print("You hit the wall! Game over. Final score:", score)
        playing = False
    elif new_head in snake:
        print("You ran into yourself! Game over. Final score:", score)
        playing = False
    else:
        # 6. move  the  snake: add  the  new head at the front
        snake.insert(0, new_head)

        if new_head == food:
            # ate the food: score a point and keep the  tail (so we  grow)
            score =  score + 1
            food = [random.randint(0, width - 1), random.randint(0, height - 1)]
            while food in snake:
                food = [random.randint(0, width - 1), random.randint(0, height - 1)]  
        else:
            # didn't  eat: remove the tail so  the snake stays the same length
            snake.pop()
