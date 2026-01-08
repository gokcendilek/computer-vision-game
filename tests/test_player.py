"""
Player sınıfı için unit testler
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

from game.entities.player import Player
from game.managers.config_manager import config
from game.utils.game_constants import POWER_UP_DURATION, GAME_WIDTH


class TestPlayer(unittest.TestCase):
    """Player sınıfı için testler"""
    
    def setUp(self):
        """Her test öncesi çalışır"""
        self.player = Player()
    
    def test_initialization_default_position(self):
        """Varsayılan pozisyonla başlatmayı test eder"""
        start_x = config.get('player', 'start_x')
        start_y = config.get('player', 'start_y')
        
        self.assertEqual(self.player.x, start_x)
        self.assertEqual(self.player.y, start_y)
    
    def test_initialization_custom_position(self):
        """Özel pozisyonla başlatmayı test eder"""
        player = Player(100, 200)
        self.assertEqual(player.x, 100)
        self.assertEqual(player.y, 200)
    
    def test_initialization_properties(self):
        """Başlangıç özelliklerini test eder"""
        width = config.get('player', 'width')
        height = config.get('player', 'height')
        speed = config.get('player', 'speed')
        
        self.assertEqual(self.player.width, width)
        self.assertEqual(self.player.height, height)
        self.assertEqual(self.player.speed, speed)
        self.assertFalse(self.player.shield)
        self.assertFalse(self.player.rapid_fire)
        self.assertFalse(self.player.multi_shot)
    
    def test_move_left(self):
        """Sola hareket etmeyi test eder"""
        original_x = self.player.x
        self.player.move_left()
        
        self.assertLess(self.player.x, original_x)
        self.assertGreaterEqual(self.player.x, self.player.width // 2)
    
    def test_move_right(self):
        """Sağa hareket etmeyi test eder"""
        original_x = self.player.x
        self.player.move_right()
        
        self.assertGreater(self.player.x, original_x)
        self.assertLessEqual(self.player.x, GAME_WIDTH - self.player.width // 2)
    
    def test_move_boundaries_left(self):
        """Sol sınırı test eder"""
        # Sol sınıra taşı
        self.player.x = self.player.width // 2
        self.player.move_left()
        
        # Sınırda kalmalı
        self.assertEqual(self.player.x, self.player.width // 2)
    
    def test_move_boundaries_right(self):
        """Sağ sınırı test eder"""
        # Sağ sınıra taşı
        self.player.x = GAME_WIDTH - self.player.width // 2
        self.player.move_right()
        
        # Sınırda kalmalı
        self.assertEqual(self.player.x, GAME_WIDTH - self.player.width // 2)
    
    def test_activate_shield(self):
        """Kalkan güçlendirmesini test eder"""
        self.player.activate_power('shield')
        
        self.assertTrue(self.player.shield)
        self.assertEqual(self.player.shield_timer, POWER_UP_DURATION)
        self.assertFalse(self.player.rapid_fire)
        self.assertFalse(self.player.multi_shot)
    
    def test_activate_rapid_fire(self):
        """Hızlı ateş güçlendirmesini test eder"""
        self.player.activate_power('rapid_fire')
        
        self.assertTrue(self.player.rapid_fire)
        self.assertEqual(self.player.rapid_fire_timer, POWER_UP_DURATION)
        self.assertFalse(self.player.shield)
        self.assertFalse(self.player.multi_shot)
    
    def test_activate_multi_shot(self):
        """Çoklu atış güçlendirmesini test eder"""
        self.player.activate_power('multi_shot')
        
        self.assertTrue(self.player.multi_shot)
        self.assertEqual(self.player.multi_shot_timer, POWER_UP_DURATION)
        self.assertFalse(self.player.shield)
        self.assertFalse(self.player.rapid_fire)
    
    def test_update_powers_shield_expires(self):
        """Kalkan güçlendirmesinin süresinin dolmasını test eder"""
        self.player.activate_power('shield')
        self.player.shield_timer = 1
        
        self.player.update_powers()
        
        self.assertFalse(self.player.shield)
        self.assertEqual(self.player.shield_timer, 0)
    
    def test_update_powers_rapid_fire_expires(self):
        """Hızlı ateş güçlendirmesinin süresinin dolmasını test eder"""
        self.player.activate_power('rapid_fire')
        self.player.rapid_fire_timer = 1
        
        self.player.update_powers()
        
        self.assertFalse(self.player.rapid_fire)
        self.assertEqual(self.player.rapid_fire_timer, 0)
    
    def test_update_powers_multi_shot_expires(self):
        """Çoklu atış güçlendirmesinin süresinin dolmasını test eder"""
        self.player.activate_power('multi_shot')
        self.player.multi_shot_timer = 1
        
        self.player.update_powers()
        
        self.assertFalse(self.player.multi_shot)
        self.assertEqual(self.player.multi_shot_timer, 0)
    
    def test_update_powers_decrements_timers(self):
        """Timer'ların azaldığını test eder"""
        self.player.activate_power('shield')
        self.player.activate_power('rapid_fire')
        self.player.activate_power('multi_shot')
        
        original_shield = self.player.shield_timer
        original_rapid = self.player.rapid_fire_timer
        original_multi = self.player.multi_shot_timer
        
        self.player.update_powers()
        
        self.assertEqual(self.player.shield_timer, original_shield - 1)
        self.assertEqual(self.player.rapid_fire_timer, original_rapid - 1)
        self.assertEqual(self.player.multi_shot_timer, original_multi - 1)
    
    def test_get_rect(self):
        """Rect döndürmeyi test eder"""
        rect = self.player.get_rect()
        
        self.assertIsNotNone(rect)
        self.assertEqual(rect.width, self.player.width)
        self.assertEqual(rect.height, self.player.height)
        self.assertEqual(rect.centerx, self.player.x)
        self.assertEqual(rect.centery, self.player.y)


if __name__ == '__main__':
    unittest.main()

