"""
Yüksek skor yönetimi
"""
import os
import json
import time
from game.managers.config_manager import ConfigManager

config = ConfigManager()


class HighScoreManager:
    """Yüksek skor yöneticisi"""
    def __init__(self, filename='high_scores.json'):
        self.filename = filename
        self.scores = self.load_scores()
        
    def load_scores(self):
        """Skorları dosyadan yükler"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    scores = json.load(f)
                    if isinstance(scores, list):
                        return scores
                    return []
            except (json.JSONDecodeError, IOError, OSError):
                return []
        return []
    
    def save_scores(self):
        """Skorları dosyaya kaydeder"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.scores, f, indent=2, ensure_ascii=False)
        except (IOError, OSError) as e:
            print(f"Skor kaydetme hatası: {e}")
    
    def add_score(self, score, level):
        """Yeni skor ekler"""
        self.scores.append({'score': score, 'level': level, 'date': time.strftime('%Y-%m-%d %H:%M:%S')})
        self.scores.sort(key=lambda x: x['score'], reverse=True)
        max_records = config.get('high_scores', 'max_records')
        self.scores = self.scores[:max_records]
        self.save_scores()
    
    def get_high_score(self):
        """En yüksek skoru döndürür"""
        return self.scores[0]['score'] if self.scores else 0

