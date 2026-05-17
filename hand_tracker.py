# ============================================================
# ✋ AI HAND TRACKER PRO v2.2 (+ SUNUM KONTROLU)
# Osman MEMİŞ - Pamukkale Uni. BM
# ============================================================
# v2.2 Yenilikler:
#   - SUNUM MODU: El hareketleriyle slayt kontrolu
#   - Swipe algilama (saga/sola kaydirma)
#   - Lazer pointer modu
#   - Sunum istatistikleri (sure, slayt sayisi)
#   - SIYAH EKRAN MODU: 'b' tusu ile arkaplani gizleme
# Onceki:
#   - FPS FIX: Dusuk cozunurluk + hafif model + frame atlama
#   - JEST FIX: Parmak tabanli guvenilir jest algilama
#   - ML model opsiyonel (varsa kullanir, yoksa da calisir)
# ============================================================

import cv2
import mediapipe as mp
import time
import numpy as np
import math
import os
from presentation import PresentationController

# ============================================================
# AYARLAR (bunlari degistirerek deneyebilirsin)
# ============================================================

KAMERA_GENISLIK = 640
KAMERA_YUKSEKLIK = 480
FRAME_ATLA = 2          # Her 2 karede 1 kez el algila (FPS x2)
ALGILAMA_GUVEN = 0.6
TAKIP_GUVEN = 0.5

# ============================================================
# EL TAKIP SINIFI (Optimize)
# ============================================================

class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=0,           # HAFIF MODEL (0=hizli, 1=dogru)
            min_detection_confidence=ALGILAMA_GUVEN,
            min_tracking_confidence=TAKIP_GUVEN
        )
        self.results = None
        self.frame_sayac = 0
        self.son_landmarks = None

    def process(self, frame):
        self.frame_sayac += 1
        if self.frame_sayac % FRAME_ATLA == 0:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False   # Kopyalamayi engelle = hiz
            self.results = self.hands.process(rgb)

            if self.results and self.results.multi_hand_landmarks:
                self.son_landmarks = self.results.multi_hand_landmarks[0]
            else:
                self.son_landmarks = None

    def draw(self, frame):
        if self.son_landmarks:
            self.mp_draw.draw_landmarks(
                frame, self.son_landmarks, self.mp_hands.HAND_CONNECTIONS,
                self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2),
                self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=1)
            )

    def get_positions(self, frame):
        if not self.son_landmarks:
            return None
        h, w, _ = frame.shape
        positions = []
        for id, lm in enumerate(self.son_landmarks.landmark):
            positions.append((id, int(lm.x * w), int(lm.y * h)))
        return positions

    def get_ml_data(self):
        if not self.son_landmarks:
            return None
        data = []
        for lm in self.son_landmarks.landmark:
            data.extend([lm.x, lm.y])
        return data


# ============================================================
# PARMAK & JEST ALGILAMA (Guvenilir versiyon)
# ============================================================

class GestureDetector:
    TIPS = [4, 8, 12, 16, 20]
    PIPS = [3, 6, 10, 14, 18]

    def __init__(self):
        self.onceki_jest = ""
        self.jest_sayac = 0
        self.kararli_jest = ""
        self.KARARLILIK = 3

    def parmaklari_bul(self, positions):
        if not positions or len(positions) < 21:
            return [0, 0, 0, 0, 0]

        fingers = []

        # Basparmak: x ekseni
        if positions[4][1] > positions[3][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # Diger 4 parmak: y ekseni
        for tip, pip in zip(self.TIPS[1:], self.PIPS[1:]):
            if positions[tip][2] < positions[pip][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def jest_algila(self, positions, fingers):
        if not positions:
            return self._stabilize("YOK")

        toplam = sum(fingers)

        if toplam == 0:
            jest = "YUMRUK"
        elif toplam == 5:
            jest = "ACIK EL"
        elif fingers == [0, 1, 0, 0, 0]:
            jest = "ISARET"
        elif fingers == [0, 1, 1, 0, 0]:
            jest = "BARIS"
        elif fingers == [1, 0, 0, 0, 0]:
            jest = "SUPER"
        elif fingers == [1, 1, 0, 0, 0]:
            jest = "L ISARETI"
        elif fingers == [0, 1, 1, 1, 0]:
            jest = "UC PARMAK"
        elif fingers == [0, 1, 1, 1, 1]:
            jest = "DORT PARMAK"
        else:
            jest = f"{toplam} PARMAK"

        return self._stabilize(jest)

    def _stabilize(self, jest):
        if jest == self.onceki_jest:
            self.jest_sayac += 1
        else:
            self.jest_sayac = 0
            self.onceki_jest = jest

        if self.jest_sayac >= self.KARARLILIK:
            self.kararli_jest = jest

        return self.kararli_jest


# ============================================================
# FARE KONTROLU (Optimize)
# ============================================================

class SmoothMouse:
    def __init__(self, smooth=5):
        try:
            import pyautogui
            pyautogui.FAILSAFE = False
            self.pyautogui = pyautogui
            self.screen_w, self.screen_h = pyautogui.size()
            self.aktif = True
        except ImportError:
            print("[UYARI] pip install pyautogui (fare kontrolu icin)")
            self.aktif = False
        self.prev_x, self.prev_y = 0, 0
        self.smooth = smooth

    def move(self, x, y, frame_w, frame_h):
        if not self.aktif:
            return
        target_x = np.interp(x, (80, frame_w - 80), (0, self.screen_w))
        target_y = np.interp(y, (80, frame_h - 80), (0, self.screen_h))
        curr_x = self.prev_x + (target_x - self.prev_x) / self.smooth
        curr_y = self.prev_y + (target_y - self.prev_y) / self.smooth
        self.pyautogui.moveTo(int(curr_x), int(curr_y))
        self.prev_x, self.prev_y = curr_x, curr_y

    def click(self):
        if self.aktif:
            self.pyautogui.click()

    def scroll(self, direction):
        if self.aktif:
            self.pyautogui.scroll(direction)


# ============================================================
# AIR DRAWING (Optimize + Fix)
# ============================================================

class AirDrawer:
    RENKLER = [
        ("Beyaz",   (255, 255, 255)),
        ("Kirmizi", (0, 0, 255)),
        ("Yesil",   (0, 255, 0)),
        ("Mavi",    (255, 0, 0)),
        ("Sari",    (0, 255, 255)),
        ("Mor",     (255, 0, 255)),
        ("Turuncu", (0, 165, 255)),
    ]

    def __init__(self, w=640, h=480):
        self.canvas = np.zeros((h, w, 3), dtype=np.uint8)
        self.onceki = None
        self.renk_idx = 0
        self.kalinlik = 4
        self.silgi = False
        self.w = w
        self.h = h

    @property
    def renk(self):
        return (0, 0, 0) if self.silgi else self.RENKLER[self.renk_idx][1]

    @property
    def renk_adi(self):
        return "Silgi" if self.silgi else self.RENKLER[self.renk_idx][0]

    def ciz(self, x, y):
        if self.onceki:
            k = 20 if self.silgi else self.kalinlik
            cv2.line(self.canvas, self.onceki, (x, y), self.renk, k)
        self.onceki = (x, y)

    def birak(self):
        self.onceki = None

    def temizle(self):
        self.canvas = np.zeros((self.h, self.w, 3), dtype=np.uint8)
        self.onceki = None

    def renk_degistir(self):
        self.silgi = False
        self.renk_idx = (self.renk_idx + 1) % len(self.RENKLER)

    def kaydet(self):
        dosya = f"cizim_{int(time.time())}.png"
        cv2.imwrite(dosya, self.canvas)
        return dosya

    def overlay(self, frame):
        gri = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gri, 5, 255, cv2.THRESH_BINARY)
        frame_copy = frame.copy()
        frame_copy[mask > 0] = self.canvas[mask > 0]
        return frame_copy

    def ui_ciz(self, frame):
        for i, (ad, renk) in enumerate(self.RENKLER):
            x = 300 + i * 35
            cv2.rectangle(frame, (x, 5), (x + 28, 33), renk, -1)
            if i == self.renk_idx and not self.silgi:
                cv2.rectangle(frame, (x - 2, 3), (x + 30, 35), (255, 255, 255), 2)

        info = f"{self.renk_adi} | Kalinlik: {self.kalinlik}"
        cv2.putText(frame, info, (300, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)


# ============================================================
# SES KONTROLU
# ============================================================

class VolumeController:
    def __init__(self):
        self.aktif = False
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self.volume = cast(interface, POINTER(IAudioEndpointVolume))
            vol_range = self.volume.GetVolumeRange()
            self.min_vol = vol_range[0]
            self.max_vol = vol_range[1]
            self.aktif = True
            print("[OK] Ses kontrolu aktif")
        except Exception:
            print("[UYARI] Ses kontrolu devre disi (pip install pycaw comtypes)")

    def ayarla(self, mesafe_val):
        if not self.aktif:
            return 0
        vol = np.interp(mesafe_val, [25, 200], [self.min_vol, self.max_vol])
        self.volume.SetMasterVolumeLevel(vol, None)
        return int(np.interp(mesafe_val, [25, 200], [0, 100]))

    def bar_ciz(self, frame, yuzde, p1, p2):
        cv2.line(frame, p1, p2, (0, 255, 255), 2)
        cx, cy = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
        cv2.circle(frame, (cx, cy), 6, (0, 255, 255), -1)

        bar_x, bar_y, bar_h, bar_w = 25, 180, 180, 25
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (50, 50, 50), -1)

        dolu = int(bar_h * yuzde / 100)
        renk = (0, 255, 0) if yuzde < 60 else (0, 165, 255) if yuzde < 85 else (0, 0, 255)
        cv2.rectangle(frame, (bar_x, bar_y + bar_h - dolu),
                      (bar_x + bar_w, bar_y + bar_h), renk, -1)
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (150, 150, 150), 1)

        cv2.putText(frame, f"%{yuzde}", (bar_x - 3, bar_y + bar_h + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)


# ============================================================
# YARDIMCI FONKSIYONLAR
# ============================================================

def mesafe(p1, p2):
    return math.sqrt((p1[1] - p2[1]) ** 2 + (p1[2] - p2[2]) ** 2)


def yazi(frame, text, pos, size=0.6, color=(255, 255, 255), thick=2):
    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, size, (0, 0, 0), thick + 2)
    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, size, color, thick)


# ============================================================
# ANA PROGRAM
# ============================================================

def main():
    print("=" * 50)
    print("  AI HAND TRACKER PRO v2.1 (OPTIMIZED)")
    print("  Osman MEMİŞ - Pamukkale Uni. BM")
    print("=" * 50)

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, KAMERA_GENISLIK)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, KAMERA_YUKSEKLIK)
    cap.set(cv2.CAP_PROP_FPS, 30)

    if not cap.isOpened():
        print("[HATA] Kamera acilamadi!")
        return

    tracker = HandTracker()
    gesture = GestureDetector()
    mouse = SmoothMouse(smooth=5)
    drawer = AirDrawer(KAMERA_GENISLIK, KAMERA_YUKSEKLIK)
    vol = VolumeController()
    pres = PresentationController()

    ml_model = None
    if os.path.exists("model.pkl"):
        try:
            import pickle
            with open("model.pkl", "rb") as f:
                ml_model = pickle.load(f)
            print("[OK] ML model yuklendi")
        except Exception:
            print("[UYARI] ML model yuklenemedi, temel mod aktif")

    MODLAR = ["NORMAL", "DRAWING", "VOLUME", "SUNUM"]
    mod = 0
    prev_time = time.time()
    click_bekleme = 0
    siyah_ekran_modu = False  # --- EKLENEN DEGISKEN ---

    print("\nKontroller:")
    print("  m = Mod (Normal/Drawing/Volume/Sunum)")
    print("  p = Direkt sunum moduna gec")
    print("  b = Arka plani siyah yap / kamerayi goster")
    print("  r = Renk | e = Silgi | c = Temizle | s = Kaydet")
    print("  +/- = Kalinlik | q = Cikis")
    print("=" * 50)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            # 1. MediaPipe arka planda islesin
            tracker.process(frame)

            # --- EKLENEN KISIM: Eger siyah ekran aciksa frame'i tamamen siyaha boya ---
            if siyah_ekran_modu:
                frame = np.zeros_like(frame)

            # 2. Cizimler siyah ekranin veya kameranin ustune yapilir
            tracker.draw(frame)
            pos = tracker.get_positions(frame)

            now = time.time()
            fps = 1 / (now - prev_time) if now != prev_time else 0
            prev_time = now

            if click_bekleme > 0:
                click_bekleme -= 1

            fingers = gesture.parmaklari_bul(pos)
            jest = gesture.jest_algila(pos, fingers)

            aktif_mod = MODLAR[mod]

            # --- NORMAL MOD ---
            if aktif_mod == "NORMAL" and pos:
                if jest == "ISARET":
                    mouse.move(pos[8][1], pos[8][2], w, h)
                    cv2.circle(frame, (pos[8][1], pos[8][2]), 8, (0, 255, 0), -1)
                elif jest == "L ISARETI" and click_bekleme == 0:
                    dist = mesafe(pos[4], pos[8])
                    if dist < 40:
                        mouse.click()
                        click_bekleme = 20
                        cv2.circle(frame, (pos[8][1], pos[8][2]), 15, (0, 255, 0), -1)
                elif jest == "BARIS":
                    if pos[8][2] < h // 2:
                        mouse.scroll(2)
                    else:
                        mouse.scroll(-2)

                if ml_model:
                    try:
                        ml_data = tracker.get_ml_data()
                        if ml_data:
                            ml_jest = ml_model.predict([ml_data])[0]
                            yazi(frame, f"ML: {ml_jest}", (w - 150, 85), 0.45, (180, 180, 180), 1)
                    except Exception:
                        pass

            # --- DRAWING MOD ---
            elif aktif_mod == "DRAWING" and pos:
                ix, iy = pos[8][1], pos[8][2]

                if jest == "ISARET":
                    drawer.ciz(ix, iy)
                    cv2.circle(frame, (ix, iy), drawer.kalinlik + 2, drawer.renk, -1)
                    jest = "CIZIM"
                elif jest == "BARIS":
                    drawer.birak()
                    cv2.circle(frame, (ix, iy), 6, (255, 255, 0), -1)
                    jest = "HAREKET"
                else:
                    drawer.birak()

            elif aktif_mod == "DRAWING" and not pos:
                drawer.birak()

            # --- VOLUME MOD ---
            elif aktif_mod == "VOLUME" and pos and vol.aktif:
                dist = mesafe(pos[4], pos[8])
                yuzde = vol.ayarla(dist)

                p1 = (pos[4][1], pos[4][2])
                p2 = (pos[8][1], pos[8][2])
                vol.bar_ciz(frame, yuzde, p1, p2)
                jest = f"SES %{yuzde}"

                if dist < 25:
                    jest = "MUTE"

            # --- SUNUM MOD ---
            # 1 parmak (isaret) = GERI
            # 2 parmak (isaret+orta) = ILERI
            # 5 parmak (acik el) = DURAKLAT
            # Yumruk = BEKLE
            # Basparmak = POINTER
            # Cooldown ile cift algilama engellenir
            elif aktif_mod == "SUNUM" and pos:
                ix, iy = pos[8][1], pos[8][2]

                if jest == "BARIS" and pres.hazir():
                    # 2 parmak (isaret + orta) = ILERI
                    pres.sonraki_slayt()
                    jest = ">>> ILERI"

                    # Yesil ok animasyonu
                    cv2.arrowedLine(frame, (w // 2 - 100, h // 2),
                                    (w // 2 + 100, h // 2), (0, 255, 0), 8,
                                    tipLength=0.3)
                    yazi(frame, "ILERI", (w // 2 - 30, h // 2 - 25), 0.9, (0, 255, 0), 2)

                elif jest == "ISARET" and pres.hazir():
                    # 1 parmak (isaret) = GERI
                    pres.onceki_slayt()
                    jest = "<<< GERI"

                    # Kirmizi ok animasyonu
                    cv2.arrowedLine(frame, (w // 2 + 100, h // 2),
                                    (w // 2 - 100, h // 2), (0, 0, 255), 8,
                                    tipLength=0.3)
                    yazi(frame, "GERI", (w // 2 - 25, h // 2 - 25), 0.9, (0, 0, 255), 2)

                elif jest == "SUPER":
                    # Basparmak = lazer pointer
                    cv2.circle(frame, (ix, iy), 14, (0, 0, 255), -1)
                    cv2.circle(frame, (ix, iy), 7, (0, 100, 255), -1)
                    jest = "POINTER"

                elif jest == "ACIK EL":
                    jest = "DURAKLAT"

                elif jest == "YUMRUK":
                    jest = "BEKLE"

                else:
                    jest = f"({sum(fingers)} parmak)"

                # Parmak gostergesi (hangi jeste yakin oldugunu gosterir)
                ix_pos = w // 2

                # 1 parmak ikonu
                p1_renk = (0, 0, 255) if fingers == [0, 1, 0, 0, 0] else (80, 80, 80)
                cv2.rectangle(frame, (ix_pos - 120, h - 55), (ix_pos - 50, h - 35), p1_renk, -1)
                cv2.putText(frame, "1: GERI", (ix_pos - 115, h - 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)

                # 2 parmak ikonu
                p2_renk = (0, 255, 0) if fingers[1] == 1 and fingers[2] == 1 and sum(fingers) == 2 else (80, 80, 80)
                cv2.rectangle(frame, (ix_pos + 50, h - 55), (ix_pos + 120, h - 35), p2_renk, -1)
                cv2.putText(frame, "2: ILERI", (ix_pos + 53, h - 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)

                # Sunum bilgi paneli (sag ust kose)
                panel_x = w - 200
                overlay_p = frame.copy()
                cv2.rectangle(overlay_p, (panel_x - 10, 5), (w - 5, 90), (20, 20, 20), -1)
                cv2.addWeighted(overlay_p, 0.7, frame, 0.3, 0, frame)

                yazi(frame, f"Slayt: {pres.slayt_no}", (panel_x, 25), 0.5, (0, 255, 255), 1)
                yazi(frame, f"Sure: {pres.gecen_sure()}", (panel_x, 50), 0.5, (200, 200, 200), 1)
                yazi(frame, f"Ileri:{pres.toplam_ileri} Geri:{pres.toplam_geri}",
                     (panel_x, 75), 0.4, (150, 150, 150), 1)

            elif aktif_mod == "SUNUM" and not pos:
                pass

            # Drawing overlay
            if aktif_mod == "DRAWING":
                frame = drawer.overlay(frame)
                drawer.ui_ciz(frame)

            # --- HUD ---
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (280, 95), (20, 20, 20), -1)
            cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

            fps_renk = (0, 255, 0) if fps > 20 else (0, 165, 255) if fps > 12 else (0, 0, 255)
            yazi(frame, f"FPS: {int(fps)}", (10, 22), 0.55, fps_renk, 1)

            mod_renk = [(0, 255, 0), (255, 0, 255), (0, 255, 255), (255, 165, 0)][mod]
            yazi(frame, f"Mod: {aktif_mod}", (10, 48), 0.55, mod_renk, 1)
            yazi(frame, f"Jest: {jest}", (10, 74), 0.55, (255, 200, 0), 1)

            if pos:
                parmak_ad = ["B", "I", "O", "Y", "S"]
                for i in range(5):
                    cx = 155 + i * 24
                    renk = (0, 255, 0) if fingers[i] else (60, 60, 60)
                    cv2.circle(frame, (cx, 22), 8, renk, -1)
                    cv2.putText(frame, parmak_ad[i], (cx - 4, 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1)

            overlay2 = frame.copy()
            cv2.rectangle(overlay2, (0, h - 30), (w, h), (20, 20, 20), -1)
            cv2.addWeighted(overlay2, 0.6, frame, 0.4, 0, frame)

            cv2.putText(frame, "q:Cik m:Mod p:Sunum b:Arkaplan r:Renk e:Silgi c:Temizle s:Kaydet",
                        (8, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (160, 160, 160), 1)
            cv2.putText(frame, "Osman MEMIS - PAU BM",
                        (w - 220, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (100, 100, 100), 1)

            cv2.imshow("AI Hand Tracker PRO v2.2", frame)

            # --- KLAVYE ---
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('m'):
                mod = (mod + 1) % 4
                drawer.birak()
                pres.swipe.sifirla()
                print(f"[MOD] {MODLAR[mod]}")
            elif key == ord('p'):
                mod = 3  # Direkt sunum moduna gec
                pres.slayt_no = 1
                pres.baslangic_zamani = time.time()
                pres.toplam_ileri = 0
                pres.toplam_geri = 0
                print("[SUNUM] Sunum modu aktif! Saga/sola kaydir.")
            elif key == ord('b'):  # --- EKLENEN TUS FONKSIYONU ---
                siyah_ekran_modu = not siyah_ekran_modu
                print(f"[ARKA PLAN] {'SIYAH' if siyah_ekran_modu else 'KAMERA'}")
            elif key == ord('r'):
                drawer.renk_degistir()
                print(f"[RENK] {drawer.renk_adi}")
            elif key == ord('e'):
                drawer.silgi = not drawer.silgi
                print(f"[SILGI] {'ACIK' if drawer.silgi else 'KAPALI'}")
            elif key == ord('c'):
                drawer.temizle()
                print("[TEMIZLE]")
            elif key == ord('s'):
                dosya = drawer.kaydet()
                print(f"[KAYDET] {dosya}")
            elif key in (ord('+'), ord('=')):
                drawer.kalinlik = min(drawer.kalinlik + 2, 20)
            elif key == ord('-'):
                drawer.kalinlik = max(drawer.kalinlik - 2, 2)

    except KeyboardInterrupt:
        print("\nDurduruldu.")
    except Exception as e:
        print(f"[HATA] {e}")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("Guvenli cikis. Gorusuruz!")


if __name__ == "__main__":
    main()

