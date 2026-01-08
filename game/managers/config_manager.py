"""
Konfigürasyon yönetimi
"""
import json
from typing import Dict, Any
from game.utils.logger import logger


class ConfigManager:
    """Oyun ayarlarını JSON dosyasından yükler ve yönetir"""
    _instance = None
    _config = None
    
    def __new__(cls, config_file='config.json'):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._load_config(config_file)
        return cls._instance
    
    def _load_config(self, config_file: str):
        """JSON konfigürasyon dosyasını yükler"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self._config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Konfigürasyon dosyası yüklenemedi: {e}")
            logger.info("Varsayılan ayarlar kullanılıyor...")
            self._config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Varsayılan konfigürasyon değerleri"""
        return {
            "display": {
                "game_width": 800,
                "game_height": 600,
                "camera_width": 640,
                "camera_height": 480,
                "fps": 60,
                "camera_fps": 30
            },
            "gameplay": {
                "power_up_duration": 300,
                "power_up_spawn_interval": 600,
                "base_enemy_spawn_rate": 60,
                "min_enemy_spawn_rate": 30,
                "level_score_increment": 100
            },
            "player": {
                "width": 50,
                "height": 50,
                "speed": 5,
                "start_x": 400,
                "start_y": 500
            },
            "bullet": {
                "width": 5,
                "height": 15,
                "speed": 7,
                "normal_fire_rate": 10,
                "rapid_fire_rate": 5
            },
            "enemies": {
                "normal": {"width": 45, "height": 45, "speed": 3, "health": 1, "score": 10, "spawn_chance": 0.60},
                "fast": {"width": 40, "height": 40, "speed": 5, "health": 1, "score": 15, "spawn_chance": 0.10},
                "zigzag": {"width": 40, "height": 40, "speed": 2, "zigzag_speed": 2, "health": 1, "score": 15, "spawn_chance": 0.10},
                "kamikaze": {"width": 40, "height": 40, "speed": 4, "health": 1, "score": 20, "spawn_chance": 0.10},
                "boss": {"width": 70, "height": 70, "speed": 2, "health": 3, "score": 50, "spawn_chance": 0.05}
            },
            "powerups": {
                "width": 30,
                "height": 30,
                "speed": 2,
                "types": ["rapid_fire", "shield", "multi_shot"]
            },
            "mediapipe": {
                "static_image_mode": False,
                "max_num_hands": 1,
                "min_detection_confidence": 0.7,
                "min_tracking_confidence": 0.5
            },
            "gesture_smoothing": {
                "enabled": True,
                "alpha": 0.7,
                "min_movement_threshold": 5
            },
            "particles": {
                "star_count": 100,
                "explosion_particle_count": 30,
                "sparkle_particle_count": 10
            },
            "high_scores": {
                "max_records": 10
            }
        }
    
    def get(self, *keys, default=None):
        """İç içe geçmiş konfigürasyon değerlerine erişim sağlar
        
        Args:
            *keys: İç içe geçmiş key'ler (örn: 'display', 'fps')
            default: Değer bulunamazsa döndürülecek varsayılan değer
            
        Örnek: 
            config.get('display', 'fps') -> 60
            config.get('gesture_smoothing', 'alpha', default=0.7) -> 0.7 (eğer yoksa)
        """
        value = self._config
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        return value if value is not None else default
    
    def get_all(self) -> Dict[str, Any]:
        """Tüm konfigürasyonu döndürür"""
        return self._config.copy()
    
    def reload(self, config_file='config.json'):
        """Konfigürasyonu yeniden yükler"""
        self._load_config(config_file)

config = ConfigManager()

