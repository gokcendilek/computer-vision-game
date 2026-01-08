"""
Hand Gesture Game - Main Entry Point
"""
import sys
import cv2
import pygame
import threading

# Logger'ı konsola da yazdır (pygame başlatılmadan önce)
from game.utils.logger import GameLogger, logger
GameLogger.setup(log_level=logger.level, log_file='game.log', console_output=True)

# Print mesajlarını hemen göster
print("="*60, flush=True)
print("🎮 Hand Gesture Game - Modüller yükleniyor...", flush=True)
print("="*60, flush=True)

try:
    from game.game import Game
    from game.systems.camera_system import CameraBuffer, camera_thread
    from game.utils.constants import GameState
    from game.utils.game_constants import CAMERA_WIDTH, CAMERA_HEIGHT, FPS
    print("✅ Tüm modüller başarıyla yüklendi", flush=True)
except Exception as e:
    print(f"❌ Modül yükleme hatası: {e}", flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)

def main():
    try:
        # Logger mesajları pygame başlatılmadan önce görünsün
        print("\n" + "="*60, flush=True)
        print("🎮 Hand Gesture Game - Başlatılıyor...", flush=True)
        print("="*60 + "\n", flush=True)
        logger.info("Oyun başlatılıyor...")
        logger.info("Kamera açılıyor...")
        
        # Pygame başlatma (logger mesajlarından sonra)
        print("🔄 Pygame başlatılıyor...", flush=True)
        pygame.init()
        pygame.mixer.init()
        print("✅ Pygame başlatıldı", flush=True)
        
        # Kamera başlatma
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            logger.error("Kamera açılamadı!")
            logger.error("KAMERA İZNİ GEREKLİ!")
            logger.info("macOS'ta kamera izni vermeniz gerekiyor:")
            logger.info("1. Sistem Tercihleri > Güvenlik ve Gizlilik > Kamera")
            logger.info("2. Terminal veya Python uygulamasına izin verin")
            print("\n" + "="*60)
            print("⚠️  KAMERA İZNİ GEREKLİ!")
            print("="*60)
            print("\nmacOS'ta kamera izni vermeniz gerekiyor:")
            print("1. Sistem Tercihleri > Güvenlik ve Gizlilik > Kamera")
            print("2. Terminal veya Python uygulamasına izin verin")
            print("="*60 + "\n")
            sys.exit(1)
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        print("✅ Kamera açıldı", flush=True)
        
        # Thread-safe kamera buffer
        camera_buffer = CameraBuffer()
        stop_event = threading.Event()
        
        # Kamera thread'ini başlat
        print("🔄 Kamera thread başlatılıyor...", flush=True)
        cam_thread = threading.Thread(target=camera_thread, args=(camera_buffer, cap, stop_event), daemon=True)
        cam_thread.start()
        print("✅ Kamera thread başlatıldı", flush=True)
        
        logger.info("Oyun nesnesi oluşturuluyor...")
        print("🔄 Oyun nesnesi oluşturuluyor...", flush=True)
        game = Game()
        print("✅ Oyun nesnesi oluşturuldu", flush=True)
        running = True
        
        logger.info("Oyun başladı!")
        logger.info("Kontroller: Elinizi kameraya gösterin ve sağa-sola hareket ettirin.")
        logger.info("Çıkmak için ESC tuşuna basın.")
        print("\n" + "="*60, flush=True)
        print("✅ Oyun başladı!", flush=True)
        print("📹 Elinizi kameraya gösterin ve sağa-sola hareket ettirin.", flush=True)
        print("⌨️  Çıkmak için ESC tuşuna basın.", flush=True)
        print("="*60 + "\n", flush=True)
        
        while running:
            # Kamera frame'ini al
            frame, hand_landmarks = camera_buffer.get()
            
            if frame is not None:
                # El pozisyonunu oyuna aktar
                if hand_landmarks is not None and game.state == GameState.PLAYING:
                    game.handle_hand_gesture(hand_landmarks, frame.shape[1])
                
                # Kamera görüntüsünü oyuna aktar (draw içinde çizilecek)
                game.set_camera_frame(frame)
            
            # Oyun güncelleme ve çizim
            if game.state == GameState.PLAYING:
                game.update()
            game.draw()
            
            # Event kontrolü
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if game.state == GameState.MENU:
                        # Menü kontrolleri
                        menu_action = game.menu.handle_key(event.key)
                        if menu_action == 0:  # Başla
                            game.state = GameState.PLAYING
                            game.reset_game()
                        elif menu_action == 1:  # Ayarlar
                            game.state = GameState.SETTINGS
                            game.settings_menu.sound_enabled = game.sound_manager.sounds_enabled
                        elif menu_action == 2:  # Yüksek Skorlar
                            game.state = GameState.HIGH_SCORES
                        elif menu_action == 3:  # Çıkış
                            running = False
                    elif game.state == GameState.SETTINGS:
                        # Ayarlar kontrolleri
                        settings_action = game.settings_menu.handle_key(event.key)
                        if settings_action == 'back':
                            game.state = GameState.MENU
                    elif game.state == GameState.HIGH_SCORES:
                        # Yüksek skorlar kontrolleri
                        scores_action = game.high_scores_screen.handle_key(event.key)
                        if scores_action == 'back':
                            game.state = GameState.MENU
                    elif game.state == GameState.PLAYING:
                        if event.key == pygame.K_ESCAPE:
                            game.state = GameState.MENU
                        elif event.key == pygame.K_p:
                            game.paused = not game.paused
                            game.state = GameState.PAUSED if game.paused else GameState.PLAYING
                    elif game.state == GameState.PAUSED:
                        if event.key == pygame.K_p:
                            game.paused = False
                            game.state = GameState.PLAYING
                        elif event.key == pygame.K_ESCAPE:
                            game.state = GameState.MENU
                    elif game.state == GameState.GAME_OVER:
                        if event.key == pygame.K_r:
                            game.reset_game()
                            game.state = GameState.PLAYING
                        elif event.key == pygame.K_ESCAPE:
                            game.state = GameState.MENU
            
            game.clock.tick(FPS)
        
        # Temizlik
        logger.info("Oyun kapatılıyor...")
        stop_event.set()  # Kamera thread'ini durdur
        cap.release()
        cv2.destroyAllWindows()
        pygame.quit()
        logger.info("Oyun kapatıldı.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Oyun başlatılırken hata oluştu: {e}", exc_info=True)
        print(f"\n❌ HATA: {e}", flush=True)
        print("Detaylar için game.log dosyasına bakın.", flush=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
