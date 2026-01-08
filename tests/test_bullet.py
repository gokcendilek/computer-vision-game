"""
Bullet sınıfı için unit testler
"""
import unittest
import sys
import os
import math
from unittest.mock import MagicMock, Mock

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

from game.entities.bullet import Bullet
from game.managers.config_manager import config
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT


class TestBullet(unittest.TestCase):
    """Bullet sınıfı için testler"""
    
    def setUp(self):
        """Her test öncesi çalışır"""
        self.bullet = Bullet(400, 500)
    
    def test_initialization(self):
        """Başlangıç özelliklerini test eder"""
        width = config.get('bullet', 'width')
        height = config.get('bullet', 'height')
        speed = config.get('bullet', 'speed')
        
        self.assertEqual(self.bullet.width, width)
        self.assertEqual(self.bullet.height, height)
        self.assertEqual(self.bullet.speed, speed)
        self.assertEqual(self.bullet.angle, 0)  # Varsayılan açı
        self.assertEqual(self.bullet.x, 400)
        self.assertEqual(self.bullet.y, 500)
    
    def test_initialization_with_angle(self):
        """Açı ile başlatmayı test eder"""
        bullet = Bullet(400, 500, 45)
        self.assertEqual(bullet.angle, 45)
    
    def test_update_straight_up(self):
        """Düz yukarı hareketi test eder"""
        original_y = self.bullet.y
        self.bullet.update()
        
        # Yukarı hareket etmeli (y azalmalı)
        self.assertLess(self.bullet.y, original_y)
        # X değişmemeli (açı 0)
        self.assertEqual(self.bullet.x, 400)
    
    def test_update_with_angle(self):
        """Açılı hareketi test eder"""
        bullet = Bullet(400, 500, 90)  # Sağa doğru
        original_x = bullet.x
        
        bullet.update()
        
        # Sağa hareket etmeli (x artmalı)
        self.assertGreater(bullet.x, original_x)
    
    def test_update_angle_negative(self):
        """Negatif açılı hareketi test eder"""
        bullet = Bullet(400, 500, -45)  # Sola doğru
        original_x = bullet.x
        
        bullet.update()
        
        # Sola hareket etmeli (x azalmalı)
        self.assertLess(bullet.x, original_x)
    
    def test_is_off_screen_top(self):
        """Ekranın üstünden çıkışı test eder"""
        bullet = Bullet(400, -10)
        self.assertTrue(bullet.is_off_screen())
    
    def test_is_off_screen_left(self):
        """Ekranın solundan çıkışı test eder"""
        bullet = Bullet(-10, 300)
        self.assertTrue(bullet.is_off_screen())
    
    def test_is_off_screen_right(self):
        """Ekranın sağından çıkışı test eder"""
        bullet = Bullet(GAME_WIDTH + 10, 300)
        self.assertTrue(bullet.is_off_screen())
    
    def test_is_on_screen(self):
        """Ekranda olmayı test eder"""
        bullet = Bullet(400, 300)
        self.assertFalse(bullet.is_off_screen())
    
    def test_get_rect(self):
        """Rect döndürmeyi test eder"""
        rect = self.bullet.get_rect()
        
        self.assertIsNotNone(rect)
        self.assertEqual(rect.width, self.bullet.width)
        self.assertEqual(rect.height, self.bullet.height)
        self.assertEqual(rect.centerx, self.bullet.x)
        self.assertEqual(rect.centery, self.bullet.y)
    
    def test_multiple_updates(self):
        """Birden fazla güncellemeyi test eder"""
        original_y = self.bullet.y
        
        for _ in range(10):
            self.bullet.update()
        
        # 10 kez yukarı hareket etmeli
        self.assertLess(self.bullet.y, original_y - 50)  # Yaklaşık olarak


if __name__ == '__main__':
    unittest.main()

