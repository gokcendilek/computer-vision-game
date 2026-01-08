"""
HighScoreManager sınıfı için unit testler
"""
import unittest
import json
import os
import tempfile
import time
import sys
from unittest.mock import MagicMock

# Pygame'i mock'la (import'tan önce)
sys.modules['pygame'] = MagicMock()
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.managers.high_score_manager import HighScoreManager


class TestHighScoreManager(unittest.TestCase):
    """HighScoreManager sınıfı için testler"""
    
    def setUp(self):
        """Her test öncesi çalışır"""
        # Geçici dosya oluştur
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.temp_filename = self.temp_file.name
    
    def tearDown(self):
        """Her test sonrası çalışır"""
        # Geçici dosyayı sil
        if os.path.exists(self.temp_filename):
            os.unlink(self.temp_filename)
    
    def test_initialization_empty_file(self):
        """Boş dosyadan başlatmayı test eder"""
        manager = HighScoreManager(self.temp_filename)
        self.assertEqual(len(manager.scores), 0)
    
    def test_add_score(self):
        """Skor eklemeyi test eder"""
        manager = HighScoreManager(self.temp_filename)
        manager.add_score(100, 1)
        
        self.assertEqual(len(manager.scores), 1)
        self.assertEqual(manager.scores[0]['score'], 100)
        self.assertEqual(manager.scores[0]['level'], 1)
        self.assertIn('date', manager.scores[0])
    
    def test_add_multiple_scores(self):
        """Birden fazla skor eklemeyi test eder"""
        manager = HighScoreManager(self.temp_filename)
        manager.add_score(50, 1)
        manager.add_score(100, 2)
        manager.add_score(75, 1)
        
        self.assertEqual(len(manager.scores), 3)
        # En yüksek skor ilk sırada olmalı
        self.assertEqual(manager.scores[0]['score'], 100)
    
    def test_scores_sorted_descending(self):
        """Skorların azalan sırada sıralandığını test eder"""
        manager = HighScoreManager(self.temp_filename)
        manager.add_score(30, 1)
        manager.add_score(100, 2)
        manager.add_score(50, 1)
        manager.add_score(75, 1)
        
        scores = [s['score'] for s in manager.scores]
        self.assertEqual(scores, [100, 75, 50, 30])
    
    def test_get_high_score(self):
        """En yüksek skoru alma testi"""
        manager = HighScoreManager(self.temp_filename)
        self.assertEqual(manager.get_high_score(), 0)  # Boş liste
        
        manager.add_score(50, 1)
        manager.add_score(100, 2)
        manager.add_score(75, 1)
        
        self.assertEqual(manager.get_high_score(), 100)
    
    def test_max_records_limit(self):
        """Maksimum kayıt sayısı limitini test eder"""
        manager = HighScoreManager(self.temp_filename)
        
        # 15 skor ekle (max 10 olmalı)
        for i in range(15):
            manager.add_score(i * 10, 1)
        
        # Config'den max_records değerini al (varsayılan 10)
        from game.managers.config_manager import config
        max_records = config.get('high_scores', 'max_records')
        
        self.assertLessEqual(len(manager.scores), max_records)
    
    def test_load_existing_scores(self):
        """Mevcut skorları yüklemeyi test eder"""
        # Önce skorlar ekle
        manager1 = HighScoreManager(self.temp_filename)
        manager1.add_score(100, 2)
        manager1.add_score(50, 1)
        
        # Yeni bir manager ile yükle
        manager2 = HighScoreManager(self.temp_filename)
        self.assertEqual(len(manager2.scores), 2)
        self.assertEqual(manager2.scores[0]['score'], 100)
    
    def test_invalid_json_file(self):
        """Geçersiz JSON dosyasını test eder"""
        # Geçersiz JSON yaz
        with open(self.temp_filename, 'w') as f:
            f.write("invalid json {")
        
        manager = HighScoreManager(self.temp_filename)
        # Boş liste döndürmeli
        self.assertEqual(len(manager.scores), 0)
    
    def test_save_scores(self):
        """Skorları kaydetmeyi test eder"""
        manager = HighScoreManager(self.temp_filename)
        manager.add_score(100, 2)
        manager.add_score(50, 1)
        manager.save_scores()
        
        # Dosyanın var olduğunu kontrol et
        self.assertTrue(os.path.exists(self.temp_filename))
        
        # İçeriği kontrol et
        with open(self.temp_filename, 'r') as f:
            data = json.load(f)
            self.assertEqual(len(data), 2)
            self.assertEqual(data[0]['score'], 100)


if __name__ == '__main__':
    unittest.main()

