"""
PowerUp sınıfı için unit testler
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

from game.entities.powerup import PowerUp
from game.managers.config_manager import config
from game.utils.game_constants import GAME_HEIGHT


class TestPowerUp(unittest.TestCase):
    """PowerUp sınıfı için testler"""
    
    def test_initialization(self):
        """Başlangıç özelliklerini test eder"""
        powerup = PowerUp(400, 100, 'shield')
        powerup_config = config.get('powerups')
        
        self.assertEqual(powerup.x, 400)
        self.assertEqual(powerup.y, 100)
        self.assertEqual(powerup.type, 'shield')
        self.assertEqual(powerup.width, powerup_config['width'])
        self.assertEqual(powerup.height, powerup_config['height'])
        self.assertEqual(powerup.speed, powerup_config['speed'])
        self.assertEqual(powerup.rotation, 0)
    
    def test_initialization_different_types(self):
        """Farklı güçlendirme tiplerini test eder"""
        types = ['shield', 'rapid_fire', 'multi_shot']
        
        for power_type in types:
            powerup = PowerUp(400, 100, power_type)
            self.assertEqual(powerup.type, power_type)
    
    def test_update(self):
        """Güncellemeyi test eder"""
        powerup = PowerUp(400, 100, 'shield')
        original_y = powerup.y
        original_rotation = powerup.rotation
        
        powerup.update()
        
        # Aşağı hareket etmeli
        self.assertGreater(powerup.y, original_y)
        # Dönmeli
        self.assertGreater(powerup.rotation, original_rotation)
    
    def test_multiple_updates(self):
        """Birden fazla güncellemeyi test eder"""
        powerup = PowerUp(400, 100, 'rapid_fire')
        original_y = powerup.y
        
        for _ in range(10):
            powerup.update()
        
        # 10 kez aşağı hareket etmeli
        self.assertGreater(powerup.y, original_y + 10)
    
    def test_is_off_screen(self):
        """Ekranın dışına çıkışı test eder"""
        powerup = PowerUp(400, GAME_HEIGHT + 10, 'shield')
        self.assertTrue(powerup.is_off_screen())
    
    def test_is_on_screen(self):
        """Ekranda olmayı test eder"""
        powerup = PowerUp(400, 100, 'multi_shot')
        self.assertFalse(powerup.is_off_screen())
    
    def test_get_rect(self):
        """Rect döndürmeyi test eder"""
        powerup = PowerUp(400, 100, 'shield')
        rect = powerup.get_rect()
        
        self.assertIsNotNone(rect)
        self.assertEqual(rect.width, powerup.width)
        self.assertEqual(rect.height, powerup.height)
        self.assertEqual(rect.centerx, powerup.x)
        self.assertEqual(rect.centery, powerup.y)
    
    def test_rotation_increases(self):
        """Rotasyonun arttığını test eder"""
        powerup = PowerUp(400, 100, 'rapid_fire')
        original_rotation = powerup.rotation
        
        powerup.update()
        
        self.assertGreater(powerup.rotation, original_rotation)
        self.assertEqual(powerup.rotation, 5)  # Her güncellemede 5 artar


if __name__ == '__main__':
    unittest.main()

