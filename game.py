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
    [5, 0, 0, 0],
    [5, 0, 0, 0]
]

class Game:

    def __init__(self):
        self.width = 1200
        self.height = 700

        self.money = 5000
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
        self.notification_font = pygame.font.SysFont("comicsans", 40)

        self.bg = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "bg.png")),
                                         (self.width, self.height))

        self.current_wave_enemies = waves[0]
        self.enemies_types = ['tiny', 'tiny', 'tiny', 'tiny']

        self.playButton = button.PlayPauseButton(button_play_image, button_pause_image, (self.width * 0.04, self.height * 0.85))
        self.tower_menu = None  # to display menu on RMB on Tower

        self.new_towers_menu = menu.NewTowersMenu((self.width * 0.92, self.height * 0.68), tower_menu_image)
        self.win_or_lose = 0 # -1 lose, 0 running, 1 win
        
        self.pending_tower = None
        self.pending_tower_alpha = 64
        
        self.notification = None
        self.notification_timer = 0
        self.notification_duration = 90
        
        self.wave_started = False

    def run(self):
        tick = 1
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

                    if self.pending_tower and event.button == pygame.BUTTON_LEFT:
                        self.towers.append(self.pending_tower)
                        self.pending_tower = None
                    else:
                        for tower in self.towers: # check if clicked on one of the towers
                            if tower.clicked(pos):
                                self.selected_tower = tower
                                if event.button == pygame.BUTTON_LEFT:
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
                    if self.new_towers_menu and not self.pending_tower:
                         new_tower_button = self.new_towers_menu.item_clicked(pos)
                         if new_tower_button:
                             tower_class = new_tower_button.get_tower_class()
                             temp_tower = tower_class(self)
                             if self.money >= temp_tower.cost:
                                 self.money -= temp_tower.cost
                                 self.pending_tower = temp_tower
                                 self.pending_tower.x, self.pending_tower.y = pos
                             else:
                                 self.notification = "No enough money"
                                 self.notification_timer = self.notification_duration

                if event.type == pygame.MOUSEMOTION and mouse_dragging and self.paused: # move tower only if paused
                    pos = pygame.mouse.get_pos()
                    self.selected_tower.move(pos)
                
                if event.type == pygame.MOUSEMOTION and self.pending_tower:
                    pos = pygame.mouse.get_pos()
                    self.pending_tower.x, self.pending_tower.y = pos

                if mouse_dragging and event.type == pygame.MOUSEBUTTONUP: # end dragging
                    self.selected_tower = None
                    mouse_dragging = False

            if not self.paused:
                more_enemies = False
                if tick % self.spawn_x_ticks == 0: # spawn
                    if sum(self.current_wave_enemies) > 0:
                        more_enemies = True
                        self.wave_started = True
                        for i in range(len(self.current_wave_enemies)):
                            if self.current_wave_enemies[i] > 0:
                                if self.wave_number == 0:
                                    self.enemies.append(Enemy(self.enemies_types[i], is_elite=True))
                                else:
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

                if self.wave_started and self.enemies == [] and not more_enemies:
                    # last enemy in the wave killed, stop game
                    self.paused = True
                    self.win_or_lose = 1  # TODO constant instead of number
                    self.wave_number = (self.wave_number + 1) % len(waves)
                    self.current_wave_enemies = waves[self.wave_number]
                    self.wave_started = False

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
        
        if self.pending_tower:
            self.draw_pending_tower(self.screen)
        
        if self.notification_timer > 0:
            self.draw_notification(self.screen)
            self.notification_timer -= 1

        if self.win_or_lose != 0:
            if self.win_or_lose == 1:
                self.screen.blit(win_image, ((self.width - win_image.get_width()) / 2, self.height * 0.5))
            else:
                self.screen.blit(fail_image, ((self.width - fail_image.get_width()) / 2, self.height * 0.5))

        pygame.display.flip()
    
    def draw_pending_tower(self, screen):
        tower_image = pygame.image.load(self.pending_tower.tower_images[self.pending_tower.level - 1])
        tower_image = pygame.transform.scale(tower_image, (self.pending_tower.width, self.pending_tower.height))
        tower_image.set_alpha(self.pending_tower_alpha)
        screen.blit(tower_image, (self.pending_tower.x - self.pending_tower.width / 2, self.pending_tower.y - self.pending_tower.height / 2))
    
    def draw_notification(self, screen):
        alpha = int(255 * (self.notification_timer / self.notification_duration))
        text_surface = self.notification_font.render(self.notification, True, (255, 0, 0))
        text_surface.set_alpha(alpha)
        text_rect = text_surface.get_rect(center=(self.width / 2, self.height / 2))
        screen.blit(text_surface, text_rect)

game = Game()
game.run()