"""
Kamera işleme sistemi (thread-safe buffer ve camera thread)
"""
import cv2
import threading
import time
import mediapipe as mp
from game.managers.config_manager import config
from game.utils.logger import logger

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=config.get('mediapipe', 'static_image_mode'),
    max_num_hands=config.get('mediapipe', 'max_num_hands'),
    min_detection_confidence=config.get('mediapipe', 'min_detection_confidence'),
    min_tracking_confidence=config.get('mediapipe', 'min_tracking_confidence')
)

CAMERA_FPS = config.get('display', 'camera_fps')


class CameraBuffer:
    """Thread-safe kamera frame buffer"""
    def __init__(self):
        self.lock = threading.Lock()
        self.frame = None
        self.hand_landmarks = None
        
    def update(self, frame, hand_landmarks):
        with self.lock:
            self.frame = frame.copy() if frame is not None else None
            self.hand_landmarks = hand_landmarks
            
    def get(self):
        with self.lock:
            return self.frame.copy() if self.frame is not None else None, self.hand_landmarks


def camera_thread(camera_buffer, cap, stop_event):
    """Kamera işleme thread'i"""
    while not stop_event.is_set():
        ret, frame = cap.read()
        if not ret:
            break
        
        if frame is None or frame.size == 0:
            continue
        
        try:
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            results = hands.process(frame_rgb)
            hand_landmarks = None
            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            camera_buffer.update(frame, hand_landmarks)
        except Exception as e:
            logger.debug(f"Kamera işleme hatası: {e}", exc_info=True)
        
        time.sleep(1/CAMERA_FPS)

