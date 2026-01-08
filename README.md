# El Hareketi ile Uçak Oyunu ✈️

Kameradan el hareketlerinizi algılayarak kontrol edebileceğiniz profesyonel bir uçak oyunu.

**Versiyon:** 2.0 (Profesyonel)  
**Python:** 3.7+  
**Lisans:** Eğitim amaçlı
<img width="2770" height="1124" alt="image" src="https://github.com/user-attachments/assets/f7560eba-e11c-4f1a-af25-841deaf1f883" />

## Özellikler

### Temel Özellikler
-  MediaPipe ile gerçek zamanlı el algılama
- ✈️ El hareketleriyle uçak kontrolü (sağ-sol)
- 🔫 Otomatik ateş sistemi
- 👾 Çoklu düşman tipleri (normal, fast, zigzag, kamikaze, boss)
- 📊 Skor takibi ve seviye sistemi

### Gelişmiş Özellikler
- 💥 Parçacık efektleri ve animasyonlar
- ⚡ Güçlendirmeler (Kalkan, Hızlı Ateş, Çoklu Ateş)
- 🎵 Ses efektleri (ateş, patlama, güçlendirme) - Asset + programatik fallback
- 📈 Yüksek skor kaydı sistemi (JSON)
- 🎮 Menü sistemi (Başla, Ayarlar, Yüksek Skorlar)
- ⏸️ Pause özelliği
- 🧵 Threading ile optimize edilmiş kamera işleme

### Profesyonel Özellikler (v2.0)
- ⚙️ **Konfigürasyon Sistemi**: JSON tabanlı merkezi ayar yönetimi
- 🧪 **Test Suite**: 75+ unit test (pytest)
- 📦 **Asset Management**: Organize asset yapısı ve yönetimi
- 📝 **Logging Sistemi**: Detaylı log kaydı ve rotasyon
- 🎨 **Modern UI**: Gradient efektler, glow, shadow efektleri
- 🔄 **Gesture Smoothing**: EMA (Exponential Moving Average) filtresi ile akıcı kontrol
- 🏗️ **Modüler Mimari**: Profesyonel klasör yapısı (entities, managers, systems, ui, utils)

## Kurulum

1. Sanal ortam oluşturun (önerilir):
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# veya
venv\Scripts\activate  # Windows
```

2. Gerekli paketleri yükleyin:
```bash
pip install -r requirements.txt
```

### macOS Kamera İzni

macOS'ta ilk çalıştırmada kamera izni istenecektir. İzin vermek için:

1. **Sistem Tercihleri** > **Güvenlik ve Gizlilik** > **Kamera**
2. **Terminal** veya **Python** uygulamasına izin verin
3. Alternatif yol: **Sistem Tercihleri** > **Güvenlik ve Gizlilik** > **Gizlilik** > **Kamera**

İzin vermezseniz program "Kamera açılamadı!" hatası verecektir.

## Kullanım

Oyunu başlatmak için:
```bash
# Sanal ortamı aktif et
source venv/bin/activate

# Oyunu çalıştır
python main.py
```

### Nasıl Oynanır?

1. **Kamerayı açın**: Program başladığında web kameranız açılacak
2. **Elinizi gösterin**: Kameraya elinizi gösterin (tek el yeterli)
3. **Sağa-sola hareket ettirin**: İşaret parmağınızın pozisyonuna göre uçak hareket eder
4. **Düşmanları vurun**: Otomatik olarak ateş açılır, düşmanları vurarak skor kazanın
5. **Çarpışmaktan kaçının**: Düşmanlara çarpmamaya dikkat edin!

### Kontroller

**Menü:**
- **↑/↓**: Menüde gezinme
- **Enter**: Seçimi onayla
- **ESC**: Çıkış
<img width="1586" height="1186" alt="image" src="https://github.com/user-attachments/assets/0aa7f29b-c5d0-4f3c-97ab-395b9fd722f9" />

**Oyun:**
- **El Hareketleri**: Uçağı sağa-sola hareket ettir
- **P**: Duraklat/Devam
- **ESC**: Menüye dön
- **R**: Oyun bittiğinde yeniden başlat
<img width="1576" height="1096" alt="image" src="https://github.com/user-attachments/assets/2354f65d-17ae-4e8a-be01-30e0d9e9bf5a" />

## Konfigürasyon

Oyun ayarları `config.json` dosyasından yönetilir. Bu dosyayı düzenleyerek:
- Ekran boyutları ve FPS ayarları
- Oyun mekanikleri (düşman spawn hızı, güçlendirme süreleri)
- Oyuncu, düşman ve mermi özellikleri
- MediaPipe algılama hassasiyeti
- **Gesture Smoothing**: Smoothing faktörü (alpha) ve minimum hareket eşiği
- Parçacık efektleri sayıları

gibi ayarları değiştirebilirsiniz. Dosya bulunamazsa varsayılan değerler kullanılır.

### Gesture Smoothing Ayarları

`config.json` içinde `gesture_smoothing` bölümü:
```json
{
  "gesture_smoothing": {
    "enabled": true,
    "alpha": 0.85,
    "min_movement_threshold": 2
  }
}
```

- **alpha**: 0.3-0.5 = Daha fazla smoothing (daha stabil), 0.8-0.9 = Daha az smoothing (daha responsive, varsayılan: 0.85)
- **min_movement_threshold**: Küçük titreşimleri filtreler, gereksiz hareketleri önler (varsayılan: 2 piksel, daha hassas kontrol için)

## Asset'ler

Oyun asset'leri (ses dosyaları, görseller) `assets/` klasöründe saklanır. Asset yapısı:

```
assets/
├── sounds/          # Ses efektleri (.wav, .ogg)
├── images/          # Görseller (.png)
│   ├── sprites/     # Sprite'lar
│   ├── backgrounds/ # Arka planlar
│   └── ui/          # UI elemanları
└── fonts/           # Font dosyaları (opsiyonel)
```

### Ses Dosyaları

Ses dosyalarını `assets/sounds/` klasörüne ekleyin:
- `shoot.wav` - Ateş sesi
- `explosion.wav` - Patlama sesi
- `powerup.wav` - Güçlendirme sesi

Eğer ses dosyaları bulunamazsa, oyun programatik olarak ses üretir (fallback).

### Görseller

Görselleri `assets/images/sprites/` klasörüne ekleyin. Detaylar için `assets/README.md` dosyasına bakın.

## Teknik Detaylar

### Kullanılan Teknolojiler
- **MediaPipe Hands**: El pozisyonunu algılamak için (gerçek zamanlı hand tracking)
- **OpenCV**: Kamera görüntüsü işleme ve frame yakalama
- **Pygame**: Oyun motoru ve grafikler
- **NumPy**: Matematiksel işlemler ve parçacık sistemi
- **Threading**: Performans optimizasyonu için kamera işleme
- **JSON**: Yüksek skor kaydı ve konfigürasyon için veri saklama
- **pytest**: Unit test framework

### MediaPipe Entegrasyonu ve Oyun Mekaniği

**MediaPipe Hands Pipeline:**
1. **Frame Capture**: OpenCV ile kamera frame'i yakalanır (BGR format)
2. **Preprocessing**: Frame RGB'ye dönüştürülür ve yatay olarak çevrilir (mirror effect)
3. **Hand Detection**: MediaPipe Hands modeli ile el algılama yapılır
4. **Landmark Extraction**: 21 landmark noktası çıkarılır (bilek, parmaklar, eklemler)
5. **Position Mapping**: `INDEX_FINGER_TIP` landmark'ı kullanılarak el pozisyonu belirlenir
6. **Smoothing**: Exponential Moving Average (EMA) filtresi ile gürültü azaltılır
7. **Game Control**: Yumuşatılmış pozisyon oyun ekranına ölçeklenir ve oyuncu hareketi kontrol edilir

**MediaPipe Çıktılarının Oyun Mekaniğine Etkisi:**

- **Normalize Koordinatlar (0-1)**: MediaPipe, landmark pozisyonlarını normalize edilmiş koordinatlarda (0-1 arası) verir
- **Frame Width Mapping**: Normalize koordinatlar kamera frame genişliğine çarpılarak piksel koordinatlarına dönüştürülür
- **Game Width Scaling**: Piksel koordinatları oyun ekranı genişliğine ölçeklenir
- **Smoothing Filter**: EMA filtresi ile ani pozisyon değişiklikleri yumuşatılır, daha akıcı kontrol sağlanır
- **Minimum Threshold**: Küçük titreşimler filtrelenir (varsayılan 2 piksel), gereksiz hareketler önlenir

**Hata Toleransı:**
- **Gesture Smoothing**: MediaPipe çıktılarındaki gürültüyü azaltır (EMA filter, alpha=0.85)
- **Confidence Scores**: MediaPipe güven skorları ile düşük kaliteli algılamalar filtrelenebilir (min_detection_confidence: 0.6, min_tracking_confidence: 0.4)
- **Minimum Threshold**: Küçük titreşimler filtrelenir (2 piksel), gereksiz hareketler önlenir
- **Missing Hand Handling**: El algılanamazsa oyuncu pozisyonu korunur (son bilinen pozisyon)

**MediaPipe Config (config.json):**
```json
{
  "mediapipe": {
    "static_image_mode": false,
    "max_num_hands": 1,
    "min_detection_confidence": 0.6,
    "min_tracking_confidence": 0.4
  }
}
```

Detaylı teknik bilgi için `ARCHITECTURE.md` dosyasına bakın.

### Mimari Özellikler
- **Font Cache**: Performans iyileştirmesi için font cache sistemi
- **ConfigManager**: Merkezi konfigürasyon yönetimi (Singleton pattern)
- **AssetManager**: Asset yükleme ve yönetimi
- **GameLogger**: Merkezi logging sistemi (RotatingFileHandler)
- **CameraBuffer**: Thread-safe kamera frame buffer
- **GraphicsHelper**: Grafik yardımcı fonksiyonları (gradient, glow, shadow)
- **GestureSmoother**: Exponential Moving Average (EMA) tabanlı gesture filtering

### Performans Optimizasyonları

**Threading Kullanımı:**

**Avantajlar:**
- ✅ Kamera işleme ayrı bir thread'de çalışır (daemon thread, ~30 FPS)
- ✅ Ana oyun döngüsü bloklanmaz, 60 FPS korunur
- ✅ Thread-safe `CameraBuffer` ile veri paylaşımı
- ✅ MediaPipe C++ backend kullanır (Python GIL bypass)
- ✅ Basit implementasyon ve bakım kolaylığı
- ✅ Pygame ile uyumlu

**Dezavantajlar:**
- ❌ Python GIL nedeniyle CPU-bound işlemlerde gerçek paralellik yok
- ❌ Frame kopyalama gerekir (bellek kullanımı)
- ❌ Synchronization overhead (lock mekanizması)
- ❌ Thread debugging zorluğu

**Performans Metrikleri:**
- Kamera Thread: ~30 FPS
- Ana Thread (Oyun): ~60 FPS
- CPU Kullanımı: %20-40 (tek çekirdek)
- Gecikme: ~33ms (kamera FPS'den kaynaklı)

**Neden Threading?**
Bu proje için **Threading** en uygun seçenektir çünkü:
- MediaPipe C++ backend kullanır (GIL etkisi minimal)
- Kamera I/O blocking değil
- Basit ve bakımı kolay
- Pygame ile uyumlu
- Async ve Multiprocessing bu proje için gereksiz karmaşıklık

Detaylı karşılaştırma, performans analizi ve alternatif yaklaşımlar için `ARCHITECTURE.md` dosyasına bakın.

### Design Patterns
- **Singleton**: ConfigManager, GameLogger
- **State Machine**: GameState enum ile oyun durumları
- **Factory Pattern**: Enemy, PowerUp oluşturma (implicit)
- **Observer Pattern**: Event handling (pygame events)

## Sistem Gereksinimleri

- Python 3.7+
- Web kamerası
- İyi aydınlatma (el algılama için)

## Testler

Proje pytest ile test edilmiştir. Testleri çalıştırmak için:

```bash
# Test bağımlılıklarını yükle
pip install pytest pytest-cov

# Tüm testleri çalıştır
pytest

# Coverage raporu ile
pytest --cov=game --cov-report=html
```

Test dosyaları `tests/` klasöründe bulunur. Detaylı bilgi için `tests/README.md` dosyasına bakın.

## Logging

Oyun detaylı logging sistemi kullanır. Log dosyası `game.log` olarak kaydedilir.

### Log Seviyeleri:
- **DEBUG**: Detaylı hata ayıklama bilgileri
- **INFO**: Genel bilgilendirme mesajları
- **WARNING**: Uyarılar (asset yükleme hataları vb.)
- **ERROR**: Kritik hatalar

### Log Dosyası:
- Log dosyası otomatik olarak rotasyon yapar (max 5MB, 3 backup)
- Log dosyası `.gitignore` ile Git'ten hariç tutulur
- Konsol çıktısı da aktif (INFO seviyesi)

### Log Seviyesini Değiştirme:
Kodda `GameLogger.setup()` çağrısında `log_level` parametresini değiştirin:
```python
logger = GameLogger.setup(log_level=logging.DEBUG)  # Tüm loglar
logger = GameLogger.setup(log_level=logging.WARNING)  # Sadece uyarılar ve hatalar
```

## Proje Yapısı

```
computer_vision_gorsel5_/
├── main.py                     # Ana entry point
├── config.json                 # Oyun konfigürasyonu
├── requirements.txt            # Python bağımlılıkları
├── pytest.ini                  # Pytest yapılandırması
├── .gitignore                  # Git ignore kuralları
├── README.md                   # Bu dosya
├── ARCHITECTURE.md             # Mimari dokümantasyon
├── high_scores.json            # Skor kayıtları (otomatik oluşturulur, .gitignore'da)
├── game.log                    # Log dosyası (otomatik oluşturulur, .gitignore'da)
│
├── game/                       # Modüler oyun kodu
│   ├── __init__.py
│   ├── game.py                 # Ana Game class
│   │
│   ├── entities/               # Oyun varlıkları
│   │   ├── __init__.py
│   │   ├── player.py           # Player sınıfı
│   │   ├── bullet.py           # Bullet sınıfı
│   │   ├── enemy.py            # Enemy sınıfı
│   │   └── powerup.py          # PowerUp sınıfı
│   │
│   ├── managers/               # Yönetim sınıfları
│   │   ├── __init__.py
│   │   ├── config_manager.py   # Konfigürasyon yönetimi
│   │   ├── asset_manager.py    # Asset yönetimi
│   │   ├── sound_manager.py    # Ses yönetimi
│   │   └── high_score_manager.py  # Skor yönetimi
│   │
│   ├── systems/                # Sistem modülleri
│   │   ├── __init__.py
│   │   ├── particle_system.py   # Parçacık sistemi
│   │   ├── camera_system.py    # Kamera sistemi
│   │   └── gesture_smoother.py # Gesture smoothing
│   │
│   ├── ui/                     # UI bileşenleri
│   │   ├── __init__.py
│   │   ├── menu.py             # Ana menü
│   │   ├── settings_menu.py    # Ayarlar menüsü
│   │   └── high_scores_screen.py  # Yüksek skorlar ekranı
│   │
│   └── utils/                  # Yardımcı modüller
│       ├── __init__.py
│       ├── constants.py         # Sabitler ve enum'lar
│       ├── logger.py           # Logging sistemi
│       ├── graphics_helper.py   # Grafik yardımcıları
│       ├── font_cache.py       # Font cache
│       └── game_constants.py    # Oyun sabitleri (config'den)
│
├── assets/                     # Asset klasörü
│   ├── sounds/                 # Ses efektleri (.wav, .ogg)
│   ├── images/
│   │   ├── sprites/            # Sprite'lar (.png)
│   │   ├── backgrounds/        # Arka planlar
│   │   └── ui/                 # UI elemanları
│   └── fonts/                  # Font dosyaları (opsiyonel)
│
└── tests/                      # Test klasörü
    ├── test_config_manager.py      (8 test)
    ├── test_high_score_manager.py  (8 test)
    ├── test_player.py              (15 test)
    ├── test_bullet.py              (10 test)
    ├── test_enemy.py               (12 test)
    ├── test_powerup.py             (8 test)
    └── test_particle_system.py     (10 test)
```

## Dökümantasyon

- **README.md**: Ana proje dokümantasyonu (bu dosya)
- **ARCHITECTURE.md**: Detaylı mimari dokümantasyon, MediaPipe entegrasyonu, performans analizi
- **assets/README.md**: Asset kullanım kılavuzu
- **tests/README.md**: Test dokümantasyonu ve kullanım kılavuzu

## Sorun Giderme

### Kamera Açılmıyor
- macOS: Sistem Tercihleri > Güvenlik ve Gizlilik > Kamera izni verin
- Linux: Kamera izinlerini kontrol edin
- Windows: Kamera sürücülerini güncelleyin

### Ses Çalmıyor
- Ses dosyalarını `assets/sounds/` klasörüne ekleyin
- Ses efektleri kapalı olabilir (Ayarlar menüsünden kontrol edin)
- Programatik ses fallback otomatik çalışır

### Performans Sorunları
- FPS'i `config.json`'dan düşürebilirsiniz
- Parçacık sayısını azaltabilirsiniz (`particles.star_count`)
- Log seviyesini WARNING'e çıkarın

### Testler Çalışmıyor
- `pytest` ve `pytest-cov` yüklü olduğundan emin olun
- Virtual environment aktif olmalı
- `pytest.ini` dosyasının doğru yapılandırıldığından emin olun

## Notlar

- İyi aydınlatma altında daha iyi çalışır
- Elinizi kameraya net bir şekilde gösterin
- Arka planda karmaşık desenler algılamayı zorlaştırabilir
- Log dosyaları `game.log` olarak kaydedilir (otomatik rotasyon)
- Config dosyası yoksa varsayılan değerler kullanılır
- Asset dosyaları opsiyoneldir (fallback mekanizması var)

## Katkıda Bulunma

Bu proje eğitim amaçlıdır. İyileştirme önerileri için:
1. Kod kalitesini koruyun
2. Test coverage'ı artırın
3. Dokümantasyonu güncel tutun
4. Logging kullanın

## Lisans

Bu proje eğitim amaçlı geliştirilmiştir. Kullanılan kütüphanelerin kendi lisansları geçerlidir.
