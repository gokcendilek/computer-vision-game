"""
HighScoresScreen UI - Yüksek skorlar ekranı
"""
import pygame
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.font_cache import FontCache
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT
from game.managers.config_manager import config

class HighScoresScreen:
    def __init__(self, screen, high_score_manager):
        self.screen = screen
        self.high_score_manager = high_score_manager
        
    def draw(self):
        bg_rect = pygame.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        GraphicsHelper.draw_gradient_rect(self.screen, DARK_BLUE, BLACK, bg_rect, True)
        
        font_title = FontCache.get_font(72, bold=True)
        font_score = FontCache.get_font(32)
        font_info = FontCache.get_font(24)
        
        GraphicsHelper.draw_text_with_shadow(self.screen, "YÜKSEK SKORLAR", font_title, 
                                           GOLD, 
                                           (GAME_WIDTH // 2, 80),
                                           shadow_color=(0, 0, 0), shadow_offset=4, center=True)
        
        max_records = config.get('high_scores', 'max_records')
        scores = self.high_score_manager.scores[:max_records]
        
        if not scores:
            no_scores_card = pygame.Rect(GAME_WIDTH // 2 - 200, GAME_HEIGHT // 2 - 50, 400, 100)
            GraphicsHelper.draw_rounded_rect(self.screen, UI_CARD, no_scores_card, 
                                            radius=20, border=2, border_color=UI_BORDER)
            no_scores = font_score.render("Henüz skor yok!", True, UI_TEXT)
            no_scores_rect = no_scores.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2))
            self.screen.blit(no_scores, no_scores_rect)
        else:
            list_card = pygame.Rect(50, 140, GAME_WIDTH - 100, 400)
            GraphicsHelper.draw_rounded_rect(self.screen, UI_CARD, list_card, 
                                            radius=20, border=2, border_color=UI_BORDER)
            
            header_y = 160
            headers = ["Sıra", "Skor", "Seviye", "Tarih"]
            header_x_positions = [80, 200, 400, 550]
            font_header = FontCache.get_font(28, bold=True)
            for header, x_pos in zip(headers, header_x_positions):
                header_text = font_header.render(header, True, UI_ACCENT)
                self.screen.blit(header_text, (x_pos, header_y))
            
            pygame.draw.line(self.screen, UI_BORDER, (60, header_y + 30), 
                           (GAME_WIDTH - 60, header_y + 30), 2)
            
            start_y = 200
            spacing = 38
            
            for i, score_data in enumerate(scores, 1):
                row_y = start_y + i * spacing
                
                if i % 2 == 0:
                    row_rect = pygame.Rect(60, row_y - 15, GAME_WIDTH - 120, spacing - 5)
                    GraphicsHelper.draw_rounded_rect(self.screen, (25, 30, 45), row_rect, 
                                                    radius=8)
                
                rank_color = GOLD if i == 1 else (SILVER if i == 2 else (ORANGE if i == 3 else YELLOW))
                rank_text = font_score.render(f"{i}.", True, rank_color)
                self.screen.blit(rank_text, (80, row_y))
                
                if i <= 3:
                    medal_y = row_y - 2
                    medal_size = 8
                    if i == 1:
                        GraphicsHelper.draw_glow_circle(self.screen, GOLD, (65, medal_y), medal_size, 15)
                    elif i == 2:
                        GraphicsHelper.draw_glow_circle(self.screen, SILVER, (65, medal_y), medal_size, 15)
                    else:
                        GraphicsHelper.draw_glow_circle(self.screen, ORANGE, (65, medal_y), medal_size, 15)
                
                score_text = font_score.render(f"{score_data['score']:,}", True, WHITE)
                self.screen.blit(score_text, (200, row_y))
                
                level_badge_rect = pygame.Rect(380, row_y - 8, 60, 25)
                level_color = BRIGHT_GREEN if score_data['level'] >= 10 else (BRIGHT_CYAN if score_data['level'] >= 5 else UI_ACCENT)
                GraphicsHelper.draw_rounded_rect(self.screen, level_color, level_badge_rect, 
                                                radius=12, border=1, border_color=WHITE)
                level_text = font_info.render(f"Lv.{score_data['level']}", True, WHITE)
                level_text_rect = level_text.get_rect(center=level_badge_rect.center)
                self.screen.blit(level_text, level_text_rect)
                
                date_text = font_info.render(score_data['date'], True, (180, 180, 180))
                self.screen.blit(date_text, (550, row_y))
        
        instruction = font_info.render("ESC veya herhangi bir tuşa basarak geri dön", 
                                     True, (150, 150, 150))
        inst_rect = instruction.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT - 40))
        self.screen.blit(instruction, inst_rect)
    
    def handle_key(self, key):
        if key == pygame.K_ESCAPE or key:
            return 'back'
        return None
