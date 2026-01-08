"""
Enemy sınıfı için unit testler
"""
import unittest
import sys
import os
from unittest.mock import MagicMock

# Pygame'i mock'la (import'tan önce)
mock_pygame = MagicMock()

# pygame.Rect'i düzgün mock'la
class MockRect:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.centerx = x + width // 2
        self.centery = y + height // 2
        self.left = x
        self.top = y
        self.right = x + width
        self.bottom = y + height

mock_pygame.Rect = MockRect
sys.modules['pygame'] = mock_pygame
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.entities.enemy import Enemy
from game.managers.config_manager import config
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT


class TestEnemy(unittest.TestCase):
    """Enemy sınıfı için testler"""
    
    def test_initialization_normal(self):
        """Normal düşman başlatmayı test eder"""
        enemy = Enemy(400, 100, 'normal')
        enemy_config = config.get('enemies', 'normal')
        
        self.assertEqual(enemy.type, 'normal')
        self.assertEqual(enemy.width, enemy_config['width'])
        self.assertEqual(enemy.height, enemy_config['height'])
        self.assertEqual(enemy.speed, enemy_config['speed'])
        self.assertEqual(enemy.health, enemy_config['health'])
        self.assertEqual(enemy.max_health, enemy_config['health'])
        self.assertEqual(enemy.score_value, enemy_config['score'])
    
    def test_initialization_boss(self):
        """Boss düşman başlatmayı test eder"""
        enemy = Enemy(400, 100, 'boss')
        enemy_config = config.get('enemies', 'boss')
        
        self.assertEqual(enemy.type, 'boss')
        self.assertEqual(enemy.width, enemy_config['width'])
        self.assertEqual(enemy.height, enemy_config['height'])
        self.assertEqual(enemy.health, enemy_config['health'])
        self.assertEqual(enemy.max_health, enemy_config['health'])
        self.assertEqual(enemy.score_value, enemy_config['score'])
    
    def test_initialization_fast(self):
        """Hızlı düşman başlatmayı test eder"""
        enemy = Enemy(400, 100, 'fast')
        enemy_config = config.get('enemies', 'fast')
        
        self.assertEqual(enemy.type, 'fast')
        self.assertEqual(enemy.speed, enemy_config['speed'])
        self.assertEqual(enemy.score_value, enemy_config['score'])
    
    def test_initialization_zigzag(self):
        """Zigzag düşman başlatmayı test eder"""
        enemy = Enemy(400, 100, 'zigzag')
        enemy_config = config.get('enemies', 'zigzag')
        
        self.assertEqual(enemy.type, 'zigzag')
        self.assertEqual(enemy.direction, 1)  # Başlangıç yönü
        self.assertEqual(enemy.zigzag_speed, enemy_config['zigzag_speed'])
    
    def test_update_normal(self):
        """Normal düşman güncellemesini test eder"""
        enemy = Enemy(400, 100, 'normal')
        original_y = enemy.y
        
        enemy.update()
        
        # Aşağı hareket etmeli
        self.assertGreater(enemy.y, original_y)
        self.assertEqual(enemy.x, 400)  # X değişmemeli
    
    def test_update_zigzag(self):
        """Zigzag düşman güncellemesini test eder"""
        enemy = Enemy(400, 100, 'zigzag')
        original_x = enemy.x
        original_y = enemy.y
        
        enemy.update()
        
        # Hem aşağı hem yan hareket etmeli
        self.assertGreater(enemy.y, original_y)
        self.assertNotEqual(enemy.x, original_x)
    
    def test_update_zigzag_boundaries(self):
        """Zigzag düşmanın sınırlarda yön değiştirmesini test eder"""
        enemy = Enemy(40, 100, 'zigzag')
        enemy.direction = -1  # Sola gidiyor
        original_direction = enemy.direction
        
        # Sol sınıra çarpana kadar güncelle
        for _ in range(20):
            old_x = enemy.x
            old_direction = enemy.direction
            enemy.update()
            
            # Eğer sınıra çarptıysa yön değişmiş olmalı
            if old_x <= 40 and old_direction == -1:
                # Yön değişmiş olmalı (artık sağa gitmeli)
                self.assertEqual(enemy.direction, 1)
                break
        
        # En azından bir kez güncelleme yapılmış olmalı
        self.assertGreater(enemy.y, 100)
    
    def test_take_damage_normal(self):
        """Normal düşmana hasar vermeyi test eder"""
        enemy = Enemy(400, 100, 'normal')
        
        result = enemy.take_damage()
        
        self.assertTrue(result)  # Ölmeli (health 1)
        self.assertEqual(enemy.health, 0)
    
    def test_take_damage_boss(self):
        """Boss düşmana hasar vermeyi test eder"""
        enemy = Enemy(400, 100, 'boss')
        original_health = enemy.health
        
        result = enemy.take_damage()
        
        self.assertFalse(result)  # Ölmemeli (health 3)
        self.assertEqual(enemy.health, original_health - 1)
    
    def test_take_damage_boss_multiple(self):
        """Boss düşmana birden fazla hasar vermeyi test eder"""
        enemy = Enemy(400, 100, 'boss')
        
        # İlk hasar
        result1 = enemy.take_damage()
        self.assertFalse(result1)
        self.assertEqual(enemy.health, 2)
        
        # İkinci hasar
        result2 = enemy.take_damage()
        self.assertFalse(result2)
        self.assertEqual(enemy.health, 1)
        
        # Üçüncü hasar - ölmeli
        result3 = enemy.take_damage()
        self.assertTrue(result3)
        self.assertEqual(enemy.health, 0)
    
    def test_is_off_screen(self):
        """Ekranın dışına çıkışı test eder"""
        enemy = Enemy(400, GAME_HEIGHT + 10)
        self.assertTrue(enemy.is_off_screen())
    
    def test_is_on_screen(self):
        """Ekranda olmayı test eder"""
        enemy = Enemy(400, 100)
        self.assertFalse(enemy.is_off_screen())
    
    def test_get_rect(self):
        """Rect döndürmeyi test eder"""
        enemy = Enemy(400, 100, 'normal')
        rect = enemy.get_rect()
        
        self.assertIsNotNone(rect)
        self.assertEqual(rect.width, enemy.width)
        self.assertEqual(rect.height, enemy.height)
        self.assertEqual(rect.centerx, enemy.x)
        self.assertEqual(rect.centery, enemy.y)
    
    def test_update_kamikaze(self):
        """Kamikaze düşman güncellemesini test eder"""
        enemy = Enemy(400, 100, 'kamikaze')
        original_y = enemy.y
        
        enemy.update()
        
        # Aşağı hareket etmeli
        self.assertGreater(enemy.y, original_y)


if __name__ == '__main__':
    unittest.main()

