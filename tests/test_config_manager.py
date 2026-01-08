"""
ConfigManager sınıfı için unit testler
"""
import unittest
import json
import os
import tempfile
from unittest.mock import patch, MagicMock
import sys

# Pygame'i mock'la (import'tan önce)
sys.modules['pygame'] = MagicMock()
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()

# Ana modülü import etmek için path ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.managers.config_manager import ConfigManager


class TestConfigManager(unittest.TestCase):
    """ConfigManager sınıfı için testler"""
    
    def setUp(self):
        """Her test öncesi çalışır"""
        # Singleton instance'ı sıfırla
        ConfigManager._instance = None
        ConfigManager._config = None
    
    def tearDown(self):
        """Her test sonrası çalışır"""
        ConfigManager._instance = None
        ConfigManager._config = None
    
    def test_singleton_pattern(self):
        """Singleton pattern'in doğru çalıştığını test eder"""
        config1 = ConfigManager()
        config2 = ConfigManager()
        self.assertIs(config1, config2, "ConfigManager singleton olmalı")
    
    def test_load_valid_config(self):
        """Geçerli bir config dosyasının yüklendiğini test eder"""
        test_config = {
            "display": {"fps": 30},
            "gameplay": {"power_up_duration": 200}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_config, f)
            temp_file = f.name
        
        try:
            config = ConfigManager(temp_file)
            self.assertEqual(config.get('display', 'fps'), 30)
            self.assertEqual(config.get('gameplay', 'power_up_duration'), 200)
        finally:
            os.unlink(temp_file)
    
    def test_load_invalid_json(self):
        """Geçersiz JSON dosyasının varsayılan değerlere düştüğünü test eder"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("invalid json content {")
            temp_file = f.name
        
        try:
            config = ConfigManager(temp_file)
            # Varsayılan değerler yüklenmiş olmalı
            self.assertIsNotNone(config.get('display', 'fps'))
        finally:
            os.unlink(temp_file)
    
    def test_load_nonexistent_file(self):
        """Var olmayan dosyanın varsayılan değerlere düştüğünü test eder"""
        config = ConfigManager('nonexistent_file.json')
        # Varsayılan değerler yüklenmiş olmalı
        self.assertIsNotNone(config.get('display', 'fps'))
        self.assertIsNotNone(config.get('player', 'speed'))
    
    def test_get_nested_value(self):
        """İç içe geçmiş değerlere erişimi test eder"""
        config = ConfigManager()
        fps = config.get('display', 'fps')
        self.assertIsNotNone(fps)
        self.assertIsInstance(fps, int)
    
    def test_get_nonexistent_value(self):
        """Var olmayan değerin None döndürdüğünü test eder"""
        config = ConfigManager()
        result = config.get('nonexistent', 'key')
        self.assertIsNone(result)
    
    def test_get_all_config(self):
        """Tüm config'in döndürüldüğünü test eder"""
        config = ConfigManager()
        all_config = config.get_all()
        self.assertIsInstance(all_config, dict)
        self.assertIn('display', all_config)
        self.assertIn('gameplay', all_config)
        self.assertIn('player', all_config)
    
    def test_reload_config(self):
        """Config'in yeniden yüklendiğini test eder"""
        config = ConfigManager()
        original_fps = config.get('display', 'fps')
        
        # Yeni bir config dosyası oluştur
        test_config = {
            "display": {"fps": 99},
            "gameplay": {"power_up_duration": 200}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_config, f)
            temp_file = f.name
        
        try:
            config.reload(temp_file)
            new_fps = config.get('display', 'fps')
            self.assertEqual(new_fps, 99)
            self.assertNotEqual(new_fps, original_fps)
        finally:
            os.unlink(temp_file)


if __name__ == '__main__':
    unittest.main()

