import pygame
import os

from enemy import Enemy
from towers.tower import Tower
from menu import button
from menu import menu

pygame.init()
pygame.font.init()


star_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "star.png")), (32, 32))
heart_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "heart.png")), (32, 32))
button_pause_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "button_pause.png")), (64, 64))
button_play_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "button_play.png")), (64, 64))

tower_menu_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "menu", "table.png")), (64, 64))

win_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "menu", "header_win.png")), (128, 65))
fail_image = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "menu", "header_failed.png")), (128, 64))

# n arrays, where each item denotes count of enemies of specific type
# type of enemies:
# waves[0] = Boss level: 5 elite enemies
# waves[1] = Normal level: regular enemies
waves = [
    [5],  # Boss level - 5 elite enemies
    [5, 0, 0, 0]  # Normal level
]

# Enemy types for each wave
wave_enemy_types = [
    ['tiny'],  # Boss level uses tiny enemies but as elites
    ['tiny', 'tiny', 'tiny', 'tiny']  # Normal level
]

# Is this wave a boss/elite wave?
wave_is_boss = [True, False]

class Message:
    '''Floating message that fades out over time'''
    def __init__(self, text, pos, color, duration=3000):
        self.text = text
        self.pos = pos
        self.color = color
        self.duration = duration
        self.start_time = pygame.time.get_ticks()
        self.font = pygame.font.SysFont("comicsans", 30, bold=True)
        self.alpha = 255
        
    def is_expired(self):
        return pygame.time.get_ticks() - self.start_time > self.duration
    
    def draw(self, screen):
        elapsed = pygame.time.get_ticks() - self.start_time
        progress = elapsed / self.duration
        self.alpha = max(0, int(255 * (1 - progress)))
        
        text_surface = self.font.render(self.text, True, self.color)
        text_surface.set_alpha(self.alpha)
        
        # Add a slight upward movement
        y_offset = int(elapsed / 50)
        pos = (self.pos[0], self.pos[1] - y_offset)
        
        screen.blit(text_surface, pos)

class Game:

    def __init__(self):
        self.width = 1200
        self.height = 700

        self.money = 5000
        self.lives = 3
        self.wave_number = 0 # number of currently running wave

        self.enemies = []
        # Remove test enemies and towers
        # self.enemies.append(Enemy('tiny'))  # testing

        self.towers = []
        # self.towers.append(Tower('archer_long', self))  # testing

        self.running = True
        self.clock = pygame.time.Clock()

        self.paused = False

        self.selected_tower = None
        self.play_pause_rect = None
        
        self.spawn_x_ticks = 30 # TODO extend by levels (easy, standard, hard)

        self.screen = pygame.display.set_mode([self.width, self.height])
        self.life_font = pygame.font.SysFont("comicsans", 50)

        self.bg = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "bg.png")),
                                         (self.width, self.height))

        self.current_wave_enemies = waves[0].copy()
        self.enemies_types = wave_enemy_types[0]
        self.current_wave_is_boss = wave_is_boss[0]

        self.playButton = button.PlayPauseButton(button_play_image, button_pause_image, (self.width * 0.04, self.height * 0.85))
        self.tower_menu = None  # to display menu on RMB on Tower

        self.new_towers_menu = menu.NewTowersMenu((self.width * 0.92, self.height * 0.68), tower_menu_image)
        self.win_or_lose = 0 # -1 lose, 0 running, 1 win

        # New tower placement system
        self.placing_tower = None  # Tower being placed (ghost)
        self.placing_tower_type = None  # Button type for the tower being placed
        self.messages = []  # Floating messages

    def run(self):
        tick = 1
        moreEnemies = True  # Start with True to prevent immediate win
        wave_started = False  # Track if wave has actually started spawning
        while self.running:
            self.draw()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()

                    if self.playButton.clicked(pos):  # clicked on Play/Pause
                        self.paused = not self.paused
                        self.win_or_lose = 0  # reset

                    if event.button == pygame.BUTTON_RIGHT: # RMB deletes existing TowerMenu from everywhere
                        if self.tower_menu:
                            self.tower_menu = None
                        # Cancel tower placement on RMB
                        if self.placing_tower:
                            self.placing_tower = None
                            self.placing_tower_type = None

                    # Handle tower placement (second click)
                    if self.placing_tower and event.button == pygame.BUTTON_LEFT:
                        # Check if clicking on UI elements
                        if not self.new_towers_menu.item_clicked(pos) and not self.playButton.clicked(pos):
                            # Place the tower
                            self.placing_tower.x = pos[0]
                            self.placing_tower.y = pos[1]
                            self.towers.append(self.placing_tower)
                            self.placing_tower = None
                            self.placing_tower_type = None
                            continue

                    # Handle clicks on existing towers
                    tower_clicked = False
                    for tower in self.towers: # check if clicked on one of the towers
                        if tower.clicked(pos):
                            self.selected_tower = tower
                            tower_clicked = True
                            if event.button == pygame.BUTTON_RIGHT:
                                # not sure if this should be here at all, if shouldnt be handled by Tower.draw
                                if not self.tower_menu:
                                    self.tower_menu = menu.TowerMenu(pos, tower, tower_menu_image)

                    if tower_clicked:
                        continue

                    # handle tower menu
                    if self.tower_menu:
                        btn_clicked = self.tower_menu.item_clicked(pos)
                        if btn_clicked:
                            btn_clicked.action(self.selected_tower)
                            self.tower_menu = None #  remove menu after click

                    # handle new tower menu
                    if self.new_towers_menu and not self.placing_tower:
                         new_tower_btn = self.new_towers_menu.item_clicked(pos)
                         if new_tower_btn:
                             cost = new_tower_btn.get_cost()
                             if self.money >= cost:
                                 # Start placement mode - create ghost tower
                                 self.placing_tower = new_tower_btn.action(self)
                                 self.placing_tower_type = new_tower_btn
                                 self.money -= cost
                             else:
                                 # Show "No enough money" message
                                 self.messages.append(Message(
                                     "No enough money",
                                     (pos[0], pos[1] - 30),
                                     pygame.Color('red'),
                                     3000
                                 ))

            if not self.paused:
                moreEnemies = False
                if tick % self.spawn_x_ticks == 0: # spawn
                    if sum(self.current_wave_enemies) > 0:
                        moreEnemies = True
                        wave_started = True  # Mark that wave has started
                        for i in range(len(self.current_wave_enemies)):
                            if self.current_wave_enemies[i] > 0:
                                # Check if this is a boss wave
                                is_elite = self.current_wave_is_boss
                                self.enemies.append(Enemy(self.enemies_types[i], is_elite=is_elite))
                                self.current_wave_enemies[i] -= 1
                                break
                    else:
                        moreEnemies = False

                # resolve shooting
                to_del = []
                for tower in self.towers:
                    if not tower.destroyed:
                        tower.attack(self.enemies)
                    else:  # remove sold towers
                        to_del.append(tower)
                self.towers = [tower for tower in self.towers if tower not in to_del]

                to_del = []
                for enemy in self.enemies:
                    if enemy.current_health <= 0:
                        to_del.append(enemy)
                        self.money += enemy.get_value()
                    elif enemy.x <= 0 and not enemy.moving_right:
                        # expecting that enemies always leave scene from right to left
                        # they could have negative x when they are entering scene
                        to_del.append(enemy)
                        self.lives -= 1
                    else:
                        enemy.move()
                self.enemies = [enemy for enemy in self.enemies if enemy not in to_del]

                if wave_started and self.enemies == [] and not moreEnemies:
                    # last enemy in the wave killed, stop game
                    self.paused = True
                    self.win_or_lose = 1  # TODO constant instead of number
                    self.wave_number = (self.wave_number + 1) % len(waves)
                    self.current_wave_enemies = waves[self.wave_number].copy()
                    self.enemies_types = wave_enemy_types[self.wave_number]
                    self.current_wave_is_boss = wave_is_boss[self.wave_number]
                    wave_started = False  # Reset for next wave

                if self.lives <= 0:
                    self.paused = True
                    self.win_or_lose = -1  # TODO constant instead of number

                self.clock.tick(30)
                tick += 1

        pygame.quit()

    def draw(self):
        '''
        Draw all elements
        :return: None
        '''
        # background
        self.screen.blit(self.bg, (0, 0))

        for enemy in self.enemies:
            enemy.draw(self.screen)

        for tower in self.towers:
            tower.draw(self.screen)

        # Draw ghost tower if placing
        if self.placing_tower:
            mouse_pos = pygame.mouse.get_pos()
            self.placing_tower.x = mouse_pos[0]
            self.placing_tower.y = mouse_pos[1]
            self.placing_tower.draw(self.screen, alpha=64)  # 25% opacity

        # draw money, lives buy menu
        self.screen.blit(star_image, (self.width * 0.9, self.height * 0.10))
        self.screen.blit(self.life_font.render(str(self.money), False, pygame.Color('red')), (self.width * 0.94, self.height * 0.11))
        self.screen.blit(heart_image, (self.width * 0.9, self.height * 0.18))
        self.screen.blit(self.life_font.render(str(self.lives), False, pygame.Color('red')), (self.width * 0.94, self.height * 0.18))

        # draw play pause
        self.playButton.set_paused(self.paused)
        self.playButton.draw(self.screen)

        # draw tower menu
        if self.tower_menu:
            self.tower_menu.draw(self.screen)

        # draw add tower menu
        self.new_towers_menu.draw(self.screen)

        # Draw messages
        for message in self.messages[:]:
            if message.is_expired():
                self.messages.remove(message)
            else:
                message.draw(self.screen)

        if self.win_or_lose != 0:
            if self.win_or_lose == 1:
                self.screen.blit(win_image, ((self.width - win_image.get_width()) / 2, self.height * 0.5))
            else:
                self.screen.blit(fail_image, ((self.width - fail_image.get_width()) / 2, self.height * 0.5))

        pygame.display.flip()

game = Game()
game.run()
