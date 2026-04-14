# ============================================================
# SUNUM KONTROL MODULU v2 (Presentation Controller)
# Osman Memis - Pamukkale Uni. BM
# ============================================================
# v2 Duzeltmeler:
#   - Hiz tabanli swipe (sadece mesafe degil, hiz da onemli)
#   - Hareketli ortalama ile titreme filtresi
#   - Daha dusuk esik (daha kolay algilama)
#   - Gorsel geri bildirim bilgisi
# ============================================================

import time
import collections


class SwipeDetector:
    """
    Gelistirilmis swipe algilama.

    Eski sorun: sadece mesafe bakiyorduk, yavas hareket de sayiliyordu
    veya hizli ama kisa hareket kaciriliyordu.

    Yeni yaklasim:
    1. Son 5 karenin X pozisyonunu hatirla (hareketli ortalama)
    2. Hem mesafe HEM hiz kontrol et
    3. Esik dusuruldu (80 piksel yeterli)
    4. Cooldown kisaltildi (0.6 saniye)

    Ogrenme notu:
    - collections.deque = sabit boyutlu kuyruk (queue)
    - Yeni eleman ekleyince eski otomatik duser
    - Bu "sliding window" (kayan pencere) teknigidir
    """

    def __init__(self, esik=80, cooldown=0.6):
        self.esik = esik
        self.cooldown = cooldown

        self.son_swipe_zamani = 0
        self.aktif = False
        self.baslangic_x = None
        self.baslangic_zamani = None

        # Son 5 X pozisyonunu hatirla (titreme filtresi)
        self.x_gecmis = collections.deque(maxlen=5)

        # Gorsel geri bildirim icin
        self.son_yon = None
        self.geri_bildirim_zamani = 0

    def _yumusatilmis_x(self, x):
        """Son 5 karenin ortalamasini al — titresmeyi onler."""
        self.x_gecmis.append(x)
        return sum(self.x_gecmis) / len(self.x_gecmis)

    def guncelle(self, x):
        """
        Her karede parmak X koordinatini ver.
        Donus: "SAG", "SOL" veya None
        """
        simdi = time.time()

        # Cooldown kontrolu
        if simdi - self.son_swipe_zamani < self.cooldown:
            return None

        # X'i yumusat
        smooth_x = self._yumusatilmis_x(x)

        # Ilk nokta — takibi baslat
        if not self.aktif:
            self.baslangic_x = smooth_x
            self.baslangic_zamani = simdi
            self.aktif = True
            return None

        # Mesafe ve sure hesapla
        fark = smooth_x - self.baslangic_x
        gecen_sure = simdi - self.baslangic_zamani

        # Cok uzun surerse sifirla (1.5 saniye)
        if gecen_sure > 1.5:
            self.baslangic_x = smooth_x
            self.baslangic_zamani = simdi
            return None

        # Hiz hesapla (piksel/saniye)
        hiz = abs(fark) / max(gecen_sure, 0.01)

        # Swipe kosulu: mesafe > esik VE hiz yeterli
        # VEYA: mesafe cok buyukse hiz onemli degil
        swipe_algilandi = False
        yon = None

        if fark > self.esik and (hiz > 100 or fark > self.esik * 1.5):
            yon = "SAG"
            swipe_algilandi = True
        elif fark < -self.esik and (hiz > 100 or abs(fark) > self.esik * 1.5):
            yon = "SOL"
            swipe_algilandi = True

        if swipe_algilandi:
            self.son_swipe_zamani = simdi
            self.son_yon = yon
            self.geri_bildirim_zamani = simdi
            self.sifirla()
            return yon

        return None

    def sifirla(self):
        """Takibi sifirla."""
        self.baslangic_x = None
        self.baslangic_zamani = None
        self.aktif = False
        self.x_gecmis.clear()

    def geri_bildirim_aktif(self):
        """Son swipe'dan sonra 0.5 saniye gorsel geri bildirim goster."""
        return time.time() - self.geri_bildirim_zamani < 0.5


class PresentationController:
    """
    Sunum kontrolcusu — jestleri klavye komutlarina cevirir.
    """

    def __init__(self):
        try:
            import pyautogui
            pyautogui.FAILSAFE = False
            pyautogui.PAUSE = 0.05
            self.pyautogui = pyautogui
            self.aktif = True
        except ImportError:
            print("[UYARI] pip install pyautogui")
            self.aktif = False

        self.swipe = SwipeDetector(esik=80, cooldown=0.6)
        self.slayt_no = 1
        self.sunum_aktif = False
        self.pointer_modu = False

        self.toplam_ileri = 0
        self.toplam_geri = 0
        self.baslangic_zamani = None

        # Cooldown sistemi: parmak acik kaldikca tekrar tetiklemesin
        self.son_komut_zamani = 0
        self.COOLDOWN = 1.0  # 1 saniye bekleme

    def hazir(self):
        """
        Cooldown kontrolu.
        Son komuttan 1 saniye gecmediyse False doner.

        Ogrenme notu:
        - Bu olmadan 2 parmak acik tutunca her karede slayt gecer
        - 30 FPS'te 1 saniyede 30 kez tetiklenir — felaket!
        - Cooldown ile 1 saniyede max 1 kez tetiklenir
        """
        return time.time() - self.son_komut_zamani > self.COOLDOWN

    def sonraki_slayt(self):
        """Sonraki slayda gec."""
        if not self.aktif:
            return
        try:
            self.pyautogui.press('right')
            self.slayt_no += 1
            self.toplam_ileri += 1
            self.son_komut_zamani = time.time()
            print(f"  >>> Slayt {self.slayt_no}")
        except Exception as e:
            print(f"  [HATA] {e}")

    def onceki_slayt(self):
        """Onceki slayda don."""
        if not self.aktif:
            return
        try:
            self.pyautogui.press('left')
            self.slayt_no = max(1, self.slayt_no - 1)
            self.toplam_geri += 1
            self.son_komut_zamani = time.time()
            print(f"  <<< Slayt {self.slayt_no}")
        except Exception as e:
            print(f"  [HATA] {e}")

    def sunum_baslat(self):
        """F5 ile sunumu baslat."""
        if self.aktif:
            self.pyautogui.press('f5')
            self.sunum_aktif = True
            self.baslangic_zamani = time.time()
            self.slayt_no = 1

    def sunum_bitir(self):
        """ESC ile sunumu bitir."""
        if self.aktif:
            self.pyautogui.press('escape')
            self.sunum_aktif = False

    def gecen_sure(self):
        """Sunum basindan bu yana gecen sure."""
        if self.baslangic_zamani:
            sure = time.time() - self.baslangic_zamani
            dk = int(sure // 60)
            sn = int(sure % 60)
            return f"{dk:02d}:{sn:02d}"
        return "00:00"