"""
Player entity - Oyuncu
"""
import pygame
import random
from game.managers.config_manager import config
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.game_constants import GAME_WIDTH, POWER_UP_DURATION

class Player:
    def __init__(self, x=None, y=None):
        self.x = x if x is not None else config.get('player', 'start_x')
        self.y = y if y is not None else config.get('player', 'start_y')
        self.width = config.get('player', 'width')
        self.height = config.get('player', 'height')
        self.speed = config.get('player', 'speed')
        self.shield = False
        self.shield_timer = 0
        self.rapid_fire = False
        self.rapid_fire_timer = 0
        self.multi_shot = False
        self.multi_shot_timer = 0
        
    def activate_power(self, power_type, duration=POWER_UP_DURATION):
        if power_type == 'shield':
            self.shield = True
            self.shield_timer = duration
        elif power_type == 'rapid_fire':
            self.rapid_fire = True
            self.rapid_fire_timer = duration
        elif power_type == 'multi_shot':
            self.multi_shot = True
            self.multi_shot_timer = duration
            
    def update_powers(self):
        if self.shield_timer > 0:
            self.shield_timer -= 1
            if self.shield_timer == 0:
                self.shield = False
        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer -= 1
            if self.rapid_fire_timer == 0:
                self.rapid_fire = False
        if self.multi_shot_timer > 0:
            self.multi_shot_timer -= 1
            if self.multi_shot_timer == 0:
                self.multi_shot = False
        
    def move_left(self):
        self.x = max(self.width // 2, self.x - self.speed)
        
    def move_right(self):
        self.x = min(GAME_WIDTH - self.width // 2, self.x + self.speed)
        
    def draw(self, screen):
        center_x, center_y = int(self.x), int(self.y)
        
        shadow_points = [
            (center_x + 2, center_y - self.height // 2 + 2),
            (center_x - self.width // 2 + 2, center_y + self.height // 2 + 2),
            (center_x + self.width // 2 + 2, center_y + self.height // 2 + 2)
        ]
        pygame.draw.polygon(screen, (20, 30, 50), shadow_points)
        
        main_points = [
            (center_x, center_y - self.height // 2),
            (center_x - self.width // 2, center_y + self.height // 2),
            (center_x + self.width // 2, center_y + self.height // 2)
        ]
        pygame.draw.polygon(screen, BRIGHT_BLUE, main_points)
        
        pygame.draw.polygon(screen, BLUE, [
            (center_x - self.width // 3, center_y),
            (center_x - self.width // 2, center_y + self.height // 2),
            (center_x - self.width // 4, center_y + self.height // 3)
        ])
        pygame.draw.polygon(screen, BLUE, [
            (center_x + self.width // 3, center_y),
            (center_x + self.width // 2, center_y + self.height // 2),
            (center_x + self.width // 4, center_y + self.height // 3)
        ])
        
        pygame.draw.circle(screen, CYAN, (center_x, center_y - self.height // 4), 8)
        pygame.draw.circle(screen, BRIGHT_CYAN, (center_x, center_y - self.height // 4), 5)
        
        if random.random() < 0.3:
            engine_points = [
                (center_x - 5, center_y + self.height // 2),
                (center_x + 5, center_y + self.height // 2),
                (center_x, center_y + self.height // 2 + 8)
            ]
            pygame.draw.polygon(screen, YELLOW, engine_points)
            GraphicsHelper.draw_glow_circle(screen, YELLOW, 
                                           (center_x, center_y + self.height // 2 + 4), 6, 12)
        
        if self.shield:
            shield_radius = self.width // 2 + 10
            for i in range(3):
                alpha = 1.0 - (i / 3)
                shield_color = tuple(int(c * alpha) for c in BRIGHT_CYAN)
                pygame.draw.circle(screen, shield_color, (center_x, center_y), 
                                 int(shield_radius + i * 3), 2)
            GraphicsHelper.draw_glow_circle(screen, CYAN, (center_x, center_y), 
                                          shield_radius, shield_radius * 2)
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)