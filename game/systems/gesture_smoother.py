class GestureSmoother:
    def __init__(self, alpha=0.7, min_movement_threshold=5):
        self.alpha = alpha
        self.min_movement_threshold = min_movement_threshold
        self.smoothed_x = None
        self.smoothed_y = None
        self.is_initialized = False
        
    def update(self, x, y):
        if not self.is_initialized:
            self.smoothed_x = x
            self.smoothed_y = y
            self.is_initialized = True
        else:
            self.smoothed_x = self.alpha * x + (1 - self.alpha) * self.smoothed_x
            self.smoothed_y = self.alpha * y + (1 - self.alpha) * self.smoothed_y
        
        return self.smoothed_x, self.smoothed_y
    
    def reset(self):
        self.smoothed_x = None
        self.smoothed_y = None
        self.is_initialized = False
    
    def get_smoothed(self):
        return self.smoothed_x, self.smoothed_y

