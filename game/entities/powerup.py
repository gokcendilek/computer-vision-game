"""
PowerUp entity - Güçlendirme nesneleri
"""
import pygame
import numpy as np
from game.managers.config_manager import config
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.game_constants import GAME_HEIGHT

class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.type = power_type  # 'rapid_fire', 'shield', 'multi_shot'
        self.width = config.get('powerups', 'width')
        self.height = config.get('powerups', 'height')
        self.speed = config.get('powerups', 'speed')
        self.rotation = 0
        
    def update(self):
        self.y += self.speed
        self.rotation += 5
        
    def draw(self, screen):
        center_x, center_y = int(self.x), int(self.y)
        shadow_offset = 2
        
        if self.type == 'shield':
            body_color = (100, 200, 255)
            bright_color = (150, 220, 255)
            wing_color = (200, 240, 255)
            
            GraphicsHelper.draw_glow_circle(screen, CYAN, (center_x, center_y), 
                                          self.width // 2 + 3, self.width + 5)
            
            pygame.draw.circle(screen, (20, 30, 40),
                             (center_x + shadow_offset, center_y + shadow_offset),
                             self.width // 2)
            
            head_size = 8
            head_y = center_y - self.height // 2 + 5
            pygame.draw.circle(screen, (255, 220, 200), (center_x, head_y), head_size)
            pygame.draw.circle(screen, (255, 200, 180), (center_x, head_y), head_size - 1, 1)
            
            pygame.draw.circle(screen, (255, 255, 200), (center_x, head_y - 2), head_size + 2, 2)
            
            pygame.draw.circle(screen, BLACK, (center_x - 2, head_y - 1), 1)
            pygame.draw.circle(screen, BLACK, (center_x + 2, head_y - 1), 1)
            
            pygame.draw.arc(screen, BLACK,
                          (center_x - 4, head_y, 8, 4),
                          0, 3.14, 1)
            
            body_rect = pygame.Rect(center_x - 6, head_y + head_size, 12, 10)
            pygame.draw.ellipse(screen, body_color, body_rect)
            
            wing_points_left = [
                (center_x - 8, head_y + 3),
                (center_x - 15, head_y + 8),
                (center_x - 12, head_y + 12),
                (center_x - 8, head_y + 10)
            ]
            pygame.draw.polygon(screen, wing_color, wing_points_left)
            pygame.draw.polygon(screen, bright_color, wing_points_left, 1)
            
            wing_points_right = [
                (center_x + 8, head_y + 3),
                (center_x + 15, head_y + 8),
                (center_x + 12, head_y + 12),
                (center_x + 8, head_y + 10)
            ]
            pygame.draw.polygon(screen, wing_color, wing_points_right)
            pygame.draw.polygon(screen, bright_color, wing_points_right, 1)
            
            shield_y = head_y + head_size + 5
            shield_points = [
                (center_x, shield_y - 6),
                (center_x - 5, shield_y),
                (center_x - 4, shield_y + 4),
                (center_x, shield_y + 6),
                (center_x + 4, shield_y + 4),
                (center_x + 5, shield_y)
            ]
            pygame.draw.polygon(screen, BRIGHT_CYAN, shield_points)
            pygame.draw.polygon(screen, CYAN, shield_points, 2)
            pygame.draw.line(screen, WHITE, (center_x, shield_y - 4), (center_x, shield_y + 4), 2)
            pygame.draw.line(screen, WHITE, (center_x - 3, shield_y), (center_x + 3, shield_y), 2)
            
        elif self.type == 'rapid_fire':
            body_color = (255, 220, 100)
            bright_color = (255, 240, 150)
            fire_color = (255, 150, 50)
            
            GraphicsHelper.draw_glow_circle(screen, YELLOW, (center_x, center_y), 
                                          self.width // 2 + 3, self.width + 5)
            
            pygame.draw.circle(screen, (30, 25, 0),
                             (center_x + shadow_offset, center_y + shadow_offset),
                             self.width // 2)
            
            head_size = 8
            head_y = center_y - self.height // 2 + 5
            pygame.draw.circle(screen, (255, 220, 200), (center_x, head_y), head_size)
            
            pygame.draw.circle(screen, fire_color, (center_x, head_y - 1), head_size + 1)
            
            pygame.draw.circle(screen, BLACK, (center_x - 2, head_y - 1), 1)
            pygame.draw.circle(screen, BLACK, (center_x + 2, head_y - 1), 1)
            
            body_rect = pygame.Rect(center_x - 6, head_y + head_size, 12, 10)
            pygame.draw.ellipse(screen, body_color, body_rect)
            
            wing_points_left = [
                (center_x - 8, head_y + 3),
                (center_x - 14, head_y + 8),
                (center_x - 11, head_y + 12),
                (center_x - 8, head_y + 10)
            ]
            pygame.draw.polygon(screen, bright_color, wing_points_left)
            
            wing_points_right = [
                (center_x + 8, head_y + 3),
                (center_x + 14, head_y + 8),
                (center_x + 11, head_y + 12),
                (center_x + 8, head_y + 10)
            ]
            pygame.draw.polygon(screen, bright_color, wing_points_right)
            
            fire_y = head_y + head_size + 8
            for fire_x in [center_x - 6, center_x + 6]:
                fire_points = [
                    (fire_x, fire_y),
                    (fire_x - 2, fire_y + 4),
                    (fire_x, fire_y + 3),
                    (fire_x + 2, fire_y + 4)
                ]
                pygame.draw.polygon(screen, fire_color, fire_points)
                pygame.draw.polygon(screen, ORANGE, fire_points, 1)
            
        elif self.type == 'multi_shot':
            body_color = (200, 100, 255)
            bright_color = (220, 150, 255)
            wing_color = (240, 200, 255)
            
            GraphicsHelper.draw_glow_circle(screen, PURPLE, (center_x, center_y), 
                                          self.width // 2 + 3, self.width + 5)
            
            pygame.draw.circle(screen, (30, 0, 30),
                             (center_x + shadow_offset, center_y + shadow_offset),
                             self.width // 2)
            
            head_size = 8
            head_y = center_y - self.height // 2 + 5
            pygame.draw.circle(screen, (255, 220, 200), (center_x, head_y), head_size)
            
            pygame.draw.circle(screen, bright_color, (center_x, head_y - 1), head_size + 1)
            
            pygame.draw.circle(screen, BLACK, (center_x - 2, head_y - 1), 1)
            pygame.draw.circle(screen, BLACK, (center_x + 2, head_y - 1), 1)
            
            body_rect = pygame.Rect(center_x - 6, head_y + head_size, 12, 10)
            pygame.draw.ellipse(screen, body_color, body_rect)
            
            wing_points_left = [
                (center_x - 8, head_y + 3),
                (center_x - 14, head_y + 8),
                (center_x - 11, head_y + 12),
                (center_x - 8, head_y + 10)
            ]
            pygame.draw.polygon(screen, wing_color, wing_points_left)
            
            wing_points_right = [
                (center_x + 8, head_y + 3),
                (center_x + 14, head_y + 8),
                (center_x + 11, head_y + 12),
                (center_x + 8, head_y + 10)
            ]
            pygame.draw.polygon(screen, wing_color, wing_points_right)
            
            arrow_y = head_y + head_size + 8
            for angle in [-20, 0, 20]:
                arrow_end_x = center_x + int(np.cos(np.radians(angle)) * 8)
                arrow_end_y = arrow_y - int(np.sin(np.radians(angle)) * 8)
                pygame.draw.line(screen, BRIGHT_PURPLE, (center_x, arrow_y), 
                               (arrow_end_x, arrow_end_y), 2)
                arrow_tip_points = [
                    (arrow_end_x, arrow_end_y),
                    (arrow_end_x - 2, arrow_end_y - 3),
                    (arrow_end_x + 2, arrow_end_y - 3)
                ]
                pygame.draw.polygon(screen, YELLOW, arrow_tip_points)
        
    def is_off_screen(self):
        return self.y > GAME_HEIGHT
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
