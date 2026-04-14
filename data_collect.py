# ============================================================
# 📊 GELİŞMİŞ VERİ TOPLAMA ARACI v2.0
# Osman Memis - Pamukkale Uni. BM
# ============================================================
# Yenilikler:
#   - Toplanan veri sayacı
#   - Canlı önizleme
#   - Mevcut veri istatistikleri
#   - Veri doğrulama
# ============================================================

import cv2
import mediapipe as mp
import csv
import os

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

DOSYA = "dataset.csv"
JESTLER = ["POINT", "CLICK", "DRAW", "SCROLL", "GRAB", "NONE"]


def mevcut_veri_goster():
    """Dataset'teki mevcut verilerin istatistiklerini gösterir."""
    if not os.path.exists(DOSYA):
        print("  Henuz veri yok. Ilk toplama!\n")
        return

    sayac = {}
    with open(DOSYA, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                label = row[-1]
                sayac[label] = sayac.get(label, 0) + 1

    toplam = sum(sayac.values())
    print(f"  Mevcut veri: {toplam} kayit")
    for jest, adet in sorted(sayac.items()):
        bar = "█" * (adet // 10)
        print(f"    {jest:<10} {adet:>5} kayit  {bar}")
    print()


def main():
    print("=" * 50)
    print("  📊 VERI TOPLAMA ARACI v2.0")
    print("  Osman Memis - Pamukkale Uni. BM")
    print("=" * 50)

    mevcut_veri_goster()

    # Jest seçimi
    print("  Mevcut jestler:")
    for i, j in enumerate(JESTLER):
        print(f"    {i + 1}. {j}")

    while True:
        secim = input("\n  Jest numarasi sec (veya yeni jest yaz): ").strip()

        if secim.isdigit() and 1 <= int(secim) <= len(JESTLER):
            label = JESTLER[int(secim) - 1]
            break
        elif secim.upper().isalpha():
            label = secim.upper()
            break
        else:
            print("  Gecersiz secim!")

    print(f"\n  Secilen jest: {label}")
    print("  Elini kameraya goster ve jesti yap.")
    print("  SPACE = toplamaya basla/durdur")
    print("  q = cikis\n")

    cap = cv2.VideoCapture(0)
    toplanan = 0
    topla = False

    with open(DOSYA, "a", newline="") as f:
        writer = csv.writer(f)

        while True:
            success, frame = cap.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            # El algılandıysa
            if results.multi_hand_landmarks:
                for handLms in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

                    if topla:
                        data = []
                        for lm in handLms.landmark:
                            data.extend([lm.x, lm.y])
                        data.append(label)
                        writer.writerow(data)
                        toplanan += 1

            # Bilgi paneli
            durum_renk = (0, 255, 0) if topla else (0, 0, 255)
            durum_text = "TOPLUYOR" if topla else "BEKLIYOR"

            cv2.rectangle(frame, (0, 0), (350, 90), (40, 40, 40), -1)
            cv2.putText(frame, f"Jest: {label}", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Durum: {durum_text}", (10, 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, durum_renk, 2)
            cv2.putText(frame, f"Toplanan: {toplanan}", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            # Kayıt göstergesi (yanıp sönen kırmızı nokta)
            if topla and (toplanan // 5) % 2 == 0:
                cv2.circle(frame, (330, 20), 8, (0, 0, 255), -1)

            cv2.imshow(f"Veri Toplama - {label}", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord(' '):
                topla = not topla
                print(f"  {'Toplama basladi!' if topla else 'Durduruldu.'}")

    cap.release()
    cv2.destroyAllWindows()

    print(f"\n  Toplam {toplanan} yeni veri eklendi!")
    print("  Simdi train_model.py calistir.\n")


if __name__ == "__main__":
    main()