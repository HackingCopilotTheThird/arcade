import curses
import random
import time

#game settings
paddle_height = 5
win_score = 10
fps = 240

ball_speed = 36.0
max_speed = 90.0
ball_up_down_speed = 22.0
cpu_speed = 15.0
player_speed = 2.0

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
        self.ball_x = self.width / 2
        self.ball_y = (self.top + self.bottom) / 2

        self.ball_speed_x = ball_speed * direction
        self.ball_speed_y = random.uniform(-8,8)

        self.start_time = time.time() + 1

    #checks what button is pressed
    def check_buttons(self):
        while True:
            key = self.screen.getch()

            if key == -1:
                break
            
            if key == ord('q') or key == ord('Q'):
                return False
            
            if key == ord('p') or key == ord('P'):
                self.paused = not self.paused
            
            elif (key == ord('r') or key == ord('R')) and self.game_over:
                self.reset_game()
            
            elif key == curses.KEY_UP or key == ord('w') or key == ord('W'):
                self.player_y -= player_speed
            
            elif key == curses.KEY_DOWN or key == ord('s') or key == ord('S'):
                self.player_y += player_speed
    
        #keeps the paddle inside the screen
        max_height = self.field_height - paddle_height

        self.player_y = max(0, min(max_height, self.player_y))

        return True
    
    #makes the computer move a paddle
    def move_cpu(self, dt):
        max_height = self.field_height - paddle_height

        if self.ball_speed_x > 0:
            target = (self.ball_y - self.top) - paddle_height / 2

            difference = target - self.cpu_y

            if abs(difference) > 0.8:
                move = max(-cpu_speed * dt, min(cpu_speed * dt, difference))
                self.cpu_y += move

        else:
            #move computer back to the middle
            difference = max_height / 2 - self.cpu_y

            move = max(-4 * dt, min(4 * dt, difference))
            self.cpu_y += move
        
        self.cpu_y = max(0, min(max_height, self.cpu_y))

    #updates where the ball is going
    def update_game(self, dt):
        if self.paused or self.game_over:
            return
        
        self.move_cpu(dt)
        if time.time() < self.start_time:
            return
        
        self.ball_x += self.ball_speed_x * dt
        self.ball_y += self.ball_speed_y * dt

        #makes the ball bounce off the top and the bottom
        if self.ball_y < self.top:
            self.ball_y = self.top
            self.ball_speed_y = abs(self.ball_speed_y)
        
        elif self.ball_y > self.bottom:
            self.ball_y = self.bottom
            self.ball_speed_y = -abs(self.ball_speed_y)
        
        ball_row = int(round(self.ball_y))

        #checks if the ball has hit the paddle
        if self.ball_speed_x < 0 and self.player_x - 1 <= self.ball_x <= self.player_x +1:
            paddle_top = self.top + int(round(self.player_y))

            if paddle_top <= ball_row < paddle_top + paddle_height:
                self.bounce_ball(paddle_top, ball_row, 1, self.player_x + 1)
        
        #checks if the ball hit the computer paddle
        if self.ball_speed_x > 0 and self.cpu_x - 1 <= self.ball_x <= self.cpu_x + 1:
            paddle_top = self.top + int(round(self.cpu_y))

            if paddle_top <= ball_row < paddle_top + paddle_height:
                self.bounce_ball(paddle_top, ball_row, -1, self.cpu_x - 1)
        
        #checks if someone gets a point
        if self.ball_x < 0:
            self.add_point(1)
        
        elif self.ball_x > self.width - 1:
            self.add_point(0)
        
    #make the ball bounce off a paddle
    def bounce_ball(self, paddle_top, ball_row, direction, new_x):
        middle = paddle_top + (paddle_height - 1) / 2

        difference = (ball_row - middle) / (paddle_height / 2)

        speed = min(max_speed, abs(self.ball_speed_x) * 1.06) #this number is for test


        self.ball_speed_x = speed * direction
        self.ball_speed_y = difference * ball_up_down_speed

        self.ball_x = new_x
    
    #add a point to the score
    def add_point(self, player):
        self.score[player] += 1

        if self.score[player] >= win_score:
            self.game_over = True
            self.winner = player
        
        else:
            #send the ball to the player who lost the point
            if player == 1:
                self.reset_ball(-1)
            else:
                self.reset_ball(1)
    
    #draws everything on the screen
    def draw_game(self):
        screen = self.screen

        screen.erase()
        self.get_size()

        if self.width < min_width or self.height < min_height:
            safe_add(screen, 0, 0, "Make Your Terminal bigger")
            screen.refresh()
            return
        

        #shows the scene
        score_text = f"YOU {self.score[0]}  :  {self.score[1]} CPU"

        safe_add(
            screen,
            0,
            max(0, (self.width - len(score_text)) // 2),
            score_text,
            curses.A_BOLD
        )

        #draws the top and bottom wall
        safe_add(screen, 1, 0, "-"  * self.width)
        safe_add(screen, self.height - 1, 0, "-" * (self.width - 1))

        #draws the middle line
        for y in range(self.top, self.bottom + 1, 2):
            safe_add(screen, y, self.width // 2, ":")
        
        #draws the paddles
        player_y = self.top + int(round(self.player_y))
        cpu_y = self.top + int(round(self.cpu_y))

        for i in range(paddle_height):
            safe_add(screen, player_y + i, self.player_x, " ", curses.A_REVERSE)
            safe_add(screen, cpu_y + i, self.cpu_x, " ", curses.A_REVERSE)
        
        #draws the ball
        ball_x = max(0, min(self.width - 1, int(round(self.ball_x))))
        ball_y = max(self.top, min(self.bottom, int(round(self.ball_y))))

        safe_add(screen, ball_y, ball_x, "O", curses.A_BOLD)

        #shows messages during the game while playing
        if self.game_over:

            if self.winner == 0:
                message = "YOU WINNNN"
            else:
                message = "CPU WINNSSS"

            self.show_middle(message + "- Press R to play again or Q to quit")
        
        elif self.paused:
            self.show_middle("PAUSED - Press P To Continue")
        
        elif time.time() < self.start_time:
            self.show_middle("Get Ready...", 3)
        
        screen.refresh()
    
    #puts a message in the middle of the screen
    def show_middle(self, message, extra=0):
        y = (self.top + self.bottom) // 2 + extra
        x = max(0, (self.width - len(message)) // 2)

        safe_add(self.screen, y, x, message, curses.A_BOLD)

    #runs the game
    def play(self):
        frame_time = 1.0 / fps
        last_time = time.time()

        while True:
            current_time = time.time()

            dt = min(0.05, current_time - last_time)
            last_time = current_time

            if not self.check_buttons():
                break
            
            self.update_game(dt)
            self.draw_game()

            time_used = time.time() - current_time

            if time_used < frame_time:
                time.sleep(frame_time - time_used)

#starts everything
def main(screen):
    try:
        curses.curs_set(0)
    except curses.error:
        pass

    screen.nodelay(True)
    screen.keypad(True)

    game = Game(screen)
    game.play()

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass