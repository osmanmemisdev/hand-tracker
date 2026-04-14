# ✋ AI Hand Tracker PRO v2.2

Webcam üzerinden yapay zeka destekli el takibi, jest tanıma, fare kontrolü, sunum yönetimi, ses ayarlama ve havada çizim uygulaması.

## 🎯 Özellikler

### 🖱️ Normal Mod — Fare Kontrolü
- İşaret parmağıyla fare hareketi (smooth interpolation)
- Başparmak + işaret yaklaştırma ile tıklama
- Barış işareti ile sayfa kaydırma (scroll)

### 🎬 Sunum Modu — Slayt Kontrolü
- **1 parmak (işaret)** → Önceki slayt
- **2 parmak (barış)** → Sonraki slayt
- **Başparmak** → Lazer pointer
- **Açık el / Yumruk** → Duraklat
- Slayt sayacı, süre takibi ve istatistik paneli
- PowerPoint, Google Slides, PDF ile çalışır

### 🎨 Air Drawing — Havada Çizim
- 7 farklı renk (beyaz, kırmızı, yeşil, mavi, sarı, mor, turuncu)
- Ayarlanabilir çizgi kalınlığı
- Silgi modu
- Çizimi PNG olarak kaydetme

### 🔊 Ses Kontrolü
- Başparmak + işaret parmağı mesafesi ile ses ayarlama
- Görsel ses barı göstergesi
- Parmakları birleştirme ile mute

### 🤖 ML Jest Tanıma (Opsiyonel)
- Kendi veri setinle özel jestler eğitebilme
- Random Forest ve Gradient Boosting model karşılaştırması
- Cross-validation ile doğruluk raporu

## 🛠️ Teknolojiler

| Teknoloji | Kullanım |
|-----------|----------|
| Python 3.11 | Ana dil |
| OpenCV | Kamera ve görüntü işleme |
| MediaPipe | El algılama (21 landmark) |
| scikit-learn | ML model eğitimi |
| PyAutoGUI | Fare, klavye ve sunum kontrolü |
| pycaw | Windows ses kontrolü |
| NumPy / Pandas | Veri işleme |

## 🚀 Kurulum

```bash
# Repoyu klonla
git clone https://github.com/osmanmemisdev/hand-tracker.git
cd hand-tracker

# Kütüphaneleri kur (Python 3.11 önerilir)
py -3.11 -m pip install -r requirements.txt

# Çalıştır
py -3.11 hand_tracker.py
```

## 🎮 Kontroller

| Tuş | İşlev |
|-----|-------|
| `m` | Mod değiştir (Normal → Drawing → Volume → Sunum) |
| `p` | Direkt sunum moduna geç |
| `r` | Renk değiştir (Drawing modunda) |
| `e` | Silgi modu aç/kapa |
| `c` | Çizimi temizle |
| `s` | Çizimi PNG olarak kaydet |
| `+/-` | Çizgi kalınlığı ayarla |
| `q` | Çıkış |

## 🎬 Sunum Modu Kullanımı

1. PowerPoint sunumunu aç ve `F5` ile başlat
2. `py -3.11 hand_tracker.py` çalıştır
3. `p` tuşuna bas → sunum modu aktif
4. El hareketleriyle kontrol et:

| Hareket | İşlev |
|---------|-------|
| ☝️ 1 parmak (işaret) | Önceki slayt |
| ✌️ 2 parmak (barış) | Sonraki slayt |
| 👍 Başparmak | Lazer pointer |
| ✋ Açık el | Duraklat |
| ✊ Yumruk | Bekle |

## 📊 Kendi Modelini Eğit

```bash
# 1. Jest verisi topla (her jest için min. 200 kayıt)
py -3.11 data_collect.py

# 2. Modeli eğit ve doğruluk raporunu gör
py -3.11 train_model.py

# 3. Uygulamayı çalıştır (model otomatik yüklenir)
py -3.11 hand_tracker.py
```

## ⚡ Performans Optimizasyonları

- `model_complexity=0` — MediaPipe hafif model kullanımı
- Frame atlama — Her 2. karede algılama (FPS x2)
- `writeable=False` — Gereksiz bellek kopyalaması engellendi
- Tek el takibi — Çoklu el yerine tek el (daha hızlı)
- Jest stabilizasyonu — 3 kare tutarlılık filtresi (titreme engeli)

## 📁 Proje Yapısı

```
hand-tracker/
├── hand_tracker.py      # Ana uygulama (v2.2)
├── presentation.py      # Sunum kontrol modülü
├── data_collect.py      # Veri toplama aracı
├── train_model.py       # Model eğitim scripti
├── model.pkl            # Eğitilmiş ML modeli
├── dataset.csv          # Toplanan jest verileri
├── requirements.txt     # Python bağımlılıkları
├── .gitignore           # Git ignore kuralları
└── README.md            # Bu dosya
```

## 📚 Kullanılan Kavramlar

- **Computer Vision** — OpenCV ile gerçek zamanlı video işleme
- **Machine Learning** — scikit-learn ile jest sınıflandırma (Random Forest, Gradient Boosting)
- **OOP** — Class yapısıyla modüler mimari (HandTracker, GestureDetector, AirDrawer, VolumeController, PresentationController)
- **Data Pipeline** — Veri toplama → temizleme → eğitim → deployment akışı
- **Sliding Window** — Hareketli ortalama ile sinyal yumuşatma
- **State Management** — Mod bazlı uygulama durumu yönetimi

## 🔮 Gelecek Geliştirmeler

- [ ] İşaret dili çevirici (Türk İşaret Dili)
- [ ] Sanal klavye (havada yazma)
- [ ] Web arayüzü (Flask / Streamlit)
- [ ] El ile oyun kontrolü (Pygame)
- [ ] TensorFlow/PyTorch ile derin öğrenme modeli
- [ ] Mobil uygulama (React Native + TFLite)

## 👤 Geliştirici

**Osman Memis** — Pamukkale Üniversitesi, Bilgisayar Mühendisliği 1. Sınıf

- GitHub: [@osmanmemisdev](https://github.com/osmanmemisdev)

## 📄 Lisans

MIT License