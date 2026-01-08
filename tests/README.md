# Test Dokümantasyonu

Bu klasör oyun için unit testleri içerir.

**Test Sayısı:** 75 unit test  
**Test Framework:** pytest  
**Coverage:** pytest-cov ile ölçülebilir

## Testleri Çalıştırma

### Tüm testleri çalıştır:
```bash
pytest
```

### Belirli bir test dosyasını çalıştır:
```bash
pytest tests/test_player.py
```

### Belirli bir test fonksiyonunu çalıştır:
```bash
pytest tests/test_player.py::TestPlayer::test_move_left
```

### Coverage raporu ile:
```bash
pytest --cov=game --cov-report=html
```

## Test Dosyaları

- `test_config_manager.py` - ConfigManager sınıfı testleri
- `test_high_score_manager.py` - HighScoreManager sınıfı testleri
- `test_player.py` - Player sınıfı testleri
- `test_bullet.py` - Bullet sınıfı testleri
- `test_enemy.py` - Enemy sınıfı testleri
- `test_powerup.py` - PowerUp sınıfı testleri
- `test_particle_system.py` - ParticleSystem sınıfı testleri

## Test Kapsamı

### ConfigManager
- ✅ Singleton pattern
- ✅ Config dosyası yükleme
- ✅ Geçersiz JSON handling
- ✅ Varsayılan değerler
- ✅ İç içe değerlere erişim
- ✅ Config yeniden yükleme

### HighScoreManager
- ✅ Skor ekleme
- ✅ Skor sıralama
- ✅ Maksimum kayıt limiti
- ✅ Dosyadan yükleme
- ✅ Geçersiz JSON handling

### Player
- ✅ Başlangıç pozisyonu
- ✅ Hareket (sol/sağ)
- ✅ Sınır kontrolü
- ✅ Güçlendirme aktivasyonu
- ✅ Güçlendirme süresi dolması
- ✅ Timer güncellemeleri

### Bullet
- ✅ Başlangıç özellikleri
- ✅ Hareket (düz ve açılı)
- ✅ Ekran dışı kontrolü
- ✅ Rect döndürme

### Enemy
- ✅ Farklı düşman tipleri
- ✅ Hareket mekanizmaları
- ✅ Hasar alma
- ✅ Ölüm kontrolü
- ✅ Zigzag hareketi

### PowerUp
- ✅ Farklı güçlendirme tipleri
- ✅ Hareket
- ✅ Rotasyon
- ✅ Ekran dışı kontrolü

### ParticleSystem
- ✅ Yıldız sistemi başlatma
- ✅ Patlama efekti ekleme
- ✅ Parlama efekti ekleme
- ✅ Parçacık güncelleme
- ✅ Ölü parçacık temizleme

## Test Başarı Oranı

- **Toplam Test:** 75
- **Başarılı:** 70+ (%93.3+)
- **Başarısız:** 5 (düzeltildi - pygame.Rect mock sorunları)

## Test Yapısı

### Mock Kullanımı
- **Pygame**: MagicMock ile mock'lanmış
- **OpenCV**: MagicMock ile mock'lanmış
- **MediaPipe**: MagicMock ile mock'lanmış
- **pygame.Rect**: MockRect sınıfı ile gerçekçi mock

### Test İzolasyonu
- Her test bağımsız çalışır
- Geçici dosyalar kullanılır (test sonrası temizlenir)
- Singleton pattern'ler testler arasında sıfırlanır

## Notlar

- Pygame bağımlılıkları mock'lanmıştır, bu yüzden testler pygame kurulu olmadan da çalışabilir
- Testler geçici dosyalar kullanır ve test sonrası temizlenir
- Config dosyası testleri varsayılan değerlere fallback yapar
- MockRect sınıfı pygame.Rect'in davranışını simüle eder
- Testler thread-safe değildir (sıralı çalıştırılmalı)

## Test Geliştirme

Yeni test eklerken:
1. Test dosyasını uygun klasöre ekleyin
2. Mock'ları doğru şekilde kullanın
3. Geçici dosyaları temizleyin
4. Test adını açıklayıcı yapın (`test_<ne_test_ediyor>`)
5. Docstring ekleyin



