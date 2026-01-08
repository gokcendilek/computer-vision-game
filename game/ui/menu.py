"""
Menu UI - Ana menü
"""
import pygame
import numpy as np
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.font_cache import FontCache
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.selected = 0
        self.options = ['Başla', 'Ayarlar', 'Yüksek Skorlar', 'Çıkış']
        self.animation_time = 0
        
    def draw(self):
        self.animation_time += 0.1
        
        bg_rect = pygame.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        GraphicsHelper.draw_gradient_rect(self.screen, DARK_BLUE, BLACK, bg_rect, True)
        
        font_title = FontCache.get_font(80, bold=True)
        title_text = "UÇAK OYUNU"
        
        title_y = 120
        GraphicsHelper.draw_text_with_shadow(self.screen, title_text, font_title, 
                                           UI_ACCENT, 
                                           (GAME_WIDTH // 2, title_y),
                                           shadow_color=(0, 0, 0), shadow_offset=4, center=True)
        
        underline_y = title_y + 60
        underline_width = 300 + int(20 * np.sin(self.animation_time))
        underline_rect = pygame.Rect(GAME_WIDTH // 2 - underline_width // 2, 
                                     underline_y, underline_width, 4)
        GraphicsHelper.draw_gradient_rect(self.screen, UI_ACCENT, CYAN, underline_rect, False)
        
        button_y_start = 250
        button_height = 60
        button_width = 300
        button_spacing = 80
        
        for i, option in enumerate(self.options):
            button_y = button_y_start + i * button_spacing
            button_x = GAME_WIDTH // 2 - button_width // 2
            button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            
            is_selected = (i == self.selected)
            
            if is_selected:
                scale = 1.05 + 0.02 * np.sin(self.animation_time * 2)
                button_rect.width = int(button_width * scale)
                button_rect.height = int(button_height * scale)
                button_rect.x = GAME_WIDTH // 2 - button_rect.width // 2
                button_rect.y = button_y_start + i * button_spacing - (button_rect.height - button_height) // 2
            
            button_color = UI_ACCENT if is_selected else UI_CARD
            border_color = BRIGHT_CYAN if is_selected else UI_BORDER
            border_width = 3 if is_selected else 2
            
            GraphicsHelper.draw_rounded_rect(self.screen, button_color, button_rect, 
                                            radius=15, border=border_width, border_color=border_color)
            
            if is_selected:
                glow_rect = pygame.Rect(button_rect.x - 5, button_rect.y - 5,
                                       button_rect.width + 10, button_rect.height + 10)
                GraphicsHelper.draw_rounded_rect(self.screen, UI_ACCENT, glow_rect, 
                                                radius=20, border=1, border_color=BRIGHT_CYAN)
            
            font_option = FontCache.get_font(42, bold=is_selected)
            text_color = WHITE if is_selected else UI_TEXT
            text_surface = font_option.render(option, True, text_color)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)
            
            if is_selected:
                arrow_size = 15
                arrow_points = [
                    (button_rect.left - 25, button_rect.centery),
                    (button_rect.left - 10, button_rect.centery - arrow_size // 2),
                    (button_rect.left - 10, button_rect.centery + arrow_size // 2)
                ]
                pygame.draw.polygon(self.screen, BRIGHT_CYAN, arrow_points)
                GraphicsHelper.draw_glow_circle(self.screen, BRIGHT_CYAN, 
                                               (button_rect.left - 17, button_rect.centery), 
                                               8, 15)
        
        font_info = FontCache.get_font(24)
        info_text = "↑ ↓ Ok tuşları ile gezin | Enter ile seç"
        info_surface = font_info.render(info_text, True, (150, 150, 150))
        info_rect = info_surface.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT - 30))
        self.screen.blit(info_surface, info_rect)
    
    def handle_key(self, key):
        if key == pygame.K_UP:
            self.selected = (self.selected - 1) % len(self.options)
        elif key == pygame.K_DOWN:
            self.selected = (self.selected + 1) % len(self.options)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            return self.selected
        return None
