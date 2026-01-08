"""
Gesture smoothing sistemi (EMA filter)
"""
class GestureSmoother:
    """El hareketi pozisyonlarını yumuşatmak için smoothing filtresi
    
    MediaPipe çıktılarındaki gürültüyü azaltır ve daha akıcı kontrol sağlar.
    Exponential Moving Average (EMA) algoritması kullanır.
    """
    def __init__(self, alpha=0.7, min_movement_threshold=5):
        """
        Args:
            alpha: Smoothing faktörü (0-1 arası, yüksek = daha az smoothing)
            min_movement_threshold: Minimum hareket eşiği (piksel)
        """
        self.alpha = alpha
        self.min_movement_threshold = min_movement_threshold
        self.smoothed_x = None
        self.smoothed_y = None
        self.is_initialized = False
        
    def update(self, x, y):
        """Yeni pozisyon değerini alır ve smoothed değer döndürür
        
        Args:
            x: Ham x pozisyonu (0-1 normalized veya piksel)
            y: Ham y pozisyonu (0-1 normalized veya piksel)
            
        Returns:
            (smoothed_x, smoothed_y): Yumuşatılmış pozisyon değerleri
        """
        if not self.is_initialized:
            self.smoothed_x = x
            self.smoothed_y = y
            self.is_initialized = True
        else:
            self.smoothed_x = self.alpha * x + (1 - self.alpha) * self.smoothed_x
            self.smoothed_y = self.alpha * y + (1 - self.alpha) * self.smoothed_y
        
        return self.smoothed_x, self.smoothed_y
    
    def reset(self):
        """Smoothing durumunu sıfırla (oyun yeniden başladığında)"""
        self.smoothed_x = None
        self.smoothed_y = None
        self.is_initialized = False
    
    def get_smoothed(self):
        """Mevcut smoothed değerleri döndürür"""
        return self.smoothed_x, self.smoothed_y

