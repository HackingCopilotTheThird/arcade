import random


width = 20
height = 10

#snake is x, y spots
snake = [[10, 5], [11, 5], [12, 5]]

direction = "a" #w = up, d = down, a = left, d = right
score = 0
playing = True

#put food somewhere that is not the snake

food = [random.randint(0, width - 1), random.randint(0, height - 1)]
while food in snake:
    food = [random.randint(0, width - 1), random.randint(0, height - 1)]

print("The Snake Game!!!")
print("w, a, s, d to move (up, left, right, down) or enter to continue moving in the same direction")
