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
waves = [
    [5, 0, 0, 0],      # Level 1: 5 elite enemies
    [5, 0, 0, 0],      # Level 2: 5 normal enemies
    [5, 0, 0, 0]       # Level 3: 5 normal enemies
]

enemy_wave_types = [
    ['elite', 'elite', 'elite', 'elite'],  # Level 1: elite enemies
    ['tiny', 'tiny', 'tiny', 'tiny'],  # Level 2: normal enemies
    ['tiny', 'tiny', 'tiny', 'tiny']  # Level 3: normal enemies
]

class Game:

    def __init__(self):
        self.width = 1200
        self.height = 700

        self.money = 1000  # 增加初始金币，以便玩家可以购买炮塔
        self.lives = 3
        self.wave_number = 0 # number of currently running wave

        self.enemies = []
        #self.enemies.append(Enemy('tiny'))  # testing

        self.towers = []
        #self.towers.append(Tower('archer_long', self))  # testing

        self.running = True
        self.clock = pygame.time.Clock()

        self.paused = False

        self.selected_tower = None
        self.play_pause_rect = None
        
        self.spawn_x_ticks = 30 # TODO extend by levels (easy, standard, hard)
        
        # New variables for tower placement
        self.placing_tower = False
        self.selected_tower_type = None
        self.preview_tower = None
        
        # Notification variables
        self.notification_text = ""
        self.notification_timer = 0
        self.no_money_text = None
        self.no_money_timer = 0

        self.screen = pygame.display.set_mode([self.width, self.height])
        self.life_font = pygame.font.SysFont("comicsans", 50)

        self.bg = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "bg.png")),
                                         (self.width, self.height))

        self.current_wave_enemies = waves[0]
        self.enemies_types = enemy_wave_types[0]

        self.playButton = button.PlayPauseButton(button_play_image, button_pause_image, (self.width * 0.04, self.height * 0.85))
        self.tower_menu = None  # to display menu on RMB on Tower

        self.new_towers_menu = menu.NewTowersMenu((self.width * 0.92, self.height * 0.68), tower_menu_image)
        self.win_or_lose = 0 # -1 lose, 0 running, 1 win

    def run(self):
        tick = 1
        moreEnemies = False
        mouse_dragging = False
        while self.running:
            self.draw()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    # self.path.append(pygame.mouse.get_pos()) # TODO delete
                    # pygame.draw.circle(self.screen, (255, 0, 0), pygame.mouse.get_pos(), 2)
                    # print(self.path)
                    pos = pygame.mouse.get_pos()

                    if self.playButton.clicked(pos):  # clicked on Play/Pause
                        self.paused = not self.paused
                        self.win_or_lose = 0  # reset

                    if event.button == pygame.BUTTON_RIGHT: # RMB deletes existing TowerMenu from everywhere
                        if self.tower_menu:
                            self.tower_menu = None

                    for tower in self.towers: # check if clicked on one of the towers
                        if tower.clicked(pos):
                            self.selected_tower = tower
                            if event.button == pygame.BUTTON_LEFT:
                                # Only allow dragging if tower is not placed
                                if not tower.placed:
                                    mouse_dragging = True

                            if event.button == pygame.BUTTON_RIGHT:
                                # not sure if this should be here at all, if shouldnt be handled by Tower.draw
                                if not self.tower_menu:
                                    self.tower_menu = menu.TowerMenu(pos, tower, tower_menu_image)

                    # handle tower menu
                    if self.tower_menu:
                        btn_clicked = self.tower_menu.item_clicked(pos)
                        if btn_clicked:
                            btn_clicked.action(self.selected_tower)
                            self.tower_menu = None #  remove menu after click

                     # handle new tower menu
                    if self.new_towers_menu:
                         new_tower = self.new_towers_menu.item_clicked(pos)
                         if new_tower and not self.placing_tower:
                             tower_instance = new_tower.action(self)
                             if self.money >= tower_instance.cost:
                                 self.placing_tower = tower_instance
                                 self.placing_tower.placed = False  # Mark as not placed yet
                                 self.money -= tower_instance.cost
                             else:
                                 # Show "No enough money" message
                                 self.no_money_text = self.life_font.render("No enough money", False, (255, 0, 0))
                                 self.no_money_timer = pygame.time.get_ticks()

                if event.type == pygame.MOUSEMOTION:
                    if mouse_dragging and self.paused: # move existing tower only if paused
                        pos = pygame.mouse.get_pos()
                        self.selected_tower.move(pos)
                    elif self.placing_tower: # Show placement preview
                        self.placing_tower.x, self.placing_tower.y = pygame.mouse.get_pos()

                if mouse_dragging and event.type == pygame.MOUSEBUTTONUP: # end dragging existing tower
                    self.selected_tower = None
                    mouse_dragging = False

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                    if self.placing_tower:
                        # Finalize tower placement
                        self.placing_tower.placed = True
                        self.towers.append(self.placing_tower)
                        self.placing_tower = None

            if not self.paused:
                if tick % self.spawn_x_ticks == 0: # spawn
                    if sum(self.current_wave_enemies) > 0:
                        moreEnemies = True
                        for i in range(len(self.current_wave_enemies)):
                            if self.current_wave_enemies[i] > 0:
                                enemy_type = self.enemies_types[i]
                                is_elite = enemy_type == 'elite'
                                self.enemies.append(Enemy(enemy_type, is_elite=is_elite))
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

                if self.enemies == [] and not moreEnemies:
                    # last enemy in the wave killed, stop game
                    self.paused = True
                    self.win_or_lose = 1  # TODO constant instead of number
                    self.wave_number = (self.wave_number + 1) % len(waves)
                    self.current_wave_enemies = list(waves[self.wave_number])
                    self.enemies_types = enemy_wave_types[self.wave_number]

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

        # Draw placement preview
        if self.placing_tower:
            # Create a transparent surface
            preview_surface = pygame.Surface((self.placing_tower.width, self.placing_tower.height), pygame.SRCALPHA)
            tower_image = pygame.image.load(self.placing_tower.tower_images[self.placing_tower.level - 1])
            tower_scaled = pygame.transform.scale(tower_image, (self.placing_tower.width, self.placing_tower.height))
            tower_scaled.set_alpha(64) # 25% opacity
            preview_surface.blit(tower_scaled, (0, 0))
            self.screen.blit(preview_surface, (self.placing_tower.x - self.placing_tower.width / 2, self.placing_tower.y - self.placing_tower.height / 2))

        # Draw "No enough money" message
        if self.no_money_text:
            elapsed_time = pygame.time.get_ticks() - self.no_money_timer
            if elapsed_time < 3000: # Show for 3 seconds
                alpha = max(0, 255 - (elapsed_time / 3000) * 255)
                text_surface = self.no_money_text.copy()
                text_surface.set_alpha(alpha)
                self.screen.blit(text_surface, (self.width / 2 - text_surface.get_width() / 2, self.height / 2))
            else:
                self.no_money_text = None

        if self.win_or_lose != 0:
            if self.win_or_lose == 1:
                self.screen.blit(win_image, ((self.width - win_image.get_width()) / 2, self.height * 0.5))
            else:
                self.screen.blit(fail_image, ((self.width - fail_image.get_width()) / 2, self.height * 0.5))

        pygame.display.flip()

game = Game()
game.run()