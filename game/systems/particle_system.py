"""
Particle System - Parçacık sistemi
"""
import pygame
import numpy as np
import random
from game.managers.config_manager import config
from game.utils.constants import *
from game.utils.graphics_helper import GraphicsHelper
from game.utils.game_constants import GAME_WIDTH, GAME_HEIGHT

class Particle:
    def __init__(self, x, y, color, velocity, lifetime, size=5, trail=False):
        self.x = x
        self.y = y
        self.color = color
        self.vx, self.vy = velocity
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.age = 0
        self.size = size
        self.trail = trail
        self.trail_points = []
        
    def update(self):
        if self.trail and len(self.trail_points) < 5:
            self.trail_points.append((int(self.x), int(self.y)))
        elif self.trail and len(self.trail_points) >= 5:
            self.trail_points.pop(0)
            self.trail_points.append((int(self.x), int(self.y)))
        
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # Yerçekimi efekti
        self.age += 1
        return self.age < self.lifetime
        
    def draw(self, screen):
        alpha = 1.0 - (self.age / self.max_lifetime)
        
        if self.trail and len(self.trail_points) > 1:
            for i, (tx, ty) in enumerate(self.trail_points[:-1]):
                trail_alpha = alpha * (i / len(self.trail_points))
                trail_color = tuple(int(c * trail_alpha) for c in self.color[:3])
                pygame.draw.circle(screen, trail_color, (tx, ty), max(1, int(self.size * trail_alpha)))
        
        current_size = max(1, int(self.size * alpha))
        GraphicsHelper.draw_glow_circle(screen, self.color, (int(self.x), int(self.y)), 
                                       current_size, current_size * 2)

class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.stars = []  # Arka plan yıldızları
        self.init_stars()
        
    def init_stars(self):
        """Arka plan yıldızlarını oluştur"""
        star_count = config.get('particles', 'star_count')
        for _ in range(star_count):
            self.stars.append({
                'x': random.randint(0, GAME_WIDTH),
                'y': random.randint(0, GAME_HEIGHT),
                'speed': random.uniform(0.5, 2),
                'size': random.randint(1, 3),
                'brightness': random.randint(100, 255)
            })
    
    def update_stars(self):
        """Yıldızları güncelle"""
        for star in self.stars:
            star['y'] += star['speed']
            if star['y'] > GAME_HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, GAME_WIDTH)
    
    def draw_stars(self, screen):
        """Yıldızları çiz"""
        for star in self.stars:
            color = (star['brightness'], star['brightness'], star['brightness'])
            pygame.draw.circle(screen, color, (int(star['x']), int(star['y'])), star['size'])
        
    def add_explosion(self, x, y, color=RED, count=None, size_range=(3, 8)):
        if count is None:
            count = config.get('particles', 'explosion_particle_count')
        """Gelişmiş patlama efekti"""
        for _ in range(count):
            angle = random.uniform(0, 2 * np.pi)
            speed = random.uniform(3, 12)
            vx = np.cos(angle) * speed
            vy = np.sin(angle) * speed - random.uniform(0, 3)  # Yukarı doğru
            lifetime = random.randint(15, 40)
            particle_size = random.randint(size_range[0], size_range[1])
            trail = random.random() < 0.3  # %30 trail
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, particle_size, trail))
    
    def add_sparkle(self, x, y, color=GOLD, count=None):
        """Parlama efekti"""
        if count is None:
            count = config.get('particles', 'sparkle_particle_count')
        for _ in range(count):
            angle = random.uniform(0, 2 * np.pi)
            speed = random.uniform(1, 4)
            vx = np.cos(angle) * speed
            vy = np.sin(angle) * speed
            lifetime = random.randint(10, 25)
            self.particles.append(Particle(x, y, color, (vx, vy), lifetime, 3, True))
    
    def update(self):
        self.particles = [p for p in self.particles if p.update()]
        self.update_stars()
        
    def draw(self, screen):
        self.draw_stars(screen)
        for particle in self.particles:
            particle.draw(screen)
