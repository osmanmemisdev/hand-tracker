# ============================================================
# 🤖 GELİŞMİŞ MODEL EĞİTİM ARACI v2.0
# Osman Memis - Pamukkale Uni. BM
# ============================================================
# Yenilikler:
#   - Accuracy raporu
#   - Confusion matrix
#   - Cross-validation
#   - Veri dağılımı analizi
#   - Model karşılaştırma
# ============================================================

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pickle
import os


def veri_analizi(data):
    """Veri setinin istatistiklerini gösterir."""
    print("\n📊 VERİ ANALİZİ")
    print("=" * 40)

    y = data.iloc[:, -1]
    print(f"  Toplam veri   : {len(data)}")
    print(f"  Özellik sayısı: {data.shape[1] - 1}")
    print(f"  Jest sayısı   : {y.nunique()}")

    print("\n  Jest dağılımı:")
    for jest, adet in y.value_counts().items():
        oran = adet / len(data) * 100
        bar = "█" * int(oran / 2)
        print(f"    {jest:<10} {adet:>5} (%{oran:.1f})  {bar}")


def model_egit(X_train, X_test, y_train, y_test):
    """Birden fazla modeli eğit ve karşılaştır."""
    print("\n🤖 MODEL EĞİTİMİ")
    print("=" * 40)

    modeller = {
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            random_state=42
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=42
        )
    }

    en_iyi_model = None
    en_iyi_skor = 0
    en_iyi_ad = ""

    for ad, mdl in modeller.items():
        print(f"\n  {ad} egitiliyor...")
        mdl.fit(X_train, y_train)

        # Test skoru
        tahmin = mdl.predict(X_test)
        skor = accuracy_score(y_test, tahmin)

        # Cross-validation (5 katlı)
        cv_skorlar = cross_val_score(mdl, X_train, y_train, cv=5)

        print(f"    Test accuracy : %{skor * 100:.1f}")
        print(f"    CV accuracy   : %{cv_skorlar.mean() * 100:.1f} (±{cv_skorlar.std() * 100:.1f})")

        if skor > en_iyi_skor:
            en_iyi_skor = skor
            en_iyi_model = mdl
            en_iyi_ad = ad

    return en_iyi_model, en_iyi_ad, en_iyi_skor


def rapor_yazdir(model, X_test, y_test, ad):
    """Detaylı sınıflandırma raporu ve confusion matrix."""
    print(f"\n📋 DETAYLI RAPOR ({ad})")
    print("=" * 40)

    tahmin = model.predict(X_test)

    print("\n  Classification Report:")
    rapor = classification_report(y_test, tahmin, zero_division=0)
    for satir in rapor.split("\n"):
        print(f"    {satir}")

    print("\n  Confusion Matrix:")
    cm = confusion_matrix(y_test, tahmin)
    labels = sorted(y_test.unique())

    # Başlık satırı
    baslik = "         " + "  ".join(f"{l[:6]:>6}" for l in labels)
    print(f"    {baslik}")
    print(f"    {'─' * len(baslik)}")

    for i, row in enumerate(cm):
        satir = f"    {labels[i]:<8} " + "  ".join(f"{v:>6}" for v in row)
        print(satir)


def main():
    print("=" * 50)
    print("  🤖 MODEL EĞİTİM ARACI v2.0")
    print("  Osman Memis - Pamukkale Uni. BM")
    print("=" * 50)

    # Veriyi yükle
    if not os.path.exists("dataset.csv"):
        print("\n  [HATA] dataset.csv bulunamadi!")
        print("  Once data_collect.py calistir.\n")
        return

    data = pd.read_csv("dataset.csv", header=None, encoding="utf-8")

    if len(data) < 20:
        print(f"\n  [UYARI] Sadece {len(data)} veri var.")
        print("  Daha iyi sonuc icin en az 200 veri topla.\n")

    # Veri analizi
    veri_analizi(data)

    # Özellik ve etiketleri ayır
    X = data.iloc[:, :-1]
    y = data.iloc[:, -1]

    # Eğitim ve test ayrımı (%80 eğitim, %20 test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"\n  Egitim verisi : {len(X_train)}")
    print(f"  Test verisi   : {len(X_test)}")

    # Modelleri eğit ve karşılaştır
    en_iyi, ad, skor = model_egit(X_train, X_test, y_train, y_test)

    # Detaylı rapor
    rapor_yazdir(en_iyi, X_test, y_test, ad)

    # En iyi modeli kaydet
    with open("model.pkl", "wb") as f:
        pickle.dump(en_iyi, f)

    print(f"\n✅ En iyi model kaydedildi: {ad}")
    print(f"   Accuracy: %{skor * 100:.1f}")
    print(f"   Dosya: model.pkl")
    print(f"\n   Simdi hand_tracker.py calistirabilirsin!\n")


if __name__ == "__main__":
    main()