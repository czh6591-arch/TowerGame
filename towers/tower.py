import pygame
import os

class Tower(pygame.sprite.Sprite):
    def __init__(self, name, game_instance):
        pygame.sprite.Sprite.__init__(self)
        self.x = 450
        self.y = 150
        self.height = 96
        self.width = 96
        self.level = 1
        self.animation_step = 0
        self.shooting_right = False
        self.is_shooting = True
        self.name = name
        self.range = 250
        self.cost = 50
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 20
        self.rate_of_fire = 10
        self.damage = 1
        self.tower_images = []
        self.front_images = []
        self.back_images = []
        self.surface = pygame.Surface((self.width, self.height))
        self.game_instance = game_instance
        self.destroyed = False
        self.placed = True
        self.prepare_images()
        self.rect = None

    def draw(self, screen):
        tower_image = pygame.image.load(self.tower_images[self.level - 1])
        screen.blit(pygame.transform.scale(tower_image, (self.width, self.height)),
                    (self.x - self.width / 2, self.y - self.height / 2))
        self.rect = pygame.Rect(self.x - self.width / 2, self.y - self.height / 2, self.width, self.height)
        if self.is_shooting:
            archer_image = pygame.image.load(self.front_images[self.animation_step])
            if not self.shooting_right:
                archer_image = pygame.transform.flip(archer_image, True, False)
        else:
            archer_image = pygame.image.load(self.front_images[0])
        screen.blit(pygame.transform.scale(archer_image, (32, 32)),
                    (self.x - 32 / 2 - 12, self.y - 32 / 2 - 52))
        self.draw_range_circle(screen)
        self.animation_step = (self.animation_step + 1) % 5

    def draw_preview(self, screen):
        tower_image = pygame.image.load(self.tower_images[self.level - 1])
        tower_image = pygame.transform.scale(tower_image, (self.width, self.height))
        preview_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        preview_surface.fill((255, 255, 255, int(255 * 0.25)))
        tower_image.blit(preview_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(tower_image, (self.x - self.width / 2, self.y - self.height / 2))
        archer_image = pygame.image.load(self.front_images[0])
        archer_image = pygame.transform.scale(archer_image, (32, 32))
        archer_preview = pygame.Surface((32, 32), pygame.SRCALPHA)
        archer_preview.fill((255, 255, 255, int(255 * 0.25)))
        archer_image.blit(archer_preview, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(archer_image, (self.x - 32 / 2 - 12, self.y - 32 / 2 - 52))

    def distance_from(self, enemy):
        tower_position = pygame.Vector2(self.x, self.y)
        enemy_position = pygame.Vector2(enemy.x, enemy.y)
        return tower_position.distance_to(enemy_position)

    def attack(self, enemies):
        self.is_shooting = False
        if enemies:
            enemies.sort(key=self.distance_from)
            closest_enemy = enemies[0]
            enemy_position = pygame.Vector2(closest_enemy.x, closest_enemy.y)
            tower_position = pygame.Vector2(self.x, self.y)
            if tower_position.distance_to(enemy_position) <= self.range:
                closest_enemy.hit(self.damage)
                self.is_shooting = True

    def draw_range_circle(self, screen):
        surface = pygame.Surface((self.range*2, self.range*2), pygame.SRCALPHA, 32)
        pygame.draw.circle(surface, (128, 128, 128, 100), (self.range, self.range), self.range, 0)
        screen.blit(surface, (self.x - self.range, self.y - self.range))

    def move(self, pos):
        self.x = pos[0]
        self.y = pos[1]

    def menu(self):
        pass

    def sell(self):
        self.destroyed = True
        self.game_instance.money += self.sell_cost

    def upgrade(self):
        self.level += 1
        self.game_instance.money -= self.upgrade_cost

    def get_rect(self):
        return pygame.Rect(self.x - self.width / 2, self.y - self.height / 2, self.width, self.height)

    def clicked(self, pos):
        rect = self.get_rect()
        return rect.collidepoint(pos)

    def prepare_images(self):
        for i in range(3):
            self.tower_images.append(
                os.path.join("game_assets", "towers", self.name, "level_{}.png".format(i+1)))
        for i in range(6):
            self.front_images.append(
                os.path.join("game_assets", "towers", self.name, "front_{}.png".format(i)))
        for i in range(6):
            self.back_images.append(
                os.path.join("game_assets", "towers", self.name, "back_{}.png".format(i)))

class ArcherTower(Tower):
    def __init__(self, game_instance):
        super(ArcherTower, self).__init__('archer', game_instance)
        self.name = 'archer'
        self.range = 125
        self.cost = 30
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 10
        self.rate_of_fire = 8
        self.damage = 1

class ArcherLongTower(Tower):
    def __init__(self, game_instance):
        super(ArcherLongTower, self).__init__('archer_long', game_instance)
        self.name = 'archer_long'
        self.range = 250
        self.cost = 40
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 20
        self.rate_of_fire = 10
        self.damage = 2

class BoltTower(Tower):
    def __init__(self, game_instance):
        super(BoltTower, self).__init__('bolt', game_instance)
        self.name = 'bolt'
        self.range = 80
        self.cost = 60
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 30
        self.rate_of_fire = 6
        self.damage = 4
