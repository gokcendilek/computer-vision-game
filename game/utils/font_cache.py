"""
Font cache sistemi
"""
import pygame


class FontCache:
    """Font'ları cache'leyerek performansı artırır"""
    _cache = {}
    
    @classmethod
    def get_font(cls, size: int, bold=False):
        key = (size, bold)
        if key not in cls._cache:
            font = pygame.font.Font(None, size)
            if bold:
                font.set_bold(True)
            cls._cache[key] = font
        return cls._cache[key]

