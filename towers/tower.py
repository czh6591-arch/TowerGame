import pygame
import os

class Tower(pygame.sprite.Sprite):

    def __init__(self, name, game_instance):
        #super(Tower, self).__init__()
        pygame.sprite.Sprite.__init__(self)

        self.x = 450
        self.y = 150
        self.height = 96
        self.width = 96
        self.level = 1
        self.animation_step = 0

        self.shooting_right = False
        self.is_shooting = True

        # need to be overwritten in children
        self.name = name
        self.range = 250
        self.cost = 50
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 20
        self.rate_of_fire = 10 # every X tick can shoot
        self.damage = 1

        self.tower_images = []
        self.front_images = []
        self.back_images = []
        self.surface = pygame.Surface((self.width, self.height))

        self.game_instance = game_instance  #  to bump money
        self.destroyed = False

        self.prepare_images()

        self.rect = None

    def draw(self, screen, alpha=None):
            ''' Draws surface and calls move()'''

            tower_image = pygame.image.load(self.tower_images[self.level - 1])
            tower_surface = pygame.transform.scale(tower_image, (self.width, self.height))
            
            if alpha is not None:
                tower_surface = tower_surface.copy()
                tower_surface.set_alpha(alpha)
            
            screen.blit(tower_surface,
                        (self.x - self.width / 2, self.y - self.height / 2))
            self.rect = pygame.Rect(self.x - self.width / 2, self.y - self.height / 2, self.width, self.height) #  TODO REFACTORE

            if self.is_shooting:
                archer_image = pygame.image.load(self.front_images[self.animation_step])
                if not self.shooting_right:
                    archer_image = pygame.transform.flip(archer_image, True, False)
            else:
                archer_image = pygame.image.load(self.front_images[0])

            archer_surface = pygame.transform.scale(archer_image, (32, 32))
            if alpha is not None:
                archer_surface = archer_surface.copy()
                archer_surface.set_alpha(alpha)
            
            screen.blit(archer_surface,
                        (self.x - 32 / 2 - 12, self.y - 32 / 2 - 52 )) # magic numbers to position archer on top of tower

            self.draw_range_circle(screen, alpha)
            self.animation_step = (self.animation_step + 1) % 5

    def distance_from(self, enemy):
        ''' Sorting function to get distance from tower to enemy'''
        tower_position = pygame.Vector2(self.x, self.y)
        enemy_position = pygame.Vector2(enemy.x, enemy.y)

        return tower_position.distance_to(enemy_position)

    def attack(self, enemies):
        ''' Sorts all enemies according to distance
            Selects closest enemy and checks if is in range
            Sets self.is_shooting to True if in range
        '''
        self.is_shooting = False
        if enemies:
            enemies.sort(key=self.distance_from)

            closest_enemy = enemies[0]
            enemy_position = pygame.Vector2(closest_enemy.x, closest_enemy.y)
            tower_position = pygame.Vector2(self.x, self.y)
            if tower_position.distance_to(enemy_position) <= self.range:
                closest_enemy.hit(self.damage)
                self.is_shooting = True

    def draw_range_circle(self, screen, alpha=None):
        '''
        Draw range circle, mostly for debugging
        :param self:
        :param screen: Surface
        :return: None
        '''
        #pygame.draw.circle(screen, pygame.Color('red'), (self.x, self.y), self.range, 2)
        surface = pygame.Surface((self.range*2, self.range*2), pygame.SRCALPHA, 32)
        circle_alpha = 100 if alpha is None else int(100 * alpha / 255)
        pygame.draw.circle(surface, (128, 128, 128, circle_alpha), (self.range, self.range), self.range, 0)
        screen.blit(surface, (self.x - self.range, self.y - self.range))

    def move(self, pos):
        ''' Sets x,y as a center, not top left, get_rect() needed to get top left point'''
        self.x = pos[0]
        self.y = pos[1]

    def menu(self):
            pass

    #  TODO not liking injection of game_instance here
    # but if logic will be decided in game.py, extending/ adding new Towers will be pain
    # in this approach new Towers can be added easily, they will handle/update game_instance properties though
    # Tower in this approach needs to check feasibility of action (enough money etc)
    # throw error/exception if not possible - this errors/exceptions need to be handledd by parent ('game_instance')
    def sell(self):
        ''' Sells/destroys tower. Increase game money by a bit'''
        self.destroyed = True
        self.game_instance.money += self.sell_cost

    def upgrade(self):
        ''' Upgrades tower, eg. increases damaga, range, changes image
        '''
        self.level += 1
        self.game_instance.money -= self.upgrade_cost  #  TODO not liking injection of game_instance here

    def get_rect(self):
        ''' Get bounding rectangle for checking if clicked
            self.x, self.y is center, rect needs to be around it, no starting from it
        '''
        return pygame.Rect(self.x - self.width / 2, self.y - self.height / 2, self.width, self.height)

    def clicked(self, pos):
        ''' Check if mouse event on 'pos' was inside of Button area '''
        rect = self.get_rect()

        return rect.collidepoint(pos)

    def prepare_images(self):
            '''
            Prepare images and their animation:
                self.tower_images - multiple images by level
                self.front_images - animation of archer facing forward
                self.back_images - animation of archer facing backwards
            :param self:
            :return:
            '''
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
    ''' Subclass of Tower
        Basic archer tower, average range, cost and small damage
    '''
    def __init__(self, game_instance):
        super(ArcherTower, self).__init__('archer', game_instance)

        # need to be overwritten in children
        self.name = 'archer'
        self.range = 125
        self.cost = 100
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 10
        self.rate_of_fire = 8  # every X tick can shoot
        self.damage = 1


class ArcherLongTower(Tower):
    ''' Subclass of Tower
        Long range, higher damage, more expensive
    '''
    def __init__(self, game_instance):
        super(ArcherLongTower, self).__init__('archer_long', game_instance)

        # need to be overwritten in children
        self.name = 'archer_long'
        self.range = 250
        self.cost = 200
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 20
        self.rate_of_fire = 10  # every X tick can shoot
        self.damage = 2


class BoltTower(Tower):
    ''' Subclass of Tower
        Very short range, high rate of fire, high damage, expensive
    '''
    def __init__(self, game_instance):
        super(BoltTower, self).__init__('bolt', game_instance)

        # need to be overwritten in children
        self.name = 'bolt'
        self.range = 80
        self.cost = 300
        self.upgrade_cost = self.cost / 2
        self.sell_cost = 30
        self.rate_of_fire = 6  # every X tick can shoot
        self.damage = 4
