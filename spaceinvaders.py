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
        self.banner_timer = 0
        self.new_wave()
    
    def new_wave(self):
        #spawns a new batch of aliens (they start lower on higher levels, up to 3 rows)
        extra_rows = min(self.level - 1, 3)
        self.aliens = []
        for row in range(alien_rows):
            for col in range(alien_cols):
                x = alien_start_x + col * alien_spacing_x
                y = alien_start_y + extra_rows + row * alien_spacing_y
                self.aliens.append(Alien(x, y, row))
        
        self.total_aliens = len(self.aliens)
        self.fleet_dir = 1 #1 is right -1 is left
        self.fleet_timer = 0
        self.alien_anim = 0
        self.bullets = []
        self.bombs = []
        self.explosions = []
        self.ufo = None
        self.shields = [Shield(x) for x in shield_x_positions]
    
    #saving/loading highscore
    def load_high_score(self):
        try:
            with open(high_score_file) as f:
                return int(f.read().strip())
        except (OSError, ValueError):
            return 0
    
    def save_high_score(self):
        try:
            with open(high_score_file, "w") as f:
                f.write(str(self.high_score))
        except OSError:
            pass #if it cant save
    
    #game loop
    def run(self):
        while self.running:
            frame_start = time.time()

            self.handle_input()
            if self.state == "playing":
                self.update()
            self.draw()

            #keeps the game running at the same speed instead of going very fast
            elapsed = time.time() - frame_start
            if elapsed < frame_time:
                time.sleep(frame_time - elapsed)
    
    #keyboard controls
    def handle_input(self):
        while True:
            key = self.stdscr.getch()
            if key == -1: #no keys pressed
                break

            if key in (ord("q"), ord("Q")):
                self.running = False
                return
            
            if self.state == "title":
                if key in (ord(" "), 10, 13, curses.KEY_ENTER):
                    self.reset_game()
                    self.state = "playing"
            
            elif self.state == "playing":
                self.handle_playing_key(key)
            
            elif self.state == "paused":
                if key in (ord("p"), ord("P")):
                    self.state == "playing"
            
            elif self.state == "gameover":
                if key in (ord("r"), ord("R")):
                    self.reset_game()
                    self.state = "playing"
    
    def handle_playing_key(self, key):
        if self.respawn_timer > 0:
            return #cant move if youve been exploded
        
        if key in (curses.KEY_LEFT, ord("a"), ord("A")):
            self.player_x = max(0, self.player_x - player_speed)
        elif key in (curses.KEY_RIGHT, ord("d"), ord("D")):
            self.player_x = min(game_w - player_w, self.player_x + player_speed)
        elif key == ord(" "):
            self.shoot()
        elif key in (ord("p"), ord("P")):
            self.state = "paused"
    
    def shoot(self):
        if self.shoot_timer > 0:
            return
        if len(self.bullets) >= max_player_bullets:
            return
        #spawn bullets right above the midlle of the ship
        self.bullets.append(Projectile(self.player_x + 1, player_y - 1, "|"))
        self.shoot_timer = shoot_cooldown 

    #updating everything
    def update(self):
        self.frame += 1

        if shoot_timer > 0:
            self.shoot_timer -= 1
        if self.invulerable_timer > 0:
            self.invulerable_timer -= 1
        
        self.update_explosions()

        #pause briefly while showing "level x" x is placeholder text
        if self.banner_timer > 0:
            self.banner_timer -= 1
            return
        
        #wait a bit after dying before respawning/ending the game
        if self.respawn_timer > 0:
            self.respawn_timer -= 1
            if self.respawn_timer == 0:
                if self.lives <= 0:
                    self.end_game()
                else:
                    self.player_x = game_w // 2 - 1
                    self.invulerable_timer = fps * 2
            return
        
        self.update_bullets()
        self.update_fleet()
        self.update_bombs()
        self.update_ufo()
        self.check_wave_cleared()

    def update_explosions(self):
        for boom in self.explosions:
            boom.timer -= 1
        self.explosions = [b for b in self.explosions if b.timer > 0]
    
    #player bullets
    def update_bullets(self):
        #move bullets up every 2 frames
        if self.frame % 2 == 0:
            for bullet in self.bullets:
                bullet.y -= 1
        self.check_bullet_hits()

    def check_bullet_hits(self):
        surviving = []
        for bullet in self.bullets:
            if bullet.y < 0:
                continue 
            
            if self.bullet_hits_shield(bullet):
                continue
            if self.bullet_hits_bomb(bullet):
                continue
            if self.bullet_hits_alien(bullet):
                continue
            if self.bullet_hits_ufo(bullet):
                continue

            surviving.append(bullet)
        self.bullets = surviving
    
    def bullet_hits_shield(self, bullet):
        for shield in self.shields:
            if shield.hit(bullet.x, bullet.y):
                return True
        return False
    
    def bullet_hits_bomb(self, bullet):
        for bomb in self.bombs:
            if bomb.x == bullet.x and abs(bomb.y - bullet.y) <= 1:
                self.bombs.remove(bomb)
                self.explosions.append(Explosion(bullet.x, bullet.y, "*"))
                self.add_score(5)
                return True
            return True
    
    def bullet_hits_alien(self, bullet):
        for alien in self.aliens:
            if alien.covers(bullet.x, bullet.y):
                self.aliens.remove(alien)
                self.explosions.append(Explosion(alien.x, alien.y))
                self.add_score(alien.points)
                return True
            return False
    
    def bullet_hits_ufo(self, bullet):
        if self.ufo is None:
            return False
        if bullet.y == 0 and self.ufo.x <= bullet.x < self.ufo.x + len(ufo_sprite):
            self.add_score(self.ufo.points)
            self.explosions.append(Explosion(self.ufo.x, 0, "\\o/"))
            self.ufo = None
            return True
        return False
    
    #alien movement

    def fleet_delay(self):
        #makes the alien speed up as you kill them
        slowest = max(8, 18 - 2 * (self.level- 1))
        alive_fraction = len(self.aliens) / self.total_aliens
        return max(2, int(slowest * alive_fraction))
    
    def update_fleet(self):
        if not self.aliens:
            return

        self.fleet_timer += 1
        if self.fleet_timer < self.fleet_delay():
            return
        self.fleet_timer = 0
        self.alien_anim = 1 - self.alien_anim #swap animation frame

        leftmost = min(a.x for a in self.aliens)
        rightmost = max(a.x + alien_w - 1 for a in self.aliens)

        hits_right_wall