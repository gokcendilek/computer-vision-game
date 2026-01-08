"""
SettingsMenu UI - Ayarlar menüsü
"""
import pygame
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.font_cache import FontCache
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT
from game.managers.config_manager import config

class SettingsMenu:
    def __init__(self, screen, sound_manager):
        self.screen = screen
        self.sound_manager = sound_manager
        self.selected = 0
        self.options = ['Ses Efektleri', 'Geri Dön']
        self.sound_enabled = sound_manager.sounds_enabled
        
    def draw(self):
        bg_rect = pygame.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        GraphicsHelper.draw_gradient_rect(self.screen, DARK_BLUE, BLACK, bg_rect, True)
        
        font_title = FontCache.get_font(72, bold=True)
        font_option = FontCache.get_font(42)
        font_info = FontCache.get_font(32)
        
        GraphicsHelper.draw_text_with_shadow(self.screen, "AYARLAR", font_title, 
                                           UI_ACCENT, 
                                           (GAME_WIDTH // 2, 100),
                                           shadow_color=(0, 0, 0), shadow_offset=4, center=True)
        
        card_rect = pygame.Rect(GAME_WIDTH // 2 - 350, 180, 700, 300)
        GraphicsHelper.draw_rounded_rect(self.screen, UI_CARD, card_rect, 
                                        radius=20, border=2, border_color=UI_BORDER)
        
        for i, option in enumerate(self.options):
            option_y = 220 + i * 100
            is_selected = (i == self.selected)
            
            if is_selected:
                highlight_rect = pygame.Rect(GAME_WIDTH // 2 - 320, option_y - 5, 640, 50)
                GraphicsHelper.draw_rounded_rect(self.screen, UI_HOVER, highlight_rect, 
                                                radius=10, border=2, border_color=UI_ACCENT)
            
            if is_selected:
                arrow_points = [
                    (GAME_WIDTH // 2 - 300, option_y + 15),
                    (GAME_WIDTH // 2 - 280, option_y + 5),
                    (GAME_WIDTH // 2 - 280, option_y + 25)
                ]
                pygame.draw.polygon(self.screen, BRIGHT_CYAN, arrow_points)
            
            text_color = BRIGHT_CYAN if is_selected else UI_TEXT
            text = font_option.render(option, True, text_color)
            text_rect = text.get_rect(left=GAME_WIDTH // 2 - 250, centery=option_y + 15)
            self.screen.blit(text, text_rect)
            
            if i == 0:
                status = "AÇIK" if self.sound_enabled else "KAPALI"
                status_color = BRIGHT_GREEN if self.sound_enabled else BRIGHT_RED
                
                switch_x = GAME_WIDTH // 2 + 200
                switch_y = option_y + 15
                switch_width = 60
                switch_height = 30
                switch_rect = pygame.Rect(switch_x - switch_width // 2, 
                                         switch_y - switch_height // 2,
                                         switch_width, switch_height)
                
                bg_color = BRIGHT_GREEN if self.sound_enabled else (80, 80, 80)
                GraphicsHelper.draw_rounded_rect(self.screen, bg_color, switch_rect, 
                                                radius=15, border=2, border_color=WHITE)
                
                button_x = switch_x + (switch_width // 2 - 10) if self.sound_enabled else switch_x - (switch_width // 2 - 10)
                pygame.draw.circle(self.screen, WHITE, (button_x, switch_y), 12)
                GraphicsHelper.draw_glow_circle(self.screen, status_color, 
                                              (button_x, switch_y), 12, 20)
                
                status_text = font_info.render(status, True, status_color)
                status_rect = status_text.get_rect(center=(switch_x, switch_y + 35))
                self.screen.blit(status_text, status_rect)
        
        instruction = font_info.render("← → Ok tuşları ile değiştir | ESC veya Geri Dön ile çık", 
                                     True, (150, 150, 150))
        inst_rect = instruction.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT - 50))
        self.screen.blit(instruction, inst_rect)
    
    def handle_key(self, key):
        if key == pygame.K_UP:
            self.selected = (self.selected - 1) % len(self.options)
        elif key == pygame.K_DOWN:
            self.selected = (self.selected + 1) % len(self.options)
        elif key == pygame.K_LEFT or key == pygame.K_RIGHT:
            if self.selected == 0:
                self.sound_enabled = not self.sound_enabled
                self.sound_manager.sounds_enabled = self.sound_enabled
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            if self.selected == 1:
                return 'back'
        elif key == pygame.K_ESCAPE:
            return 'back'
        return None
