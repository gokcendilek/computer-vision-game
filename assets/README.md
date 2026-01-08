# Assets Klasörü

Bu klasör oyun için kullanılan tüm asset'leri (ses dosyaları, görseller, fontlar vb.) içerir.

## Klasör Yapısı

```
assets/
├── sounds/          # Ses efektleri
│   ├── shoot.wav   # Ateş sesi
│   ├── explosion.wav  # Patlama sesi
│   └── powerup.wav    # Güçlendirme sesi
├── images/         # Görseller
│   ├── sprites/    # Sprite'lar
│   ├── backgrounds/ # Arka planlar
│   └── ui/         # UI elemanları
├── fonts/          # Font dosyaları (opsiyonel)
└── data/           # Diğer veri dosyaları
```

## Ses Dosyaları

Ses dosyaları `.wav` veya `.ogg` formatında olmalıdır. Pygame her iki formatı da destekler.

### Önerilen Ses Dosyaları:
- `shoot.wav` - Ateş sesi (kısa, keskin)
- `explosion.wav` - Patlama sesi (gürültülü, kısa)
- `powerup.wav` - Güçlendirme sesi (yükselen ton)
- `background_music.ogg` - Arka plan müziği (opsiyonel)

## Görseller

Görseller `.png` formatında olmalıdır (şeffaflık desteği için).

### Sprite'lar:
- `player.png` - Oyuncu sprite'ı (50x50 piksel önerilir)
- `enemy_normal.png` - Normal düşman (45x45 piksel)
- `enemy_fast.png` - Hızlı düşman (40x40 piksel)
- `enemy_boss.png` - Boss düşman (70x70 piksel)
- `enemy_zigzag.png` - Zigzag düşman (40x40 piksel)
- `enemy_kamikaze.png` - Kamikaze düşman (40x40 piksel)
- `bullet.png` - Mermi sprite'ı (5x15 piksel)
- `powerup_shield.png` - Kalkan güçlendirmesi (30x30 piksel)
- `powerup_rapid_fire.png` - Hızlı ateş güçlendirmesi (30x30 piksel)
- `powerup_multi_shot.png` - Çoklu atış güçlendirmesi (30x30 piksel)

**Not:** Sprite boyutları config.json'dan yönetilir. Görsel boyutları config'deki değerlerle uyumlu olmalıdır.

## Kullanım

Asset'ler `AssetManager` sınıfı aracılığıyla otomatik olarak yüklenir. Oyun başladığında `Game` sınıfı `AssetManager`'ı başlatır.

### Programatik Kullanım

```python
# AssetManager otomatik başlatılır
asset_manager = AssetManager()

# Ses dosyası kontrolü ve kullanımı
if asset_manager.has_sound('shoot'):
    sound = asset_manager.get_sound('shoot')
    sound.play()

# Görsel kontrolü ve kullanımı
if asset_manager.has_image('player'):
    player_sprite = asset_manager.get_image('player')
    screen.blit(player_sprite, (x, y))
```

### Fallback Mekanizması

Eğer asset dosyaları bulunamazsa:
- **Sesler**: Programatik olarak oluşturulur (generate_beep, generate_noise)
- **Görseller**: Kod içinde çizilir (mevcut sistem)
- Oyun normal şekilde devam eder

### Asset Yükleme Sırası

1. Oyun başlatıldığında `AssetManager` oluşturulur
2. `assets/sounds/` klasöründeki ses dosyaları yüklenir
3. `assets/images/sprites/` klasöründeki sprite'lar yüklenir
4. `assets/images/backgrounds/` klasöründeki arka planlar yüklenir
5. Yüklenemeyen asset'ler için uyarı loglanır (oyun devam eder)

## Asset Formatları

### Ses Dosyaları
- **Desteklenen Formatlar**: `.wav`, `.ogg`
- **Önerilen Format**: `.wav` (daha iyi uyumluluk)
- **Önerilen Özellikler**:
  - Sample Rate: 22050 Hz veya 44100 Hz
  - Bit Depth: 16-bit
  - Channels: Mono veya Stereo
  - Süre: Kısa efektler (0.1-0.5 saniye)

### Görsel Dosyaları
- **Desteklenen Format**: `.png` (şeffaflık desteği için)
- **Önerilen Özellikler**:
  - Format: PNG-24 veya PNG-32 (alpha channel)
  - Renk Modu: RGB
  - Boyutlar: Config.json'daki değerlerle uyumlu

## Asset Kaynakları

### Ücretsiz Ses Kaynakları
- **freesound.org**: Ücretsiz ses efektleri (Creative Commons)
- **opengameart.org**: Oyun için ses efektleri
- **mixkit.co**: Ücretsiz ses efektleri

### Ücretsiz Görsel Kaynakları
- **opengameart.org**: Oyun sprite'ları ve görselleri
- **itch.io**: Ücretsiz oyun asset'leri
- **kenney.nl**: Ücretsiz oyun asset paketleri

## Notlar

- Asset dosyaları Git'e eklenmeyebilir (büyük dosyalar için `.gitignore` kullanın)
- Asset'ler opsiyoneldir - oyun asset olmadan da çalışır
- Yüklenemeyen asset'ler için uyarılar `game.log` dosyasına kaydedilir
- Asset boyutlarını küçük tutun (performans için)
- Sprite'lar için şeffaf arka plan kullanın (PNG alpha channel)



