import pygame

import os

class Enemy(pygame.sprite.Sprite):
    '''
    Abstract class for enemy.
    Moves, draws enemy
    '''
    STEP = 5
    def __init__(self, name, is_elite=False):
        super(Enemy, self).__init__()
        self.name = name
        self.is_elite = is_elite
        
        # Base stats
        base_health = 20
        base_value = 20
        base_speed = 5
        
        # Elite enemies have 20x health, give 300 gold, but move slower
        if is_elite:
            self.max_health = base_health * 20
            self.value = 300
            self.speed = base_speed * 0.6  # 60% speed (slower)
        else:
            self.max_health = base_health
            self.value = base_value
            self.speed = base_speed
            
        self.current_health = self.max_health

        self.x = -100
        self.y = 228
        self.height = 64
        self.width = 64
        self.animation_step = 0
        self.path_position = 0  # initial path position
        self.path = [(5, 228), (174, 229), (253, 280), (555, 276), (616, 204), (666, 70), (788, 69), (871, 260),
                     (1020, 317), (1046, 440), (984, 501), (725, 516), (666, 559), (141, 552), (90, 475), (66, 383),
                     (3, 339), (-100, 339)]

        self.surface = pygame.Surface((self.width, self.height))
        self.images = self.prepare_images()
        self.moving_right = True


    def draw(self, screen):
        ''' Draws surface '''
        #self.surface.fill((50, 50, 50))
        url = self.images[self.animation_step]
        image = pygame.image.load(url)
        
        # Elite enemies are larger and tinted red
        if self.is_elite:
            image = pygame.transform.scale(image, (int(self.width * 1.5), int(self.height * 1.5)))
            # Create a red tint surface
            red_tint = pygame.Surface(image.get_size(), pygame.SRCALPHA)
            red_tint.fill((255, 100, 100, 80))
            image.blit(red_tint, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
            draw_width = int(self.width * 1.5)
            draw_height = int(self.height * 1.5)
        else:
            image = pygame.transform.scale(image, (self.width, self.height))
            draw_width = self.width
            draw_height = self.height
            
        if not self.moving_right:
            image = pygame.transform.flip(image, True, False)
        screen.blit(image, (self.x - draw_width / 2, self.y - draw_height / 2))

        # Health bar
        bar_width = draw_width + 20 if self.is_elite else self.width
        max_health_rect = pygame.Rect(self.x - bar_width / 2, self.y - draw_height / 2 - 10, bar_width, 6)
        pygame.draw.rect(screen, pygame.Color('red'), max_health_rect)

        current_health_width = bar_width * self.current_health / self.max_health
        current_health_rect = pygame.Rect(self.x - bar_width / 2, self.y - draw_height / 2 - 10, current_health_width, 6)
        pygame.draw.rect(screen, pygame.Color('green'), current_health_rect)
        
        # Elite indicator
        if self.is_elite:
            font = pygame.font.SysFont("comicsans", 16, bold=True)
            elite_text = font.render("ELITE", True, pygame.Color('gold'))
            screen.blit(elite_text, (self.x - elite_text.get_width() / 2, self.y - draw_height / 2 - 30))

    def move(self):
        ''' Calls move, triggered only if game is not paused'''
        if self.path_position < len(self.path):
            current_pos = pygame.math.Vector2(self.x, self.y)
            next_pos = self.path[self.path_position]
            next_pos_vector = pygame.math.Vector2(next_pos)
            if next_pos_vector.distance_to(current_pos) <= self.speed:
                self.path_position += 1
                if self.path_position < len(self.path): # returned out of picture
                    next_pos_vector = pygame.math.Vector2(self.path[self.path_position])
                    if next_pos_vector.x < current_pos.x:
                        self.moving_right = False

            direction = (next_pos_vector - current_pos).normalize()  # get normalized vector from current to next pos
            current_pos += self.speed * direction  # increment current position along the diretion vector

            self.x, self.y = current_pos

            self.animation_step = (self.animation_step + 1) % (len(self.images))  # animation 000 to 009

    def hit(self, damage):
        self.current_health -= damage

        return self.current_health <= 0

    def get_value(self):
        '''
        Return value of enemy, to increase money
        :return: int
        '''
        return self.value

    def prepare_images(self):
        images = []
        for i in range(10):
            images.append(os.path.join("game_assets", "enemies", self.name, "1_enemies_1_WALK_{:03d}.png".format(i)))
        return images
