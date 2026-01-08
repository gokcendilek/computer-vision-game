"""
Game class - Ana oyun mantığı
"""
import pygame
import cv2
import numpy as np
import random
import mediapipe as mp
from game.managers.config_manager import config
from game.managers.asset_manager import AssetManager
from game.managers.sound_manager import SoundManager
from game.managers.high_score_manager import HighScoreManager
from game.entities.player import Player
from game.entities.bullet import Bullet
from game.entities.enemy import Enemy
from game.entities.powerup import PowerUp
from game.systems.particle_system import ParticleSystem
from game.systems.gesture_smoother import GestureSmoother
from game.ui.menu import Menu
from game.ui.settings_menu import SettingsMenu
from game.ui.high_scores_screen import HighScoresScreen
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.font_cache import FontCache
from game.utils.game_constants import (
    GAME_WIDTH, GAME_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
    CAMERA_WIDTH, CAMERA_HEIGHT, FPS,
    POWER_UP_DURATION, POWER_UP_SPAWN_INTERVAL,
    BASE_ENEMY_SPAWN_RATE, MIN_ENEMY_SPAWN_RATE, LEVEL_SCORE_INCREMENT
)
from game.utils.logger import logger

mp_hands = mp.solutions.hands

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("El Hareketi ile Uçak Oyunu - Profesyonel")
        self.clock = pygame.time.Clock()
        
        self.asset_manager = AssetManager()
        self.sound_manager = SoundManager(self.asset_manager)
        self.high_score_manager = HighScoreManager()
        self.menu = Menu(self.screen)
        self.settings_menu = SettingsMenu(self.screen, self.sound_manager)
        self.high_scores_screen = HighScoresScreen(self.screen, self.high_score_manager)
        self.state = GameState.MENU
        self.camera_surface = None
        self.reset_game()
        
    def reset_game(self):
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.powerups = []
        self.particle_system = ParticleSystem()
        self.score = 0
        self.level = 1
        self.enemy_spawn_timer = 0
        self.bullet_timer = 0
        self.powerup_timer = 0
        self.game_over = False
        self.paused = False
        
        if hasattr(self, 'gesture_smoother'):
            self.gesture_smoother.reset()
        else:
            smoothing_alpha = config.get('gesture_smoothing', 'alpha', default=0.85)
            min_threshold = config.get('gesture_smoothing', 'min_movement_threshold', default=2)
            self.gesture_smoother = GestureSmoother(alpha=smoothing_alpha, min_movement_threshold=min_threshold)
        
    def handle_hand_gesture(self, hand_landmarks, frame_width):
        """MediaPipe el landmark'larını işler ve oyuncu pozisyonunu günceller
        
        MediaPipe'dan gelen ham pozisyon verileri smoothing filtresinden geçirilir
        ve daha akıcı bir kontrol deneyimi sağlanır. Hızlı hareketler için
        dinamik threshold kullanılır.
        
        Args:
            hand_landmarks: MediaPipe HandLandmarks objesi
            frame_width: Kamera frame genişliği (piksel)
        """
        if hand_landmarks is None:
            return
            
        index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
        normalized_x = index_tip.x
        smoothed_x, _ = self.gesture_smoother.update(normalized_x, index_tip.y)
        target_x = smoothed_x * GAME_WIDTH
        
        base_threshold = config.get('gesture_smoothing', 'min_movement_threshold', default=2)
        distance = abs(target_x - self.player.x)
        
        if distance > base_threshold:
            if target_x < self.player.x:
                self.player.move_left()
            elif target_x > self.player.x:
                self.player.move_right()
    
    def spawn_enemy(self):
        import random
        rand = random.random()
        cumulative = 0.0
        enemy_type = 'normal'
        
        for etype in ['boss', 'fast', 'zigzag', 'kamikaze', 'normal']:
            enemy_config = config.get('enemies', etype)
            if enemy_config:
                spawn_chance = enemy_config.get('spawn_chance', 0.0)
                cumulative += spawn_chance
                if rand < cumulative:
                    enemy_type = etype
                    break
            
        x = random.randint(40, GAME_WIDTH - 40)
        self.enemies.append(Enemy(x, -40, enemy_type))
    
    def spawn_powerup(self):
        import random
        power_types = config.get('powerups', 'types')
        x = random.randint(40, GAME_WIDTH - 40)
        power_type = random.choice(power_types)
        self.powerups.append(PowerUp(x, -40, power_type))
    
    def update(self):
        if self.game_over or self.paused:
            return
            
        self.player.update_powers()
        
        self.bullet_timer += 1
        if self.player.rapid_fire:
            fire_rate = config.get('bullet', 'rapid_fire_rate')
        else:
            fire_rate = config.get('bullet', 'normal_fire_rate')
        if self.bullet_timer >= fire_rate:
            if self.player.multi_shot:
                self.bullets.append(Bullet(self.player.x, self.player.y - 30, -15))
                self.bullets.append(Bullet(self.player.x, self.player.y - 30, 0))
                self.bullets.append(Bullet(self.player.x, self.player.y - 30, 15))
            else:
                self.bullets.append(Bullet(self.player.x, self.player.y - 30))
            self.sound_manager.play_shoot()
            self.bullet_timer = 0
        
        self.enemy_spawn_timer += 1
        spawn_rate = max(MIN_ENEMY_SPAWN_RATE, BASE_ENEMY_SPAWN_RATE - self.level * 5)
        if self.enemy_spawn_timer >= spawn_rate:
            self.spawn_enemy()
            self.enemy_spawn_timer = 0
        
        self.powerup_timer += 1
        if self.powerup_timer >= POWER_UP_SPAWN_INTERVAL:
            self.spawn_powerup()
            self.powerup_timer = 0
        
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
        
        for enemy in self.enemies[:]:
            if enemy.type == 'kamikaze':
                if enemy.x < self.player.x:
                    enemy.x += 1
                elif enemy.x > self.player.x:
                    enemy.x -= 1
            enemy.update()
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
        
        for powerup in self.powerups[:]:
            powerup.update()
            if powerup.is_off_screen():
                self.powerups.remove(powerup)
            elif self.player.get_rect().colliderect(powerup.get_rect()):
                self.player.activate_power(powerup.type)
                self.powerups.remove(powerup)
                self.particle_system.add_explosion(powerup.x, powerup.y, GREEN)
                self.sound_manager.play_powerup()
        
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    self.bullets.remove(bullet)
                    if enemy.take_damage():
                        self.enemies.remove(enemy)
                        self.score += enemy.score_value
                        self.particle_system.add_explosion(enemy.x, enemy.y, RED)
                        self.sound_manager.play_explosion()
                    break
        
        for enemy in self.enemies[:]:
            if self.player.get_rect().colliderect(enemy.get_rect()):
                if self.player.shield:
                    self.enemies.remove(enemy)
                    self.particle_system.add_explosion(enemy.x, enemy.y, CYAN, 20)
                    self.player.shield = False
                    self.player.shield_timer = 0
                else:
                    self.game_over = True
                    self.state = GameState.GAME_OVER
                    if self.score > self.high_score_manager.get_high_score():
                        self.high_score_manager.add_score(self.score, self.level)
                    break
        
        self.particle_system.update()
        
        new_level = (self.score // LEVEL_SCORE_INCREMENT) + 1
        if new_level > self.level:
            self.level = new_level
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.state == GameState.MENU:
            game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
            game_surface.fill(BLACK)
            self.menu.screen = game_surface
            self.menu.draw()
            self.screen.blit(game_surface, (0, 0))
            
            pygame.draw.line(self.screen, WHITE, (GAME_WIDTH, 0), (GAME_WIDTH, SCREEN_HEIGHT), 2)
            
            if self.camera_surface is not None:
                camera_y = (SCREEN_HEIGHT - CAMERA_HEIGHT) // 2
                self.screen.blit(self.camera_surface, (GAME_WIDTH, camera_y))
                font = FontCache.get_font(30)
                camera_title = font.render("Kamera Görüntüsü", True, WHITE)
                self.screen.blit(camera_title, (GAME_WIDTH + 10, 10))
            
            pygame.display.flip()
            return
        
        if self.state == GameState.SETTINGS:
            game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
            game_surface.fill(BLACK)
            self.settings_menu.screen = game_surface
            self.settings_menu.draw()
            self.screen.blit(game_surface, (0, 0))
            
            pygame.draw.line(self.screen, WHITE, (GAME_WIDTH, 0), (GAME_WIDTH, SCREEN_HEIGHT), 2)
            
            if self.camera_surface is not None:
                camera_y = (SCREEN_HEIGHT - CAMERA_HEIGHT) // 2
                self.screen.blit(self.camera_surface, (GAME_WIDTH, camera_y))
                font = FontCache.get_font(30)
                camera_title = font.render("Kamera Görüntüsü", True, WHITE)
                self.screen.blit(camera_title, (GAME_WIDTH + 10, 10))
            
            pygame.display.flip()
            return
        
        if self.state == GameState.HIGH_SCORES:
            game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
            game_surface.fill(BLACK)
            self.high_scores_screen.screen = game_surface
            self.high_scores_screen.draw()
            self.screen.blit(game_surface, (0, 0))
            
            pygame.draw.line(self.screen, WHITE, (GAME_WIDTH, 0), (GAME_WIDTH, SCREEN_HEIGHT), 2)
            
            if self.camera_surface is not None:
                camera_y = (SCREEN_HEIGHT - CAMERA_HEIGHT) // 2
                self.screen.blit(self.camera_surface, (GAME_WIDTH, camera_y))
                font = FontCache.get_font(30)
                camera_title = font.render("Kamera Görüntüsü", True, WHITE)
                self.screen.blit(camera_title, (GAME_WIDTH + 10, 10))
            
            pygame.display.flip()
            return
        
        game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
        bg_rect = pygame.Rect(0, 0, GAME_WIDTH, GAME_HEIGHT)
        GraphicsHelper.draw_gradient_rect(game_surface, DARK_BLUE, BLACK, bg_rect, True)
        
        if self.state == GameState.PLAYING and not self.game_over:
            self.player.draw(game_surface)
            
            for bullet in self.bullets:
                bullet.draw(game_surface)
                
            for enemy in self.enemies:
                enemy.draw(game_surface)
                
            for powerup in self.powerups:
                powerup.draw(game_surface)
                
            self.particle_system.draw(game_surface)
        elif self.state == GameState.GAME_OVER or self.game_over:
            overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            game_surface.blit(overlay, (0, 0))
            
            main_card = pygame.Rect(GAME_WIDTH // 2 - 300, GAME_HEIGHT // 2 - 200, 600, 400)
            GraphicsHelper.draw_rounded_rect(game_surface, UI_CARD, main_card, 
                                            radius=25, border=3, border_color=RED)
            
            font_gameover = FontCache.get_font(80, bold=True)
            GraphicsHelper.draw_text_with_shadow(game_surface, "GAME OVER", font_gameover, 
                                                 BRIGHT_RED, 
                                                 (GAME_WIDTH // 2, GAME_HEIGHT // 2 - 150),
                                                 shadow_color=(0, 0, 0), shadow_offset=5, center=True)
            
            score_card = pygame.Rect(GAME_WIDTH // 2 - 250, GAME_HEIGHT // 2 - 80, 500, 80)
            GraphicsHelper.draw_rounded_rect(game_surface, (30, 30, 40), score_card, 
                                            radius=15, border=2, border_color=UI_BORDER)
            
            pygame.draw.line(game_surface, UI_BORDER, 
                           (GAME_WIDTH // 2, GAME_HEIGHT // 2 - 80),
                           (GAME_WIDTH // 2, GAME_HEIGHT // 2), 2)
            
            font_stats = FontCache.get_font(36, bold=True)
            font_stats_small = FontCache.get_font(28)
            
            score_card_center_y = GAME_HEIGHT // 2 - 40
            
            score_label = font_stats_small.render("Skor", True, (150, 150, 150))
            score_label_rect = score_label.get_rect(center=(GAME_WIDTH // 2 - 125, score_card_center_y - 15))
            game_surface.blit(score_label, score_label_rect)
            
            score_value = font_stats.render(f"{self.score:,}", True, GOLD)
            score_value_rect = score_value.get_rect(center=(GAME_WIDTH // 2 - 125, score_card_center_y + 15))
            game_surface.blit(score_value, score_value_rect)
            
            level_label = font_stats_small.render("Seviye", True, (150, 150, 150))
            level_label_rect = level_label.get_rect(center=(GAME_WIDTH // 2 + 125, score_card_center_y - 15))
            game_surface.blit(level_label, level_label_rect)
            
            level_value = font_stats.render(f"{self.level}", True, BRIGHT_CYAN)
            level_value_rect = level_value.get_rect(center=(GAME_WIDTH // 2 + 125, score_card_center_y + 15))
            game_surface.blit(level_value, level_value_rect)
            
            high_score = self.high_score_manager.get_high_score()
            if self.score >= high_score:
                record_card = pygame.Rect(GAME_WIDTH // 2 - 200, GAME_HEIGHT // 2 + 20, 400, 60)
                GraphicsHelper.draw_rounded_rect(game_surface, GOLD, record_card, 
                                                radius=15, border=3, border_color=YELLOW)
                new_record = font_stats.render("🏆 YENİ REKOR! 🏆", True, BLACK)
                record_rect = new_record.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 50))
                game_surface.blit(new_record, record_rect)
                GraphicsHelper.draw_glow_circle(game_surface, GOLD, 
                                               (GAME_WIDTH // 2, GAME_HEIGHT // 2 + 50), 
                                               200, 250)
            else:
                high_card = pygame.Rect(GAME_WIDTH // 2 - 200, GAME_HEIGHT // 2 + 20, 400, 50)
                GraphicsHelper.draw_rounded_rect(game_surface, (40, 40, 50), high_card, 
                                                radius=12, border=2, border_color=UI_BORDER)
                high_text = font_stats_small.render(f"En Yüksek Skor: {high_score:,}", True, CYAN)
                high_rect = high_text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 45))
                game_surface.blit(high_text, high_rect)
            
            button_y = GAME_HEIGHT // 2 + 100
            restart_button = pygame.Rect(GAME_WIDTH // 2 - 220, button_y, 200, 50)
            GraphicsHelper.draw_rounded_rect(game_surface, BRIGHT_GREEN, restart_button, 
                                            radius=12, border=2, border_color=WHITE)
            restart_text = font_stats_small.render("R - Yeniden Başla", True, WHITE)
            restart_rect = restart_text.get_rect(center=restart_button.center)
            game_surface.blit(restart_text, restart_rect)
            
            menu_button = pygame.Rect(GAME_WIDTH // 2 + 20, button_y, 200, 50)
            GraphicsHelper.draw_rounded_rect(game_surface, UI_ACCENT, menu_button, 
                                            radius=12, border=2, border_color=WHITE)
            menu_text = font_stats_small.render("ESC - Menü", True, WHITE)
            menu_rect = menu_text.get_rect(center=menu_button.center)
            game_surface.blit(menu_text, menu_rect)
        
        elif self.state == GameState.PAUSED or self.paused:
            overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            game_surface.blit(overlay, (0, 0))
            
            pause_card = pygame.Rect(GAME_WIDTH // 2 - 250, GAME_HEIGHT // 2 - 100, 500, 200)
            GraphicsHelper.draw_rounded_rect(game_surface, UI_CARD, pause_card, 
                                            radius=25, border=3, border_color=YELLOW)
            
            font_pause = FontCache.get_font(64, bold=True)
            GraphicsHelper.draw_text_with_shadow(game_surface, "DURAKLATILDI", font_pause, 
                                                 YELLOW, 
                                                 (GAME_WIDTH // 2, GAME_HEIGHT // 2 - 50),
                                                 shadow_color=(0, 0, 0), shadow_offset=4, center=True)
            
            font_small = FontCache.get_font(28)
            pause_text = font_small.render("P tuşuna basarak devam et", True, UI_TEXT)
            pause_rect = pause_text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 40))
            game_surface.blit(pause_text, pause_rect)
            
            icon_size = 40
            icon_x, icon_y = GAME_WIDTH // 2, GAME_HEIGHT // 2 - 20
            pygame.draw.rect(game_surface, YELLOW, 
                           (icon_x - icon_size - 10, icon_y - icon_size // 2, 
                            icon_size // 3, icon_size))
            pygame.draw.rect(game_surface, YELLOW, 
                           (icon_x + 10, icon_y - icon_size // 2, 
                            icon_size // 3, icon_size))
        
        card_width = 100
        card_height = 55
        card_spacing = 10
        
        score_card = pygame.Rect(10, 10, card_width, card_height)
        GraphicsHelper.draw_rounded_rect(game_surface, UI_CARD, score_card, 
                                        radius=12, border=2, border_color=UI_BORDER)
        
        font_hud = FontCache.get_font(24, bold=True)
        font_hud_small = FontCache.get_font(18)
        
        score_card_center_x = score_card.centerx
        score_card_center_y = score_card.centery
        
        score_label = font_hud_small.render("SKOR", True, (150, 150, 150))
        score_label_rect = score_label.get_rect(center=(score_card_center_x, score_card_center_y - 12))
        game_surface.blit(score_label, score_label_rect)
        
        score_value = font_hud.render(f"{self.score:,}", True, GOLD)
        score_value_rect = score_value.get_rect(center=(score_card_center_x, score_card_center_y + 12))
        game_surface.blit(score_value, score_value_rect)
        
        level_card = pygame.Rect(10 + card_width + card_spacing, 10, card_width, card_height)
        level_color = BRIGHT_GREEN if self.level >= 10 else (BRIGHT_CYAN if self.level >= 5 else UI_ACCENT)
        GraphicsHelper.draw_rounded_rect(game_surface, level_color, level_card, 
                                        radius=12, border=2, border_color=WHITE)
        
        level_card_center_x = level_card.centerx
        level_card_center_y = level_card.centery
        
        level_label = font_hud_small.render("SEVIYE", True, WHITE)
        level_label_rect = level_label.get_rect(center=(level_card_center_x, level_card_center_y - 12))
        game_surface.blit(level_label, level_label_rect)
        
        level_value = font_hud.render(f"{self.level}", True, WHITE)
        level_value_rect = level_value.get_rect(center=(level_card_center_x, level_card_center_y + 12))
        game_surface.blit(level_value, level_value_rect)
        
        power_y = 90
        power_spacing = 45
        
        if self.player.shield:
            power_card = pygame.Rect(10, power_y, 180, 35)
            GraphicsHelper.draw_rounded_rect(game_surface, CYAN, power_card, 
                                            radius=10, border=2, border_color=BRIGHT_CYAN)
            shield_text = font_hud_small.render("🛡 KALKAN", True, WHITE)
            game_surface.blit(shield_text, (20, power_y + 8))
            timer_ratio = self.player.shield_timer / POWER_UP_DURATION
            timer_bar = pygame.Rect(15, power_y + 28, int(170 * timer_ratio), 3)
            GraphicsHelper.draw_gradient_rect(game_surface, BRIGHT_CYAN, CYAN, timer_bar, False)
            power_y += power_spacing
            
        if self.player.rapid_fire:
            power_card = pygame.Rect(10, power_y, 180, 35)
            GraphicsHelper.draw_rounded_rect(game_surface, YELLOW, power_card, 
                                            radius=10, border=2, border_color=GOLD)
            rapid_text = font_hud_small.render("⚡ HIZLI ATES", True, WHITE)
            game_surface.blit(rapid_text, (20, power_y + 8))
            timer_ratio = self.player.rapid_fire_timer / POWER_UP_DURATION
            timer_bar = pygame.Rect(15, power_y + 28, int(170 * timer_ratio), 3)
            GraphicsHelper.draw_gradient_rect(game_surface, GOLD, YELLOW, timer_bar, False)
            power_y += power_spacing
            
        if self.player.multi_shot:
            power_card = pygame.Rect(10, power_y, 180, 35)
            GraphicsHelper.draw_rounded_rect(game_surface, PURPLE, power_card, 
                                            radius=10, border=2, border_color=BRIGHT_PURPLE)
            multi_text = font_hud_small.render("🎯 COKLU ATES", True, WHITE)
            game_surface.blit(multi_text, (20, power_y + 8))
            timer_ratio = self.player.multi_shot_timer / POWER_UP_DURATION
            timer_bar = pygame.Rect(15, power_y + 28, int(170 * timer_ratio), 3)
            GraphicsHelper.draw_gradient_rect(game_surface, BRIGHT_PURPLE, PURPLE, timer_bar, False)
        
        self.screen.blit(game_surface, (0, 0))
        
        pygame.draw.line(self.screen, WHITE, (GAME_WIDTH, 0), (GAME_WIDTH, SCREEN_HEIGHT), 2)
        
        if self.camera_surface is not None:
            camera_y = (SCREEN_HEIGHT - CAMERA_HEIGHT) // 2
            self.screen.blit(self.camera_surface, (GAME_WIDTH, camera_y))
            font = FontCache.get_font(30)
            camera_title = font.render("Kamera Görüntüsü", True, WHITE)
            self.screen.blit(camera_title, (GAME_WIDTH + 10, 10))
        
        pygame.display.flip()
    
    def set_camera_frame(self, frame):
        """Kamera frame'ini pygame surface'e çevir ve sakla"""
        if frame is None:
            self.camera_surface = None
            return
            
        try:
            camera_frame = cv2.resize(frame, (CAMERA_WIDTH, CAMERA_HEIGHT))
            camera_frame_rgb = cv2.cvtColor(camera_frame, cv2.COLOR_BGR2RGB)
            camera_frame_rgb = np.fliplr(camera_frame_rgb)
            camera_frame_rgb = np.rot90(camera_frame_rgb)
            self.camera_surface = pygame.surfarray.make_surface(camera_frame_rgb)
            
            if self.camera_surface.get_size() != (CAMERA_WIDTH, CAMERA_HEIGHT):
                camera_frame_rgb_flat = camera_frame_rgb.swapaxes(0, 1)
                self.camera_surface = pygame.image.frombuffer(
                    camera_frame_rgb_flat.tobytes(),
                    (CAMERA_WIDTH, CAMERA_HEIGHT),
                    'RGB'
                )
        except (ValueError, MemoryError, pygame.error) as e:
            try:
                camera_frame = cv2.resize(frame, (CAMERA_WIDTH, CAMERA_HEIGHT))
                camera_frame_rgb = cv2.cvtColor(camera_frame, cv2.COLOR_BGR2RGB)
                camera_frame_rgb = np.flipud(camera_frame_rgb)
                self.camera_surface = pygame.image.frombuffer(
                    camera_frame_rgb.tobytes(),
                    (CAMERA_WIDTH, CAMERA_HEIGHT),
                    'RGB'
                )
            except (ValueError, MemoryError, pygame.error) as e2:
                logger.warning(f"Kamera frame dönüştürme hatası (alternatif yöntem): {e2}")
                self.camera_surface = None
