"""
ParticleSystem sınıfı için unit testler
"""
import unittest
import sys
import os
from unittest.mock import MagicMock

# Pygame'i mock'la (import'tan önce)
sys.modules['pygame'] = MagicMock()
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.systems.particle_system import ParticleSystem
from game.managers.config_manager import config
from game.utils.constants import RED, GOLD


class TestParticleSystem(unittest.TestCase):
    """ParticleSystem sınıfı için testler"""
    
    def setUp(self):
        """Her test öncesi çalışır"""
        self.particle_system = ParticleSystem()
    
    def test_initialization(self):
        """Başlangıç durumunu test eder"""
        star_count = config.get('particles', 'star_count')
        
        self.assertEqual(len(self.particle_system.particles), 0)
        self.assertEqual(len(self.particle_system.stars), star_count)
    
    def test_stars_initialized(self):
        """Yıldızların başlatıldığını test eder"""
        self.assertGreater(len(self.particle_system.stars), 0)
        
        # Yıldızların özelliklerini kontrol et
        for star in self.particle_system.stars:
            self.assertIn('x', star)
            self.assertIn('y', star)
            self.assertIn('speed', star)
            self.assertIn('size', star)
            self.assertIn('brightness', star)
    
    def test_add_explosion(self):
        """Patlama efekti eklemeyi test eder"""
        particle_count = config.get('particles', 'explosion_particle_count')
        original_count = len(self.particle_system.particles)
        
        self.particle_system.add_explosion(400, 300, RED)
        
        # Parçacık sayısı artmalı
        self.assertGreater(len(self.particle_system.particles), original_count)
        # Yaklaşık olarak beklenen sayıda parçacık olmalı
        self.assertGreaterEqual(len(self.particle_system.particles), particle_count)
    
    def test_add_explosion_custom_count(self):
        """Özel sayıda patlama efekti eklemeyi test eder"""
        custom_count = 50
        self.particle_system.add_explosion(400, 300, RED, count=custom_count)
        
        self.assertEqual(len(self.particle_system.particles), custom_count)
    
    def test_add_sparkle(self):
        """Parlama efekti eklemeyi test eder"""
        particle_count = config.get('particles', 'sparkle_particle_count')
        original_count = len(self.particle_system.particles)
        
        self.particle_system.add_sparkle(400, 300, GOLD)
        
        # Parçacık sayısı artmalı
        self.assertGreater(len(self.particle_system.particles), original_count)
        self.assertGreaterEqual(len(self.particle_system.particles), particle_count)
    
    def test_update_removes_dead_particles(self):
        """Ölü parçacıkların kaldırıldığını test eder"""
        # Parçacık ekle
        self.particle_system.add_explosion(400, 300, RED, count=10)
        original_count = len(self.particle_system.particles)
        
        # Parçacıkları yaşlandır (lifetime'ı bitir)
        for particle in self.particle_system.particles:
            particle.age = particle.lifetime
        
        # Güncelle
        self.particle_system.update()
        
        # Tüm parçacıklar kaldırılmış olmalı
        self.assertEqual(len(self.particle_system.particles), 0)
    
    def test_update_stars(self):
        """Yıldızların güncellendiğini test eder"""
        star = self.particle_system.stars[0]
        original_y = star['y']
        
        self.particle_system.update_stars()
        
        # Yıldız aşağı hareket etmeli
        self.assertGreaterEqual(star['y'], original_y)
    
    def test_stars_wrap_around(self):
        """Yıldızların ekranın altından üste döndüğünü test eder"""
        from game.utils.game_constants import GAME_HEIGHT
        
        star = self.particle_system.stars[0]
        star['y'] = GAME_HEIGHT + 10  # Ekranın dışına taşı
        
        self.particle_system.update_stars()
        
        # Yıldız ekranın üstüne dönmeli
        self.assertLess(star['y'], GAME_HEIGHT)
    
    def test_multiple_explosions(self):
        """Birden fazla patlamayı test eder"""
        self.particle_system.add_explosion(100, 100, RED, count=10)
        self.particle_system.add_explosion(200, 200, RED, count=10)
        self.particle_system.add_explosion(300, 300, RED, count=10)
        
        self.assertEqual(len(self.particle_system.particles), 30)
    
    def test_particle_update(self):
        """Parçacık güncellemesini test eder"""
        self.particle_system.add_explosion(400, 300, RED, count=5)
        
        particle = self.particle_system.particles[0]
        original_x = particle.x
        original_y = particle.y
        
        # Parçacığı güncelle
        particle.update()
        
        # Pozisyon değişmiş olmalı
        self.assertNotEqual(particle.x, original_x)
        self.assertNotEqual(particle.y, original_y)


if __name__ == '__main__':
    unittest.main()

