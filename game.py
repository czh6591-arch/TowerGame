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
# type of enemies: 0=tiny, 1=elite, etc.
waves = [
    [0, 5, 0, 0],  # Level 1: 5 elite enemies (boss level)
    [10, 0, 0, 0]  # Level 2: 10 normal enemies
]

class Game:

    def __init__(self):
        self.width = 1200
        self.height = 700

        self.money = 500
        self.lives = 3
        self.wave_number = 0 # number of currently running wave

        self.enemies = []

        self.towers = []

        self.running = True
        self.clock = pygame.time.Clock()

        self.paused = False

        self.selected_tower = None
        self.play_pause_rect = None
        
        self.spawn_x_ticks = 30 # TODO extend by levels (easy, standard, hard)

        self.screen = pygame.display.set_mode([self.width, self.height])
        self.life_font = pygame.font.SysFont("comicsans", 50)
        self.warning_font = pygame.font.SysFont("comicsans", 40)

        self.bg = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "bg.png")),
                                         (self.width, self.height))

        self.current_wave_enemies = waves[0]
        self.enemies_types = ['tiny', 'elite', 'tiny', 'tiny']

        self.playButton = button.PlayPauseButton(button_play_image, button_pause_image, (self.width * 0.04, self.height * 0.85))
        self.tower_menu = None  # to display menu on RMB on Tower

        self.new_towers_menu = menu.NewTowersMenu((self.width * 0.92, self.height * 0.68), tower_menu_image)
        self.win_or_lose = 0 # -1 lose, 0 running, 1 win
        
        # New tower placement system
        self.placing_tower = None  # Tower being placed (preview mode)
        self.placing_tower_type = None  # Type of tower being placed
        
        # Warning message system
        self.warning_message = None
        self.warning_start_time = 0
        self.warning_duration = 3000  # 3 seconds

    def run(self):
        tick = 1
        more_enemies = sum(self.current_wave_enemies) > 0
        mouse_dragging = False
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
                        # Cancel tower placement on right click
                        if self.placing_tower:
                            self.placing_tower = None
                            self.placing_tower_type = None

                    # Handle tower placement (second click)
                    if self.placing_tower and event.button == pygame.BUTTON_LEFT:
                        # Place the tower at current mouse position
                        self.placing_tower.move(pos)
                        self.towers.append(self.placing_tower)
                        self.money -= self.placing_tower.cost
                        self.placing_tower = None
                        self.placing_tower_type = None
                        continue

                    for tower in self.towers: # check if clicked on one of the towers
                        if tower.clicked(pos):
                            self.selected_tower = tower
                            if event.button == pygame.BUTTON_LEFT:
                                mouse_dragging = True

                            if event.button == pygame.BUTTON_RIGHT:
                                if not self.tower_menu:
                                    self.tower_menu = menu.TowerMenu(pos, tower, tower_menu_image)

                    # handle tower menu
                    if self.tower_menu:
                        btn_clicked = self.tower_menu.item_clicked(pos)
                        if btn_clicked:
                            btn_clicked.action(self.selected_tower)
                            self.tower_menu = None #  remove menu after click

                     # handle new tower menu - first click to select tower type
                    if self.new_towers_menu and not self.placing_tower:
                         new_tower_button = self.new_towers_menu.item_clicked(pos)
                         if new_tower_button:
                             # Create a temporary tower to check cost
                             temp_tower = new_tower_button.action(self)
                             if self.money >= temp_tower.cost:
                                 # Enter placement mode
                                 self.placing_tower_type = new_tower_button
                                 self.placing_tower = temp_tower
                             else:
                                 # Show not enough money warning
                                 self.show_warning("Not enough money")

                if event.type == pygame.MOUSEMOTION:
                    # Update preview tower position
                    if self.placing_tower:
                        pos = pygame.mouse.get_pos()
                        self.placing_tower.move(pos)
                    # Original drag functionality - only if paused and not placing tower
                    elif mouse_dragging and self.paused:
                        pos = pygame.mouse.get_pos()
                        self.selected_tower.move(pos)

                if mouse_dragging and event.type == pygame.MOUSEBUTTONUP: # end dragging
                    self.selected_tower = None
                    mouse_dragging = False

            if not self.paused:
                if tick % self.spawn_x_ticks == 0: # spawn
                    if sum(self.current_wave_enemies) > 0:
                        more_enemies = True
                        for i in range(len(self.current_wave_enemies)):
                            if self.current_wave_enemies[i] > 0:
                                self.enemies.append(Enemy(self.enemies_types[i]))
                                self.current_wave_enemies[i] -= 1
                                break
                    else:
                        more_enemies = False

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

                if self.enemies == [] and not more_enemies:
                    # last enemy in the wave killed, stop game
                    self.paused = True
                    self.win_or_lose = 1  # TODO constant instead of number
                    self.wave_number = (self.wave_number + 1) % len(waves)
                    self.current_wave_enemies = waves[self.wave_number]

                if self.lives <= 0:
                    self.paused = True
                    self.win_or_lose = -1  # TODO constant instead of number

                self.clock.tick(30)
                tick += 1

        pygame.quit()

    def show_warning(self, message):
        '''Show a warning message that fades out after 3 seconds'''
        self.warning_message = message
        self.warning_start_time = pygame.time.get_ticks()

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

        # Draw placing tower with transparency
        if self.placing_tower:
            self.draw_placing_tower()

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

        if self.win_or_lose != 0:
            if self.win_or_lose == 1:
                self.screen.blit(win_image, ((self.width - win_image.get_width()) / 2, self.height * 0.5))
            else:
                self.screen.blit(fail_image, ((self.width - fail_image.get_width()) / 2, self.height * 0.5))

        # Draw warning message
        self.draw_warning()

        pygame.display.flip()

    def draw_placing_tower(self):
        '''Draw the placing tower with 25% transparency'''
        # Create a temporary surface for the tower
        temp_surface = pygame.Surface((self.placing_tower.width, self.placing_tower.height), pygame.SRCALPHA)
        
        # Draw tower base
        tower_image = pygame.image.load(self.placing_tower.tower_images[self.placing_tower.level - 1])
        tower_image = pygame.transform.scale(tower_image, (self.placing_tower.width, self.placing_tower.height))
        tower_image.set_alpha(64)  # 25% transparency (255 * 0.25 = 64)
        temp_surface.blit(tower_image, (0, 0))
        
        # Draw range circle with transparency
        range_surface = pygame.Surface((self.placing_tower.range * 2, self.placing_tower.range * 2), pygame.SRCALPHA)
        pygame.draw.circle(range_surface, (128, 128, 128, 64), (self.placing_tower.range, self.placing_tower.range), self.placing_tower.range, 0)
        self.screen.blit(range_surface, (self.placing_tower.x - self.placing_tower.range, self.placing_tower.y - self.placing_tower.range))
        
        # Draw the tower
        self.screen.blit(temp_surface, (self.placing_tower.x - self.placing_tower.width / 2, self.placing_tower.y - self.placing_tower.height / 2))

    def draw_warning(self):
        '''Draw warning message with fade out effect'''
        if self.warning_message:
            current_time = pygame.time.get_ticks()
            elapsed = current_time - self.warning_start_time
            
            if elapsed < self.warning_duration:
                # Calculate alpha (fade out)
                alpha = 255 - int((elapsed / self.warning_duration) * 255)
                if alpha < 0:
                    alpha = 0
                
                # Render text
                text_surface = self.warning_font.render(self.warning_message, True, pygame.Color('red'))
                text_surface.set_alpha(alpha)
                
                # Center the text
                text_rect = text_surface.get_rect(center=(self.width / 2, self.height / 4))
                self.screen.blit(text_surface, text_rect)
            else:
                self.warning_message = None

game = Game()
game.run()