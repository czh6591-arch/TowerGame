import pygame
import os

from enemy import Enemy, EliteEnemy
from towers.tower import Tower, ArcherTower, ArcherLongTower, BoltTower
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
# type of enemies: 0=tiny, 1=elite
waves = [
    [0, 5],  # level 1: 5 elite enemies
    [10, 0]  # level 2: 10 normal enemies
]

class Notification:
    def __init__(self, text, color, duration=3000):
        self.text = text
        self.color = color
        self.duration = duration
        self.start_time = pygame.time.get_ticks()
        self.font = pygame.font.SysFont("comicsans", 40)
        
    def draw(self, screen):
        elapsed = pygame.time.get_ticks() - self.start_time
        if elapsed > self.duration:
            return False
            
        alpha = 255 - int((elapsed / self.duration) * 255)
        text_surface = self.font.render(self.text, True, self.color)
        text_surface.set_alpha(alpha)
        
        x = (screen.get_width() - text_surface.get_width()) // 2
        y = screen.get_height() // 3
        
        screen.blit(text_surface, (x, y))
        return True

class Game:

    def __init__(self):
        self.width = 1200
        self.height = 700

        self.money = 500
        self.lives = 3
        self.wave_number = 0  # number of currently running wave

        self.enemies = []
        self.towers = []

        self.running = True
        self.clock = pygame.time.Clock()

        self.paused = False  # Game should start running

        self.selected_tower = None
        self.play_pause_rect = None
        
        self.spawn_x_ticks = 60  # TODO extend by levels (easy, standard, hard)

        self.screen = pygame.display.set_mode([self.width, self.height])
        self.life_font = pygame.font.SysFont("comicsans", 50)
        self.tower_price_font = pygame.font.SysFont("comicsans", 20)

        self.bg = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "bg.png")),
                                         (self.width, self.height))

        self.current_wave_enemies = waves[self.wave_number].copy()
        self.enemies_types = ['tiny', 'elite']
        self.more_enemies = True  # At start, we have enemies to spawn
        self.wave_started = False  # Track if wave has actually started

        self.playButton = button.PlayPauseButton(button_play_image, button_pause_image, (self.width * 0.04, self.height * 0.85))
        self.tower_menu = None  # to display menu on RMB on Tower

        self.new_towers_menu = menu.NewTowersMenu((self.width * 0.92, self.height * 0.68), tower_menu_image)
        self.win_or_lose = 0  # -1 lose, 0 running, 1 win
        
        # New tower placement system
        self.pending_tower_type = None  # None, 'archer', 'archer_long', 'bolt'
        self.pending_tower = None
        self.notifications = []
        
        # Tower prices
        self.tower_prices = {
            'archer': 100,
            'archer_long': 200,
            'bolt': 300
        }

    def add_notification(self, text, color):
        self.notifications.append(Notification(text, color))

    def get_tower_price(self, tower_type):
        return self.tower_prices.get(tower_type, 0)

    def can_afford(self, tower_type):
        return self.money >= self.get_tower_price(tower_type)

    def create_tower_by_type(self, tower_type, game_instance):
        if tower_type == 'archer':
            return ArcherTower(game_instance)
        elif tower_type == 'archer_long':
            return ArcherLongTower(game_instance)
        elif tower_type == 'bolt':
            return BoltTower(game_instance)
        return None

    def run(self):
        tick = 1
        debug_win_check = 0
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
                        continue

                    if event.button == pygame.BUTTON_RIGHT:  # RMB cancels pending tower or deletes menu
                        if self.pending_tower_type:
                            self.pending_tower_type = None
                            self.pending_tower = None
                        if self.tower_menu:
                            self.tower_menu = None
                        continue

                    # Handle pending tower placement
                    if self.pending_tower_type and event.button == pygame.BUTTON_LEFT:
                        if not self.new_towers_menu.item_clicked(pos):  # Don't place if clicking on menu
                            price = self.get_tower_price(self.pending_tower_type)
                            if self.can_afford(self.pending_tower_type):
                                new_tower = self.create_tower_by_type(self.pending_tower_type, self)
                                new_tower.x = pos[0]
                                new_tower.y = pos[1]
                                self.towers.append(new_tower)
                                self.money -= price
                                self.pending_tower_type = None
                                self.pending_tower = None
                        continue

                    # Check if clicked on one of the towers (only if no pending tower)
                    if not self.pending_tower_type:
                        for tower in self.towers:
                            if tower.clicked(pos):
                                self.selected_tower = tower
                                if event.button == pygame.BUTTON_RIGHT:
                                    if not self.tower_menu:
                                        self.tower_menu = menu.TowerMenu(pos, tower, tower_menu_image)
                                break

                    # Handle tower menu
                    if self.tower_menu:
                        btn_clicked = self.tower_menu.item_clicked(pos)
                        if btn_clicked:
                            btn_clicked.action(self.selected_tower)
                            self.tower_menu = None  # remove menu after click

                    # Handle new tower menu (first click - select tower type)
                    if self.new_towers_menu and not self.pending_tower_type:
                        new_tower_type = self.new_towers_menu.item_clicked(pos)
                        if new_tower_type:
                            tower_type = new_tower_type.get_tower_type()
                            if self.can_afford(tower_type):
                                self.pending_tower_type = tower_type
                                self.pending_tower = self.create_tower_by_type(tower_type, self)
                            else:
                                self.add_notification("No enough money", pygame.Color('red'))

                if event.type == pygame.MOUSEMOTION:
                    if self.pending_tower_type and self.pending_tower:
                        pos = pygame.mouse.get_pos()
                        self.pending_tower.x = pos[0]
                        self.pending_tower.y = pos[1]

            if not self.paused:
                if tick % self.spawn_x_ticks == 0:  # spawn
                    print(f"DEBUG SPAWN: tick={tick}, sum={sum(self.current_wave_enemies)}, current_wave={self.current_wave_enemies}")
                    if sum(self.current_wave_enemies) > 0:
                        self.more_enemies = True
                        self.wave_started = True  # Mark wave as started when first enemy spawns
                        for i in range(len(self.current_wave_enemies)):
                            if self.current_wave_enemies[i] > 0:
                                enemy_type = self.enemies_types[i]
                                if enemy_type == 'elite':
                                    self.enemies.append(EliteEnemy())
                                else:
                                    self.enemies.append(Enemy(enemy_type))
                                self.current_wave_enemies[i] -= 1
                                break
                    else:
                        self.more_enemies = False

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
                    elif enemy.x <= 0 and not enemy.moving_right and enemy.path_position > 5:
                        # expecting that enemies always leave scene from right to left
                        # they could have negative x when they are entering scene
                        to_del.append(enemy)
                        self.lives -= 1
                    else:
                        enemy.move()
                self.enemies = [enemy for enemy in self.enemies if enemy not in to_del]

                # Win condition: only check after wave has started and all enemies are spawned
                debug_win_check += 1
                if debug_win_check % 30 == 0:  # Print every ~1 second
                    print(f"DEBUG: tick={tick}, wave_started={self.wave_started}, more_enemies={self.more_enemies}, enemies_len={len(self.enemies)}, current_wave_enemies={self.current_wave_enemies}")
                if self.wave_started and not self.more_enemies and self.enemies == []:
                    # last enemy in the wave killed, stop game
                    self.paused = True
                    self.win_or_lose = 1  # TODO constant instead of number
                    self.wave_number = (self.wave_number + 1) % len(waves)
                    self.current_wave_enemies = waves[self.wave_number].copy()
                    self.wave_started = False  # Reset for next wave
                    self.more_enemies = True  # Prepare for next wave

                if self.lives <= 0:
                    self.paused = True
                    self.win_or_lose = -1  # TODO constant instead of number

                self.clock.tick(30)
                tick += 1

        pygame.quit()

    def draw_tower_prices(self, screen):
        # Draw prices below each tower button
        prices = [100, 200, 300]
        x_pos = self.width * 0.92
        y_start = self.height * 0.68
        
        for i, price in enumerate(prices):
            text = self.tower_price_font.render(str(price), True, pygame.Color('gold'))
            screen.blit(text, (x_pos + 20, y_start + 70 + i * 70))

    def draw_pending_tower(self, screen):
        # Draw range circle with transparency
        range_surface = pygame.Surface((self.pending_tower.range * 2, self.pending_tower.range * 2), pygame.SRCALPHA)
        pygame.draw.circle(range_surface, (128, 128, 128, 64), (self.pending_tower.range, self.pending_tower.range), self.pending_tower.range, 0)
        screen.blit(range_surface, (self.pending_tower.x - self.pending_tower.range, self.pending_tower.y - self.pending_tower.range))
        
        # Draw tower base with transparency
        tower_image = pygame.image.load(self.pending_tower.tower_images[self.pending_tower.level - 1]).convert_alpha()
        tower_image = pygame.transform.scale(tower_image, (self.pending_tower.width, self.pending_tower.height))
        tower_image.set_alpha(64)  # 25% opacity
        
        # Draw archer with transparency
        archer_image = pygame.image.load(self.pending_tower.front_images[0]).convert_alpha()
        archer_image = pygame.transform.scale(archer_image, (32, 32))
        archer_image.set_alpha(64)
        
        # Draw directly to screen
        screen.blit(tower_image, 
                    (self.pending_tower.x - self.pending_tower.width / 2, 
                     self.pending_tower.y - self.pending_tower.height / 2))
        screen.blit(archer_image,
                    (self.pending_tower.x - 32 / 2 - 12, 
                     self.pending_tower.y - 32 / 2 - 52))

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
            
        # Draw pending tower with transparency
        if self.pending_tower:
            self.draw_pending_tower(self.screen)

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
        self.draw_tower_prices(self.screen)

        if self.win_or_lose != 0:
            if self.win_or_lose == 1:
                self.screen.blit(win_image, ((self.width - win_image.get_width()) / 2, self.height * 0.5))
            else:
                self.screen.blit(fail_image, ((self.width - fail_image.get_width()) / 2, self.height * 0.5))
                
        # Draw notifications
        self.notifications = [n for n in self.notifications if n.draw(self.screen)]

        pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    game.run()