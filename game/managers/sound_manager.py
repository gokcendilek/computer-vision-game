import numpy as np
import pygame
from game.managers.config_manager import ConfigManager

config = ConfigManager()


class SoundManager:
   
    def __init__(self, asset_manager=None):
        self.sounds_enabled = True
        self.sound_channels = {}
        self.asset_manager = asset_manager
        
    def play_shoot(self):
        if not self.sounds_enabled:
            return
        
        if self.asset_manager and self.asset_manager.has_sound('shoot'):
            try:
                sound = self.asset_manager.get_sound('shoot')
                sound.play()
                return
            except (pygame.error, AttributeError):
                pass
        
        try:
            sound = pygame.sndarray.make_sound(self.generate_beep(440, 0.05))
            sound.play()
        except (pygame.error, ValueError, MemoryError) as e:
            pass
    
    def play_explosion(self):
        if not self.sounds_enabled:
            return
        
        if self.asset_manager and self.asset_manager.has_sound('explosion'):
            try:
                sound = self.asset_manager.get_sound('explosion')
                sound.play()
                return
            except (pygame.error, AttributeError):
                pass
        
        try:
            sound = pygame.sndarray.make_sound(self.generate_noise(0.1))
            sound.play()
        except (pygame.error, ValueError, MemoryError) as e:
            pass
    
    def play_powerup(self):
        if not self.sounds_enabled:
            return
        
        if self.asset_manager and self.asset_manager.has_sound('powerup'):
            try:
                sound = self.asset_manager.get_sound('powerup')
                sound.play()
                return
            except (pygame.error, AttributeError):
                pass
        
        try:
            sound = pygame.sndarray.make_sound(self.generate_beep(880, 0.1))
            sound.play()
        except (pygame.error, ValueError, MemoryError) as e:
            pass
    
    def generate_beep(self, frequency, duration):
        """Basit bip sesi oluştur"""
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = np.zeros((frames, 2))
        for i in range(frames):
            wave = 4096 * np.sin(2 * np.pi * frequency * i / sample_rate)
            arr[i][0] = wave
            arr[i][1] = wave
        return arr.astype(np.int16)
    
    def generate_noise(self, duration):
        """Patlama sesi için gürültü"""
        sample_rate = 22050
        frames = int(duration * sample_rate)
        arr = np.random.randint(-4096, 4096, (frames, 2), dtype=np.int16)
        for i in range(frames):
            fade = 1.0 - (i / frames)
            arr[i] = (arr[i] * fade).astype(np.int16)
        return arr

