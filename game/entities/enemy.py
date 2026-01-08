"""
Enemy entity - Düşman
"""
import pygame
import numpy as np
from game.managers.config_manager import config
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT

class Enemy:
    def __init__(self, x, y, enemy_type='normal'):
        self.x = x
        self.y = y
        self.type = enemy_type
        
        enemy_config = config.get('enemies', enemy_type)
        if enemy_config:
            self.width = enemy_config.get('width', 40)
            self.height = enemy_config.get('height', 40)
            self.speed = enemy_config.get('speed', 3)
            self.health = enemy_config.get('health', 1)
            self.score_value = enemy_config.get('score', 10)
            
            if enemy_type == 'zigzag':
                self.direction = 1
                self.zigzag_speed = enemy_config.get('zigzag_speed', 2)
        else:
            self.width = 40
            self.height = 40
            self.speed = 3
            self.health = 1
            self.score_value = 10
            
        self.max_health = self.health
        self.original_x = x
        
    def update(self):
        if self.type == 'zigzag':
            self.y += self.speed
            self.x += self.zigzag_speed * self.direction
            if self.x <= 40 or self.x >= GAME_WIDTH - 40:
                self.direction *= -1
        elif self.type == 'kamikaze':
            self.y += self.speed
        else:
            self.y += self.speed
        
    def draw(self, screen):
        center_x, center_y = int(self.x), int(self.y)
        shadow_offset = 3
        
        if self.type == 'normal':
            pygame.draw.ellipse(screen, (20, 30, 10), 
                              (center_x - self.width // 2 + shadow_offset, 
                               center_y - self.height // 2 + shadow_offset,
                               self.width, self.height))
            
            body_color = (100, 200, 100)
            pygame.draw.ellipse(screen, body_color,
                              (center_x - self.width // 2, center_y - self.height // 2,
                               self.width, self.height))
            
            pygame.draw.ellipse(screen, (80, 180, 80),
                              (center_x - self.width // 2 + 3, center_y - self.height // 2 + 3,
                               self.width - 6, self.height - 6), 2)
            
            eye_size = 8
            left_eye_x = center_x - 8
            right_eye_x = center_x + 8
            eye_y = center_y - 8
            
            pygame.draw.circle(screen, WHITE, (left_eye_x, eye_y), eye_size)
            pygame.draw.circle(screen, WHITE, (right_eye_x, eye_y), eye_size)
            pygame.draw.circle(screen, BLACK, (left_eye_x, eye_y), eye_size - 3)
            pygame.draw.circle(screen, BLACK, (right_eye_x, eye_y), eye_size - 3)
            pygame.draw.circle(screen, WHITE, (left_eye_x - 2, eye_y - 2), 2)
            pygame.draw.circle(screen, WHITE, (right_eye_x - 2, eye_y - 2), 2)
            
            pygame.draw.line(screen, body_color, (left_eye_x - 3, eye_y - 5), 
                           (left_eye_x - 5, eye_y - 12), 2)
            pygame.draw.line(screen, body_color, (right_eye_x + 3, eye_y - 5), 
                           (right_eye_x + 5, eye_y - 12), 2)
            pygame.draw.circle(screen, (255, 200, 100), (left_eye_x - 5, eye_y - 12), 2)
            pygame.draw.circle(screen, (255, 200, 100), (right_eye_x + 5, eye_y - 12), 2)
            
            leg_length = 6
            for i, leg_x_offset in enumerate([-12, -6, 0, 0, 6, 12]):
                leg_x = center_x + leg_x_offset
                leg_y_start = center_y + self.height // 2 - 3
                leg_y_end = leg_y_start + leg_length
                pygame.draw.line(screen, body_color, (leg_x, leg_y_start), 
                               (leg_x, leg_y_end), 2)
                pygame.draw.circle(screen, (80, 150, 80), (leg_x, leg_y_end), 2)
            
        elif self.type == 'fast':
            body_color = (255, 150, 50)
            bright_body = (255, 200, 100)
            
            for i in range(3):
                line_x = center_x - self.width // 2 - 5 - i * 3
                pygame.draw.line(screen, (255, 200, 100, 100 - i * 30), 
                               (line_x, center_y - 5), (line_x, center_y + 5), 2)
            
            pygame.draw.ellipse(screen, (30, 20, 0),
                              (center_x - self.width // 2 + shadow_offset,
                               center_y - self.height // 2 + shadow_offset,
                               self.width, self.height))
            
            pygame.draw.ellipse(screen, body_color,
                              (center_x - self.width // 2, center_y - self.height // 2,
                               self.width, self.height))
            
            pygame.draw.ellipse(screen, bright_body,
                              (center_x - self.width // 2 + 2, center_y - self.height // 2 + 2,
                               self.width - 4, self.height - 4), 2)
            
            eye_size = 6
            eye_y = center_y - 6
            pygame.draw.circle(screen, WHITE, (center_x - 6, eye_y), eye_size)
            pygame.draw.circle(screen, WHITE, (center_x + 6, eye_y), eye_size)
            pygame.draw.circle(screen, BLACK, (center_x - 6, eye_y), eye_size - 2)
            pygame.draw.circle(screen, BLACK, (center_x + 6, eye_y), eye_size - 2)
            
            for i, leg_x_offset in enumerate([-14, -10, -6, -2, 2, 6, 10, 14]):
                leg_x = center_x + leg_x_offset
                leg_y_start = center_y + self.height // 2 - 2
                leg_y_end = leg_y_start + 8
                angle = -15 if i < 4 else 15
                end_x = leg_x + int(np.sin(np.radians(angle)) * 8)
                pygame.draw.line(screen, body_color, (leg_x, leg_y_start), 
                               (end_x, leg_y_end), 2)
                pygame.draw.circle(screen, bright_body, (end_x, leg_y_end), 2)
            
        elif self.type == 'boss':
            body_color = (150, 0, 200)
            bright_body = (200, 50, 255)
            light_body = (255, 100, 255)
            
            GraphicsHelper.draw_glow_circle(screen, PURPLE, (center_x, center_y), 
                                          self.width // 2 + 8, self.width + 12)
            
            pygame.draw.ellipse(screen, (30, 0, 30),
                              (center_x - self.width // 2 + shadow_offset,
                               center_y - self.height // 2 + shadow_offset,
                               self.width, self.height))
            
            pygame.draw.ellipse(screen, body_color,
                              (center_x - self.width // 2, center_y - self.height // 2,
                               self.width, self.height))
            
            for i in range(3):
                y_offset = -self.height // 3 + i * (self.height // 3)
                pygame.draw.ellipse(screen, bright_body,
                                  (center_x - self.width // 2 + 5, center_y + y_offset - 3,
                                   self.width - 10, 6), 2)
            
            eye_size = 7
            eye_positions = [
                (center_x - 15, center_y - 12),
                (center_x, center_y - 15),
                (center_x + 15, center_y - 12),
                (center_x - 12, center_y + 5),
                (center_x + 12, center_y + 5)
            ]
            
            for eye_x, eye_y in eye_positions:
                pygame.draw.circle(screen, WHITE, (eye_x, eye_y), eye_size)
                pygame.draw.circle(screen, RED, (eye_x, eye_y), eye_size - 2)
                pygame.draw.circle(screen, BLACK, (eye_x, eye_y), eye_size - 4)
                pygame.draw.circle(screen, WHITE, (eye_x - 2, eye_y - 2), 2)
            
            mouth_y = center_y + 15
            pygame.draw.arc(screen, RED,
                          (center_x - 20, mouth_y - 8, 40, 16),
                          0, 3.14, 4)
            for tooth_x in [center_x - 12, center_x - 4, center_x + 4, center_x + 12]:
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, mouth_y + 8),
                    (tooth_x - 2, mouth_y + 12),
                    (tooth_x + 2, mouth_y + 12)
                ])
            
            pygame.draw.polygon(screen, bright_body, [
                (center_x - 10, center_y - self.height // 2),
                (center_x - 15, center_y - self.height // 2 - 10),
                (center_x - 8, center_y - self.height // 2 - 5)
            ])
            pygame.draw.polygon(screen, bright_body, [
                (center_x + 10, center_y - self.height // 2),
                (center_x + 15, center_y - self.height // 2 - 10),
                (center_x + 8, center_y - self.height // 2 - 5)
            ])
            
            pygame.draw.line(screen, body_color, (center_x - self.width // 2, center_y),
                           (center_x - self.width // 2 - 8, center_y + 8), 4)
            pygame.draw.circle(screen, bright_body, (center_x - self.width // 2 - 8, center_y + 8), 4)
            pygame.draw.line(screen, body_color, (center_x + self.width // 2, center_y),
                           (center_x + self.width // 2 + 8, center_y + 8), 4)
            pygame.draw.circle(screen, bright_body, (center_x + self.width // 2 + 8, center_y + 8), 4)
            
        elif self.type == 'zigzag':
            body_color = (255, 200, 0)
            bright_body = (255, 220, 50)
            
            pygame.draw.ellipse(screen, (30, 25, 0),
                              (center_x - self.width // 2 + shadow_offset,
                               center_y - self.height // 2 + shadow_offset,
                               self.width, self.height))
            
            pygame.draw.ellipse(screen, body_color,
                              (center_x - self.width // 2, center_y - self.height // 2,
                               self.width, self.height))
            
            for i in range(3):
                scale_x = self.width // 2 - 3 - i * 2
                scale_y = self.height // 2 - 3 - i * 2
                pygame.draw.ellipse(screen, bright_body,
                                  (center_x - scale_x, center_y - scale_y,
                                   2 * scale_x, 2 * scale_y), 2)
            
            head_size = 12
            pygame.draw.circle(screen, body_color, (center_x, center_y - self.height // 2 + 5), head_size)
            pygame.draw.circle(screen, bright_body, (center_x, center_y - self.height // 2 + 5), head_size - 2, 2)
            
            eye_size = 4
            pygame.draw.circle(screen, WHITE, (center_x - 4, center_y - self.height // 2 + 3), eye_size)
            pygame.draw.circle(screen, WHITE, (center_x + 4, center_y - self.height // 2 + 3), eye_size)
            pygame.draw.circle(screen, BLACK, (center_x - 4, center_y - self.height // 2 + 3), eye_size - 1)
            pygame.draw.circle(screen, BLACK, (center_x + 4, center_y - self.height // 2 + 3), eye_size - 1)
            
            tongue_y = center_y - self.height // 2 + 12
            pygame.draw.line(screen, RED, (center_x, tongue_y), (center_x - 3, tongue_y + 4), 2)
            pygame.draw.line(screen, RED, (center_x, tongue_y), (center_x + 3, tongue_y + 4), 2)
            
            tail_x = center_x
            tail_y = center_y + self.height // 2 - 5
            for i in range(3):
                angle = i * 60
                tail_end_x = tail_x + int(np.cos(np.radians(angle)) * 6)
                tail_end_y = tail_y + int(np.sin(np.radians(angle)) * 6)
                pygame.draw.line(screen, bright_body, (tail_x, tail_y), 
                               (tail_end_x, tail_end_y), 2)
            
        elif self.type == 'kamikaze':
            body_color = (255, 50, 50)
            bright_body = (255, 100, 100)
            
            GraphicsHelper.draw_glow_circle(screen, RED, (center_x, center_y), 
                                          self.width // 2 + 6, self.width + 10)
            
            pygame.draw.circle(screen, (40, 0, 0),
                             (center_x + shadow_offset, center_y + shadow_offset),
                             self.width // 2)
            
            pygame.draw.circle(screen, body_color, (center_x, center_y), self.width // 2)
            
            pygame.draw.circle(screen, bright_body, (center_x, center_y), self.width // 2 - 3, 2)
            pygame.draw.circle(screen, (255, 150, 150), (center_x, center_y), self.width // 2 - 6)
            
            eye_size = 7
            pygame.draw.circle(screen, WHITE, (center_x - 8, center_y - 5), eye_size)
            pygame.draw.circle(screen, WHITE, (center_x + 8, center_y - 5), eye_size)
            pygame.draw.circle(screen, BLACK, (center_x - 8, center_y - 5), eye_size - 1)
            pygame.draw.circle(screen, BLACK, (center_x + 8, center_y - 5), eye_size - 1)
            pygame.draw.line(screen, BLACK, (center_x - 12, center_y - 10), 
                           (center_x - 5, center_y - 8), 2)
            pygame.draw.line(screen, BLACK, (center_x + 12, center_y - 10), 
                           (center_x + 5, center_y - 8), 2)
            
            mouth_y = center_y + 8
            pygame.draw.arc(screen, BLACK,
                          (center_x - 12, mouth_y - 6, 24, 12),
                          0, 3.14, 3)
            for tooth_x in [center_x - 8, center_x, center_x + 8]:
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, mouth_y + 6),
                    (tooth_x - 2, mouth_y + 10),
                    (tooth_x + 2, mouth_y + 10)
                ])
            
            for angle in [0, 45, 90, 135, 180, 225, 270, 315]:
                start_x = center_x + int(np.cos(np.radians(angle)) * (self.width // 2 - 2))
                start_y = center_y + int(np.sin(np.radians(angle)) * (self.width // 2 - 2))
                end_x = center_x + int(np.cos(np.radians(angle)) * (self.width // 2 + 6))
                end_y = center_y + int(np.sin(np.radians(angle)) * (self.width // 2 + 6))
                pygame.draw.line(screen, YELLOW, (start_x, start_y), (end_x, end_y), 2)
        
        if self.max_health > 1:
            bar_width = self.width + 10
            bar_height = 6
            bar_x = center_x - bar_width // 2
            bar_y = center_y - self.height // 2 - 15
            
            pygame.draw.rect(screen, (50, 20, 20), 
                           (bar_x, bar_y, bar_width, bar_height))
            
            health_ratio = self.health / self.max_health
            health_width = int(bar_width * health_ratio)
            if health_width > 0:
                health_color = GREEN if health_ratio > 0.5 else (ORANGE if health_ratio > 0.25 else RED)
                pygame.draw.rect(screen, health_color, 
                               (bar_x, bar_y, health_width, bar_height))
                GraphicsHelper.draw_gradient_rect(screen, health_color, BRIGHT_GREEN,
                                                pygame.Rect(bar_x, bar_y, health_width, bar_height), True)
            
            pygame.draw.rect(screen, WHITE, 
                           (bar_x, bar_y, bar_width, bar_height), 1)
        
    def is_off_screen(self):
        return self.y > GAME_HEIGHT
        
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                          self.width, self.height)
    
    def take_damage(self):
        self.health -= 1
        return self.health <= 0