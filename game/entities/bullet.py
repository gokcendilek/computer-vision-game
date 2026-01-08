"""
Bullet entity - Mermi
"""
import pygame
import numpy as np
from game.managers.config_manager import config
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.game_constants import GAME_WIDTH

class Bullet:
    def __init__(self, x, y, angle=0):
        self.x = x
        self.y = y
        self.width = config.get('bullet', 'width')
        self.height = config.get('bullet', 'height')
        self.speed = config.get('bullet', 'speed')
        self.angle = angle
        
    def update(self):
        angle_rad = np.radians(self.angle)
        self.y -= self.speed * np.cos(angle_rad)
        self.x += self.speed * np.sin(angle_rad)
        
    def draw(self, screen):
        center_x, center_y = int(self.x), int(self.y)
        
        GraphicsHelper.draw_glow_circle(screen, YELLOW, (center_x, center_y), 
                                       self.width, self.width * 3)
        
        bullet_rect = pygame.Rect(center_x - self.width // 2, 
                                  center_y - self.height // 2,
                                  self.width, self.height)
        
        GraphicsHelper.draw_gradient_rect(screen, YELLOW, GOLD, bullet_rect, True)
        
        pygame.draw.circle(screen, WHITE, (center_x, center_y - self.height // 2 + 2), 2)
        
        tail_points = [
            (center_x - 2, center_y + self.height // 2),
            (center_x, center_y + self.height // 2 + 5),
            (center_x + 2, center_y + self.height // 2)
        ]
        pygame.draw.polygon(screen, ORANGE, tail_points)
        
    def is_off_screen(self):
        return self.y < 0 or self.x < 0 or self.x > GAME_WIDTH
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)