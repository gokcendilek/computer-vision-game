"""
Grafik yardımcı fonksiyonları
"""
import pygame


class GraphicsHelper:
    """Grafik yardımcı fonksiyonları (gradient, glow, shadow efektleri)"""
    
    @staticmethod
    def draw_gradient_rect(surface, color1, color2, rect, vertical=True):
        """Gradyan dikdörtgen çizer"""
        if vertical:
            for y in range(rect.height):
                ratio = y / rect.height
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                pygame.draw.line(surface, (r, g, b), 
                               (rect.x, rect.y + y), 
                               (rect.x + rect.width, rect.y + y))
        else:
            for x in range(rect.width):
                ratio = x / rect.width
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                pygame.draw.line(surface, (r, g, b),
                               (rect.x + x, rect.y),
                               (rect.x + x, rect.y + rect.height))
    
    @staticmethod
    def draw_text_with_shadow(surface, text, font, color, pos, shadow_color=(0, 0, 0), shadow_offset=2, center=False):
        """Gölgeli metin çizer
        
        Args:
            surface: Pygame surface
            text: Metin
            font: Pygame font
            color: Metin rengi
            pos: Pozisyon (x, y) tuple
            shadow_color: Gölge rengi
            shadow_offset: Gölge offset
            center: Eğer True ise, pos center pozisyonu olarak kullanılır
        """
        text_surface = font.render(text, True, shadow_color)
        if center:
            shadow_rect = text_surface.get_rect(center=(pos[0] + shadow_offset, pos[1] + shadow_offset))
            surface.blit(text_surface, shadow_rect)
            text_surface = font.render(text, True, color)
            text_rect = text_surface.get_rect(center=pos)
            surface.blit(text_surface, text_rect)
            return text_rect
        else:
            shadow_pos = (pos[0] + shadow_offset, pos[1] + shadow_offset)
            surface.blit(text_surface, shadow_pos)
            text_surface = font.render(text, True, color)
            surface.blit(text_surface, pos)
            return text_surface.get_rect(topleft=pos)
    
    @staticmethod
    def draw_glow_circle(surface, color, pos, radius, glow_radius=None):
        """Parlayan daire çizer"""
        if glow_radius is None:
            glow_radius = radius * 2
        for r in range(glow_radius, radius - 1, -2):
            alpha = int(255 * (1 - r / glow_radius))
            if alpha > 0:
                glow_color = tuple(min(255, c + (255 - c) * (1 - r / glow_radius)) for c in color)
                pygame.draw.circle(surface, glow_color, pos, r, 1)
        pygame.draw.circle(surface, color, pos, radius)
    
    @staticmethod
    def draw_rounded_rect(surface, color, rect, radius=10, border=0, border_color=None):
        """Yuvarlatılmış köşeli dikdörtgen çizer"""
        if border > 0 and border_color:
            GraphicsHelper._draw_rounded_rect(surface, border_color, rect, radius)
            inner_rect = pygame.Rect(rect.x + border, rect.y + border,
                                   rect.width - border * 2, rect.height - border * 2)
            GraphicsHelper._draw_rounded_rect(surface, color, inner_rect, max(0, radius - border))
        else:
            GraphicsHelper._draw_rounded_rect(surface, color, rect, radius)
    
    @staticmethod
    def _draw_rounded_rect(surface, color, rect, radius):
        """Yuvarlatılmış köşeli dikdörtgen çizer (iç fonksiyon)"""
        if radius <= 0:
            pygame.draw.rect(surface, color, rect)
            return
        
        pygame.draw.circle(surface, color, (rect.left + radius, rect.top + radius), radius)
        pygame.draw.circle(surface, color, (rect.right - radius - 1, rect.top + radius), radius)
        pygame.draw.circle(surface, color, (rect.left + radius, rect.bottom - radius - 1), radius)
        pygame.draw.circle(surface, color, (rect.right - radius - 1, rect.bottom - radius - 1), radius)
        
        pygame.draw.rect(surface, color, (rect.left + radius, rect.top, 
                                         rect.width - radius * 2, rect.height))
        pygame.draw.rect(surface, color, (rect.left, rect.top + radius,
                                         rect.width, rect.height - radius * 2))

