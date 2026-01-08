# Mimari Dokümantasyon

## Genel Bakış

Bu dokümantasyon, El Hareketi ile Uçak Oyunu projesinin teknik mimarisini, MediaPipe entegrasyonunu, performans optimizasyonlarını ve sistem tasarımını detaylı olarak açıklar.

## Mimari Diyagram

### Sistem Mimarisi (Thread Yapısı)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         MAIN THREAD (60 FPS)                            │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    Game Loop (pygame.time.Clock)                │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │   │
│  │  │   Update     │  │    Draw      │  │   Events     │          │   │
│  │  │  - Player    │  │  - Sprites   │  │  - Keyboard  │          │   │
│  │  │  - Enemies   │  │  - Particles │  │  - Gestures  │          │   │
│  │  │  - Bullets   │  │  - UI        │  │  - Menu      │          │   │
│  │  │  - Collision │  │  - Camera    │  │              │          │   │
│  │  │  - PowerUps  │  │  - HUD       │  │              │          │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘          │   │
│  │                                                                 │   │
│  │  CameraBuffer.get() ← Thread-safe veri okuma                   │   │
│  │  handle_hand_gesture() ← Smoothing + Movement                  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                          ↕ threading.Lock()                              │
│                    ┌──────────────────────┐                             │
│                    │   CameraBuffer       │                             │
│                    │  (Thread-Safe)       │                             │
│                    │  - frame            │                             │
│                    │  - hand_landmarks   │                             │
│                    └──────────────────────┘                             │
└─────────────────────────────────────────────────────────────────────────┘
                              ↕ threading.Lock()
┌─────────────────────────────────────────────────────────────────────────┐
│                    CAMERA THREAD (Daemon, 30 FPS)                        │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │              Camera Processing Loop                              │   │
│  │  while not stop_event.is_set():                                 │   │
│  │    1. cap.read() → BGR Frame                                    │   │
│  │    2. cv2.flip(frame, 1) → Mirror effect                        │   │
│  │    3. cv2.cvtColor(BGR2RGB) → RGB Frame                         │   │
│  │    4. hands.process(rgb_frame) → MediaPipe Results             │   │
│  │    5. Extract HandLandmarks (21 points)                         │   │
│  │    6. CameraBuffer.update(frame, landmarks) ← Thread-safe yazma │   │
│  │    7. time.sleep(1/30) → 30 FPS kontrolü                        │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

### MediaPipe Pipeline ve Veri Dönüşümü

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    MediaPipe Hands Pipeline                             │
│                                                                         │
│  Input: RGB Frame (640x480)                                            │
│    ↓                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │ Hand Detection (CNN Model)                                    │     │
│  │ - min_detection_confidence: 0.7                              │     │
│  │ - max_num_hands: 1                                            │     │
│  └──────────────────────────────────────────────────────────────┘     │
│    ↓                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │ Hand Landmarks Extraction (21 points)                         │     │
│  │                                                               │     │
│  │  0: WRIST                                                     │     │
│  │  1-4: THUMB                                                   │     │
│  │  5-8: INDEX_FINGER ← KULLANILAN                              │     │
│  │      └─ 8: INDEX_FINGER_TIP ← ANA KONTROL NOKTASI            │     │
│  │  9-12: MIDDLE_FINGER                                          │     │
│  │  13-16: RING_FINGER                                           │     │
│  │  17-20: PINKY                                                 │     │
│  │                                                               │     │
│  │  Her landmark: (x, y, z) normalized (0.0-1.0)               │     │
│  └──────────────────────────────────────────────────────────────┘     │
│    ↓                                                                    │
│  Extract: index_tip.x (normalized: 0.0-1.0)                           │
│    ↓                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │ GestureSmoother (EMA Filter)                                  │     │
│  │                                                               │     │
│  │  smoothed_x = α * new_x + (1-α) * old_smoothed_x            │     │
│  │  α = 0.7 (config.json)                                       │     │
│  │                                                               │     │
│  │  Örnek:                                                       │     │
│  │  Input:  0.3 → 0.5 → 0.7 (gürültülü)                        │     │
│  │  Output: 0.3 → 0.38 → 0.51 → 0.63 (yumuşatılmış)            │     │
│  └──────────────────────────────────────────────────────────────┘     │
│    ↓                                                                    │
│  Scale: target_x = smoothed_x * GAME_WIDTH (800px)                      │
│    ↓                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │ Movement Threshold Check                                      │     │
│  │                                                               │     │
│  │  if |target_x - player.x| > min_movement_threshold (5px):    │     │
│  │      if target_x < player.x: move_left()                     │     │
│  │      elif target_x > player.x: move_right()                  │     │
│  └──────────────────────────────────────────────────────────────┘     │
│    ↓                                                                    │
│  Player Movement Control                                                │
└─────────────────────────────────────────────────────────────────────────┘
```

### Modüler Yapı (Klasör Organizasyonu)

```
game/
├── __init__.py
├── game.py                    # Ana Game sınıfı (orchestration)
│
├── entities/                  # Oyun varlıkları
│   ├── __init__.py
│   ├── player.py             # Oyuncu (uçak)
│   ├── enemy.py              # Düşmanlar (5 tip)
│   ├── bullet.py             # Mermiler
│   └── powerup.py            # Güçlendirmeler
│
├── managers/                  # Yönetim sınıfları
│   ├── __init__.py
│   ├── config_manager.py     # Config yönetimi (Singleton)
│   ├── asset_manager.py      # Asset yükleme
│   ├── sound_manager.py      # Ses efektleri
│   └── high_score_manager.py # Yüksek skor kayıtları
│
├── systems/                   # Sistem bileşenleri
│   ├── __init__.py
│   ├── camera_system.py      # Kamera thread + buffer
│   ├── gesture_smoother.py   # EMA smoothing filtresi
│   └── particle_system.py    # Parçacık efektleri
│
├── ui/                        # Kullanıcı arayüzü
│   ├── __init__.py
│   ├── menu.py               # Ana menü
│   ├── settings_menu.py      # Ayarlar menüsü
│   └── high_scores_screen.py # Yüksek skorlar ekranı
│
└── utils/                     # Yardımcı araçlar
    ├── __init__.py
    ├── constants.py          # Renkler, GameState enum
    ├── game_constants.py     # Config'den yüklenen sabitler
    ├── logger.py             # Logging sistemi (Singleton)
    ├── graphics_helper.py    # Grafik yardımcıları
    └── font_cache.py         # Font cache
```

## Sistem Bileşenleri

### 1. Game Loop (Ana Thread)

**Sorumluluklar:**
- Oyun durumu yönetimi (Menu, Playing, Paused, Game Over)
- Oyuncu, düşman, mermi güncellemeleri
- Çarpışma tespiti
- Render işlemleri (Pygame)
- Kullanıcı girdileri (klavye, gesture)

**Performans:**
- 60 FPS hedefi (config.json'dan ayarlanabilir)
- Frame-based timing (pygame.time.Clock)

### 2. Camera Thread (Daemon Thread)

**Sorumluluklar:**
- Kamera frame'lerini okuma
- MediaPipe işleme
- Hand landmark çıkarımı
- Thread-safe buffer'a yazma

**Performans:**
- 30 FPS kamera işleme (config.json'dan ayarlanabilir)
- Daemon thread (ana thread sonlandığında otomatik kapanır)
- Exception handling ile hata toleransı

### 3. CameraBuffer (Thread-Safe)

**Sorumluluklar:**
- Thread-safe frame ve landmark saklama
- Lock mekanizması ile race condition önleme
- Copy-on-read ile veri bütünlüğü

**Thread Safety:**
```python
class CameraBuffer:
    def __init__(self):
        self.lock = threading.Lock()  # Mutex lock
        
    def update(self, frame, hand_landmarks):
        with self.lock:  # Critical section
            self.frame = frame.copy()
            self.hand_landmarks = hand_landmarks
```

### 4. GestureSmoother (Smoothing Filter)

**Algoritma:** Exponential Moving Average (EMA)

**Formül:**
```
smoothed_value = α * new_value + (1 - α) * old_smoothed_value
```

**Parametreler:**
- `alpha` (0-1): Smoothing faktörü
  - Yüksek (0.8-0.9): Daha az smoothing, daha responsive
  - Düşük (0.3-0.5): Daha fazla smoothing, daha stabil
  - Varsayılan: 0.7 (dengeli)

**Faydaları:**
- MediaPipe gürültüsünü azaltır
- Daha akıcı kontrol deneyimi
- Minimum hareket eşiği ile gereksiz hareketleri filtreler

**Kullanım:**
```python
smoother = GestureSmoother(alpha=0.7, min_movement_threshold=5)
smoothed_x, smoothed_y = smoother.update(raw_x, raw_y)
```

## MediaPipe Entegrasyonu

### MediaPipe Hands Pipeline

MediaPipe Hands, gerçek zamanlı el algılama ve landmark çıkarımı için kullanılır.

**Yapılandırma (config.json):**
```json
{
  "mediapipe": {
    "static_image_mode": false,        // Video modu (gerçek zamanlı)
    "max_num_hands": 1,                // Maksimum el sayısı
    "min_detection_confidence": 0.7,    // Algılama güven eşiği
    "min_tracking_confidence": 0.5     // Takip güven eşiği
  }
}
```

### Hand Landmarks

MediaPipe, her el için 21 landmark noktası sağlar:

```
Landmark İndeksleri:
0: WRIST (Bilek)
1-4: THUMB (Başparmak)
5-8: INDEX_FINGER (İşaret parmağı)
9-12: MIDDLE_FINGER (Orta parmak)
13-16: RING_FINGER (Yüzük parmağı)
17-20: PINKY (Serçe parmak)
```

**Oyun İçin Kullanım:**
- `INDEX_FINGER_TIP` (8): Oyuncu pozisyonu kontrolü için kullanılır
- Normalize koordinatlar (0-1 arası) oyun ekranına ölçeklenir

### MediaPipe Çıktılarının Oyun Mekaniğine Etkisi

MediaPipe Hands, gerçek zamanlı el algılama ve 21 landmark noktası çıkarımı yapar. Bu çıktılar oyun mekaniğine şu şekilde dönüştürülür:

**1. Veri Akışı ve Dönüşüm Süreci:**
```
┌─────────────────────────────────────────────────────────────┐
│ 1. KAMERA FRAME (BGR, 640x480)                             │
│    ↓ cv2.cvtColor(BGR2RGB)                                  │
│ 2. RGB FRAME                                                │
│    ↓ MediaPipe Hands.process()                              │
│ 3. HAND LANDMARKS (21 nokta, normalized 0-1 koordinatlar) │
│    ├─ WRIST (0)                                             │
│    ├─ THUMB (1-4)                                           │
│    ├─ INDEX_FINGER (5-8) ← KULLANILAN                      │
│    │   └─ INDEX_FINGER_TIP (8) ← ANA KONTROL NOKTASI       │
│    ├─ MIDDLE_FINGER (9-12)                                  │
│    ├─ RING_FINGER (13-16)                                   │
│    └─ PINKY (17-20)                                         │
│    ↓ index_tip.x (normalized: 0.0-1.0)                      │
│ 4. HAM POZİSYON (0.0 = sol, 1.0 = sağ)                     │
│    ↓ GestureSmoother.update() - EMA Filter                 │
│ 5. SMOOTHED POZİSYON (gürültü azaltılmış)                  │
│    ↓ target_x = smoothed_x * GAME_WIDTH                    │
│ 6. OYUN KOORDİNATI (0-800 piksel)                          │
│    ↓ Movement Threshold Check (5 piksel)                    │
│ 7. OYUNCU HAREKETİ (move_left/move_right)                  │
└─────────────────────────────────────────────────────────────┘
```

**2. Teknik Detaylar:**

**MediaPipe Landmark Çıkarımı:**
- **Giriş:** RGB frame (640x480)
- **İşlem Süresi:** ~10-30ms per frame (CPU/GPU'ya bağlı)
- **Çıktı:** 21 landmark noktası, her biri (x, y, z) koordinatları ile
- **Koordinat Sistemi:** Normalized (0.0-1.0), kamera frame'ine göre
- **Kullanılan Landmark:** `INDEX_FINGER_TIP` (indeks 8)

**Gesture Smoothing (EMA Filter):**
```python
# Exponential Moving Average formülü
smoothed_x = α * new_x + (1 - α) * old_smoothed_x

# Örnek:
# α = 0.7 (config.json'dan)
# Yeni pozisyon: 0.5
# Eski smoothed: 0.3
# Sonuç: 0.7 * 0.5 + 0.3 * 0.3 = 0.35 + 0.09 = 0.44
```

**Smoothing Parametreleri:**
- **alpha (0.7 varsayılan):**
  - **0.3-0.5:** Daha fazla smoothing → Daha stabil, daha az responsive
  - **0.7:** Dengeli (önerilen)
  - **0.8-0.9:** Daha az smoothing → Daha responsive, daha gürültülü
- **min_movement_threshold (5 piksel):**
  - Küçük titreşimleri filtreler
  - Gereksiz hareketleri önler
  - Performans optimizasyonu sağlar

**3. Oyun Mekaniğine Etkisi:**

**Pozisyon Kontrolü:**
- MediaPipe çıktısı → Smoothing → Oyun koordinatı → Oyuncu hareketi
- **Gecikme:** ~33ms (kamera FPS) + ~1ms (smoothing) = ~34ms toplam
- **Hassasiyet:** 5 piksel minimum hareket eşiği ile optimize edilmiş

**Hata Toleransı Mekanizmaları:**
1. **Smoothing (EMA):** Gürültülü pozisyon verilerini yumuşatır
2. **Minimum Threshold:** Küçük titreşimleri filtreler (5 piksel)
3. **Confidence Scores:** MediaPipe güven skorları (min_detection_confidence: 0.7)
4. **Null Check:** El algılanamazsa hareket yapılmaz (graceful degradation)

**Performans Etkisi:**
- **MediaPipe İşleme:** ~10-30ms per frame (CPU/GPU'ya bağlı)
- **Smoothing:** O(1) zaman karmaşıklığı, ~0.001ms overhead
- **Threading:** Ana oyun döngüsü (60 FPS) bloklanmaz
- **Toplam Gecikme:** ~34ms (kullanıcı deneyimini etkilemez)

**4. Örnek Senaryo:**

```
Kullanıcı elini sağa hareket ettirir:
1. MediaPipe: index_tip.x = 0.3 → 0.5 → 0.7 (gürültülü)
2. Smoothing: 0.3 → 0.38 → 0.51 → 0.63 (yumuşatılmış)
3. Oyun: 240px → 304px → 408px → 504px
4. Threshold: |504 - 408| = 96px > 5px → Hareket yapılır
5. Sonuç: Oyuncu sağa hareket eder
```

**5. Optimizasyon Önerileri:**

- **Daha yüksek alpha (0.8-0.9):** Daha responsive kontrol (gürültü artabilir)
- **Daha düşük alpha (0.3-0.5):** Daha stabil kontrol (daha yavaş tepki)
- **Threshold artırma (10-15px):** Daha az hassas, daha stabil
- **Threshold azaltma (2-3px):** Daha hassas, daha gürültülü

## Performans Optimizasyonları

### Threading vs Async vs Multiprocessing Karşılaştırması

#### 1. Threading (Mevcut Implementasyon)

**Avantajlar:**
- ✅ Basit implementasyon
- ✅ Paylaşılan bellek (frame kopyalama gerekir)
- ✅ Düşük overhead
- ✅ Pygame ile uyumlu (GIL etkisi minimal)

**Dezavantajlar:**
- ❌ Python GIL (Global Interpreter Lock) sınırlaması
- ❌ CPU-bound işlemlerde verimsiz

**Kullanım Senaryosu:**
- I/O-bound işlemler (kamera okuma)
- MediaPipe işleme (C++ backend, GIL bypass)
- Thread-safe buffer ile veri paylaşımı

**Performans:**
- Kamera thread: ~30 FPS
- Ana thread: ~60 FPS
- Toplam CPU kullanımı: %20-40 (tek çekirdek)

#### 2. Async/Await (Alternatif)

**Avantajlar:**
- ✅ Çok sayıda concurrent işlem için verimli
- ✅ Event loop tabanlı, hafif

**Dezavantajlar:**
- ❌ MediaPipe blocking işlem (async uyumsuz)
- ❌ Pygame event loop ile uyumsuzluk
- ❌ Kamera I/O için uygun değil

**Kullanım Senaryosu:**
- Network I/O
- Çok sayıda küçük async task
- **Bu proje için uygun değil**

#### 3. Multiprocessing (Alternatif)

**Avantajlar:**
- ✅ Gerçek paralel işleme (GIL bypass)
- ✅ CPU-bound işlemler için ideal

**Dezavantajlar:**
- ❌ Yüksek bellek overhead (process isolation)
- ❌ Frame serialization gerekir (pickle)
- ❌ Büyük frame'ler için yavaş (IPC overhead)
- ❌ Pygame ile uyumsuzluk (process isolation)

**Kullanım Senaryosu:**
- Ağır CPU-bound işlemler
- Machine learning inference (büyük modeller)
- **Bu proje için gereksiz (MediaPipe zaten C++ backend)**

**Performans Karşılaştırması (Tahmini):**

| Yöntem | Kamera FPS | Oyun FPS | CPU Kullanımı | Bellek | Uygulama Kolaylığı |
|--------|-----------|----------|---------------|--------|-------------------|
| **Threading** | 30 | 60 | Orta | Düşük | ⭐⭐⭐⭐⭐ |
| Async | N/A | 60 | Düşük | Düşük | ⭐⭐ |
| Multiprocessing | 25-30 | 60 | Yüksek | Yüksek | ⭐⭐ |

**Sonuç:** Threading, bu proje için en uygun seçenektir çünkü:
1. MediaPipe C++ backend kullanır (GIL bypass)
2. Kamera I/O blocking değil (cv2.VideoCapture)
3. Basit ve bakımı kolay
4. Pygame ile uyumlu

### Diğer Optimizasyonlar

**1. Font Caching:**
- Pygame font'ları cache'lenir (tekrar yükleme önlenir)

**2. Surface Caching:**
- Kamera frame'leri Pygame Surface'e dönüştürülür ve cache'lenir

**3. Particle System:**
- Verimli parçacık yönetimi (dead particle cleanup)
- Config'den parçacık sayısı kontrolü

**4. Config-based Tuning:**
- FPS, parçacık sayısı, smoothing parametreleri runtime'da ayarlanabilir

## Veri Akışı

```
┌─────────────┐
│   Camera    │
└──────┬──────┘
       │ Frame (BGR)
       ↓
┌──────────────────┐
│  Camera Thread   │
│  - cv2.flip()    │
│  - BGR2RGB       │
└──────┬───────────┘
       │ RGB Frame
       ↓
┌──────────────────┐
│  MediaPipe       │
│  Hands.process() │
└──────┬───────────┘
       │ HandLandmarks
       ↓
┌──────────────────┐
│  CameraBuffer    │
│  (Thread-Safe)   │
└──────┬───────────┘
       │
       ↓
┌──────────────────┐
│  Main Thread     │
│  - Get landmarks │
│  - Smoothing     │
│  - Player move   │
└──────────────────┘
```

## Güvenlik ve Hata Toleransı

### Exception Handling

**Camera Thread:**
```python
try:
    # MediaPipe processing
except Exception as e:
    logger.debug(f"Kamera işleme hatası: {e}", exc_info=True)
    # Thread devam eder, oyun çökmez
```

**Asset Loading:**
- Asset dosyaları bulunamazsa fallback mekanizması
- Programmatic sound generation
- Varsayılan görseller

**Config Loading:**
- Config dosyası yoksa varsayılan değerler
- JSON parse hatalarında graceful degradation

## Test Edilebilirlik

### Mocking Stratejisi

**Test Dosyalarında:**
- Pygame mock'lanır (grafik ortamı gerektirmez)
- MediaPipe mock'lanır (kamera gerektirmez)
- Thread-safe testler için proper synchronization

**Test Coverage:**
- Unit tests: Game logic, config, managers
- Integration tests: Camera buffer, gesture smoothing
- Mock-based: Pygame, MediaPipe dependencies

## Gelecek İyileştirmeler

### Potansiyel Optimizasyonlar

1. **GPU Acceleration:**
   - MediaPipe GPU backend kullanımı
   - Pygame OpenGL rendering

2. **Advanced Smoothing:**
   - Kalman Filter (daha gelişmiş smoothing)
   - Velocity-based prediction

3. **Multi-hand Support:**
   - İki el ile kontrol (çoklu gesture)
   - Config'den aktifleştirilebilir

4. **Performance Profiling:**
   - cProfile entegrasyonu
   - Frame time monitoring

5. **Network Multiplayer:**
   - Async network I/O için async kullanımı
   - WebSocket ile real-time multiplayer

## Kaynaklar

- [MediaPipe Hands Documentation](https://google.github.io/mediapipe/solutions/hands)
- [Pygame Documentation](https://www.pygame.org/docs/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [Python Threading Best Practices](https://docs.python.org/3/library/threading.html)

