import pygame
import os
import time

from enemy import Enemy, EliteEnemy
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

waves = [
    [0, 5, 0, 0],
    [5, 0, 0, 0]
]

class Game:

    def __init__(self):
        self.width = 1200
        self.height = 700

        self.money = 5000
        self.lives = 3
        self.wave_number = 0

        self.enemies = []

        self.towers = []

        self.running = True
        self.clock = pygame.time.Clock()

        self.paused = True

        self.selected_tower = None
        self.play_pause_rect = None
        
        self.spawn_x_ticks = 30

        self.screen = pygame.display.set_mode([self.width, self.height])
        self.life_font = pygame.font.SysFont("comicsans", 50)

        self.bg = pygame.transform.scale(pygame.image.load(os.path.join("game_assets", "bg.png")),
                                         (self.width, self.height))

        self.current_wave_enemies = waves[0]
        self.enemies_types = ['tiny', 'elite', 'tiny', 'tiny']

        self.playButton = button.PlayPauseButton(button_play_image, button_pause_image, (self.width * 0.04, self.height * 0.85))
        self.tower_menu = None

        self.new_towers_menu = menu.NewTowersMenu((self.width * 0.92, self.height * 0.68), tower_menu_image)
        self.win_or_lose = 0

        self.pending_tower = None
        self.no_money_msg = None
        self.no_money_start_time = 0

    def run(self):
        tick = 1
        more_enemies = False
        while self.running:
            self.draw()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()

                    if self.playButton.clicked(pos):
                        self.paused = not self.paused
                        self.win_or_lose = 0

                    if event.button == pygame.BUTTON_RIGHT:
                        if self.tower_menu:
                            self.tower_menu = None
                        if self.pending_tower:
                            self.refund_pending_tower()

                    if self.pending_tower and event.button == pygame.BUTTON_LEFT:
                        self.pending_tower.x = pos[0]
                        self.pending_tower.y = pos[1]
                        self.pending_tower.placed = True
                        self.towers.append(self.pending_tower)
                        self.pending_tower = None
                    else:
                        for tower in self.towers:
                            if tower.clicked(pos) and tower.placed:
                                self.selected_tower = tower
                                if event.button == pygame.BUTTON_RIGHT:
                                    if not self.tower_menu:
                                        self.tower_menu = menu.TowerMenu(pos, tower, tower_menu_image)

                        if self.tower_menu:
                            btn_clicked = self.tower_menu.item_clicked(pos)
                            if btn_clicked:
                                btn_clicked.action(self.selected_tower)
                                self.tower_menu = None

                        if self.new_towers_menu and not self.pending_tower:
                            new_tower_btn = self.new_towers_menu.item_clicked(pos)
                            if new_tower_btn:
                                new_tower = new_tower_btn.action(self)
                                if new_tower:
                                    new_tower.placed = False
                                    self.pending_tower = new_tower
                                else:
                                    self.show_no_money_message()

                if event.type == pygame.MOUSEMOTION and self.pending_tower:
                    self.pending_tower.x = event.pos[0]
                    self.pending_tower.y = event.pos[1]

            if not self.paused:
                if tick % self.spawn_x_ticks == 0:
                    if sum(self.current_wave_enemies) > 0:
                        more_enemies = True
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
                        more_enemies = False
                else:
                    more_enemies = sum(self.current_wave_enemies) > 0

                to_del = []
                for tower in self.towers:
                    if not tower.destroyed:
                        tower.attack(self.enemies)
                    else:
                        to_del.append(tower)
                self.towers = [tower for tower in self.towers if tower not in to_del]

                to_del = []
                for enemy in self.enemies:
                    if enemy.current_health <= 0:
                        to_del.append(enemy)
                        self.money += enemy.get_value()
                    elif enemy.x <= 0 and not enemy.moving_right:
                        to_del.append(enemy)
                        self.lives -= 1
                    else:
                        enemy.move()
                self.enemies = [enemy for enemy in self.enemies if enemy not in to_del]

                if self.enemies == [] and not more_enemies:
                    self.paused = True
                    self.win_or_lose = 1
                    self.wave_number = (self.wave_number + 1) % len(waves)
                    self.current_wave_enemies = waves[self.wave_number]

                if self.lives <= 0:
                    self.paused = True
                    self.win_or_lose = -1

                self.clock.tick(30)
                tick += 1

        pygame.quit()

    def show_no_money_message(self):
        self.no_money_msg = "No enough money"
        self.no_money_start_time = time.time()

    def refund_pending_tower(self):
        if self.pending_tower:
            if isinstance(self.pending_tower, tower.ArcherTower):
                self.money += button.AddArcherTowerButton.price
            elif isinstance(self.pending_tower, tower.ArcherLongTower):
                self.money += button.AddArcherLongTowerButton.price
            elif isinstance(self.pending_tower, tower.BoltTower):
                self.money += button.AddBoltTowerButton.price
            self.pending_tower = None

    def draw(self):
        self.screen.blit(self.bg, (0, 0))

        for enemy in self.enemies:
            enemy.draw(self.screen)

        for tower in self.towers:
            tower.draw(self.screen)

        if self.pending_tower:
            self.pending_tower.draw_preview(self.screen)

        self.screen.blit(star_image, (self.width * 0.9, self.height * 0.10))
        self.screen.blit(self.life_font.render(str(self.money), False, pygame.Color('red')), (self.width * 0.94, self.height * 0.11))
        self.screen.blit(heart_image, (self.width * 0.9, self.height * 0.18))
        self.screen.blit(self.life_font.render(str(self.lives), False, pygame.Color('red')), (self.width * 0.94, self.height * 0.18))

        self.playButton.set_paused(self.paused)
        self.playButton.draw(self.screen)

        if self.tower_menu:
            self.tower_menu.draw(self.screen)

        self.new_towers_menu.draw(self.screen)

        if self.win_or_lose != 0:
            if self.win_or_lose == 1:
                self.screen.blit(win_image, ((self.width - win_image.get_width()) / 2, self.height * 0.5))
            else:
                self.screen.blit(fail_image, ((self.width - fail_image.get_width()) / 2, self.height * 0.5))

        if self.no_money_msg:
            elapsed = time.time() - self.no_money_start_time
            if elapsed < 3.0:
                alpha = int(255 * (1 - elapsed / 3.0))
                msg_font = pygame.font.SysFont("comicsans", 40)
                msg_surface = msg_font.render(self.no_money_msg, True, pygame.Color('red'))
                msg_surface.set_alpha(alpha)
                self.screen.blit(msg_surface, (self.width / 2 - msg_surface.get_width() / 2, self.height / 2 - 100))
            else:
                self.no_money_msg = None

        pygame.display.flip()

game = Game()
game.run()