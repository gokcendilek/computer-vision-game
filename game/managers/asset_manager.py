"""
Asset yönetimi (ses, görsel dosyaları)
"""
import os
import pygame
from game.utils.logger import logger


class AssetManager:
    """Oyun asset'lerini (ses, görsel) yükler ve yönetir"""
    def __init__(self, assets_dir='assets'):
        self.assets_dir = assets_dir
        self.sounds = {}
        self.images = {}
        self.fonts = {}
        self._load_assets()
    
    def _get_asset_path(self, *path_parts):
        """Asset dosya yolunu oluşturur"""
        return os.path.join(self.assets_dir, *path_parts)
    
    def _load_assets(self):
        """Tüm asset'leri yükler"""
        self._load_sounds()
        self._load_images()
    
    def _load_sounds(self):
        """Ses dosyalarını yükler"""
        sounds_dir = self._get_asset_path('sounds')
        if not os.path.exists(sounds_dir):
            return
        
        sound_files = {
            'shoot': 'shoot.wav',
            'explosion': 'explosion.wav',
            'powerup': 'powerup.wav',
            'background_music': 'background_music.ogg'
        }
        
        for key, filename in sound_files.items():
            filepath = os.path.join(sounds_dir, filename)
            if os.path.exists(filepath):
                try:
                    self.sounds[key] = pygame.mixer.Sound(filepath)
                except (pygame.error, IOError) as e:
                    logger.warning(f"Ses dosyası yüklenemedi: {filename} - {e}")
    
    def _load_images(self):
        """Görsel dosyalarını yükler"""
        images_dir = self._get_asset_path('images')
        if not os.path.exists(images_dir):
            return
        
        sprites_dir = os.path.join(images_dir, 'sprites')
        if os.path.exists(sprites_dir):
            sprite_files = {
                'player': 'player.png',
                'enemy_normal': 'enemy_normal.png',
                'enemy_fast': 'enemy_fast.png',
                'enemy_boss': 'enemy_boss.png',
                'enemy_zigzag': 'enemy_zigzag.png',
                'enemy_kamikaze': 'enemy_kamikaze.png',
                'bullet': 'bullet.png',
                'powerup_shield': 'powerup_shield.png',
                'powerup_rapid_fire': 'powerup_rapid_fire.png',
                'powerup_multi_shot': 'powerup_multi_shot.png'
            }
            
            for key, filename in sprite_files.items():
                filepath = os.path.join(sprites_dir, filename)
                if os.path.exists(filepath):
                    try:
                        self.images[key] = pygame.image.load(filepath).convert_alpha()
                    except (pygame.error, IOError) as e:
                        logger.warning(f"Görsel dosyası yüklenemedi: {filename} - {e}")
        
        backgrounds_dir = os.path.join(images_dir, 'backgrounds')
        if os.path.exists(backgrounds_dir):
            bg_files = {
                'background': 'background.png',
                'menu_bg': 'menu_bg.png'
            }
            
            for key, filename in bg_files.items():
                filepath = os.path.join(backgrounds_dir, filename)
                if os.path.exists(filepath):
                    try:
                        self.images[key] = pygame.image.load(filepath).convert()
                    except (pygame.error, IOError) as e:
                        logger.warning(f"Arka plan yüklenemedi: {filename} - {e}")
    
    def get_sound(self, name):
        """Ses dosyasını döndürür"""
        return self.sounds.get(name)
    
    def get_image(self, name):
        """Görsel dosyasını döndürür"""
        return self.images.get(name)
    
    def has_sound(self, name):
        """Ses dosyasının yüklü olup olmadığını kontrol eder"""
        return name in self.sounds
    
    def has_image(self, name):
        """Görsel dosyasının yüklü olup olmadığını kontrol eder"""
        return name in self.images

