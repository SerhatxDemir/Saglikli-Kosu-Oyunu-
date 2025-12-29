import pygame
import ayarlar
import random
import os

class KosuOyunu:
    def __init__(self):
        pygame.init()
        # --- SES MOTORUNU BAŞLAT ---
        try: pygame.mixer.init()
        except: pass

        self.ekran = pygame.display.set_mode((ayarlar.EKRAN_GENISLIK, ayarlar.EKRAN_YUKSEKLIK))
        pygame.display.set_caption("Sağlıklı Yaşam Koşusu")
        self.saat = pygame.time.Clock()
        
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.buyuk_font = pygame.font.SysFont("Arial", 60, bold=True)

        # Dosya yolunu bul
        self.dosya_yolu = os.path.dirname(os.path.abspath(__file__))
        
        # Rekor dosyası
        self.rekor_dosyasi = os.path.join(self.dosya_yolu, "rekor.txt")

        # --- SES AYARLARI ---
        self.ses_acik = True  # Başlangıçta ses açık olsun
        self.ses_modu = False # Dosyalar var mı kontrolü
        self.ses_coin = None
        self.ses_kaya = None
        
        try:
            # 1. Arka Plan Müziği (muzik.mp3)
            muzik_yolu = os.path.join(self.dosya_yolu, "muzik.mp3")
            if os.path.exists(muzik_yolu):
                pygame.mixer.music.load(muzik_yolu)
                pygame.mixer.music.set_volume(0.3)
                pygame.mixer.music.play(-1) # Müziği başlat
            
            # 2. Coin Sesi
            coin_yolu = os.path.join(self.dosya_yolu, "coin.mp3")
            if os.path.exists(coin_yolu):
                self.ses_coin = pygame.mixer.Sound(coin_yolu)
                self.ses_coin.set_volume(0.5)

            # 3. Kaya Sesi
            kaya_yolu = os.path.join(self.dosya_yolu, "kaya.mp3")
            if os.path.exists(kaya_yolu):
                self.ses_kaya = pygame.mixer.Sound(kaya_yolu)
                self.ses_kaya.set_volume(0.8)

            self.ses_modu = True
            print("Sistem: Sesler başarıyla yüklendi.")
        except Exception as e:
            print(f"Ses Hatası: {e} (Sessiz mod devrede)")

        # --- GÖRSEL YÜKLEME ---
        self.gorseller = {}
        self.resim_modu = True
        
        self.resim_boyutlari = {
            "oyuncu": (120, 120),
            "tas": (100, 100),
            "altin": (70, 70),
            "elma": (70, 70),
            "su": (80, 80),
            "hamburger": (80, 80),
            "yol": (ayarlar.EKRAN_GENISLIK, ayarlar.EKRAN_YUKSEKLIK),
            "menu_bg": (ayarlar.EKRAN_GENISLIK, ayarlar.EKRAN_YUKSEKLIK)
        }

        try:
            for isim, (w, h) in self.resim_boyutlari.items():
                dosya_adi = f"{isim}.png"
                tam_adres = os.path.join(self.dosya_yolu, dosya_adi)
                img = pygame.image.load(tam_adres).convert_alpha()
                if isim in ["yol", "menu_bg"]:
                    self.gorseller[isim] = pygame.transform.scale(img, (w, h)).convert()
                else:
                    self.gorseller[isim] = pygame.transform.scale(img, (w, h))
            print("Sistem: Tüm görseller başarıyla yüklendi.")
        except Exception as e:
            print(f"Hata: Resimler yüklenirken sorun oluştu ({e}). Kutu modu devrede.")
            self.resim_modu = False

        self.rekor = self.rekoru_yukle()
        self.oyun_aktif = False
        self.sifirla()

        # --- BUTONLAR ---
        cx, cy = ayarlar.EKRAN_GENISLIK // 2, ayarlar.EKRAN_YUKSEKLIK // 2
        
        # 1. Başla Butonu
        self.btn_basla = pygame.Rect(cx - 100, cy, 200, 60)
        # 2. Çıkış Butonu
        self.btn_cikis = pygame.Rect(cx - 100, cy + 80, 200, 60)
        # 3. Ses Butonu (YENİ) - Çıkışın altına ekledik
        self.btn_ses = pygame.Rect(cx - 100, cy + 160, 200, 60)

    def rekoru_yukle(self):
        if os.path.exists(self.rekor_dosyasi):
            try:
                with open(self.rekor_dosyasi, "r") as dosya:
                    return int(dosya.read())
            except: return 0
        return 0

    def rekoru_kaydet(self):
        try:
            with open(self.rekor_dosyasi, "w") as dosya:
                dosya.write(str(self.rekor))
        except: pass

    def sifirla(self):
        self.oyuncu_x = ayarlar.EKRAN_GENISLIK // 2
        self.oyuncu_y = ayarlar.EKRAN_YUKSEKLIK - 150
        self.oyuncu_w = 80
        self.oyuncu_h = 120
        self.hiz_x = 0
        self.nesneler = [] 
        self.skor = 0
        self.zemin_hizi = 10
        self.bg_y1 = 0
        self.bg_y2 = -ayarlar.EKRAN_YUKSEKLIK
        self.oyun_bitti = False

        # Ses açıksa ve müzik durmuşsa başlat
        if self.ses_acik and self.ses_modu:
             if pygame.mixer.music.get_busy() == False:
                try: pygame.mixer.music.play(-1)
                except: pass

    def baslat(self):
        self.oyun_aktif = True
        self.sifirla()

    def menu_kontrol(self, pos):
        if not self.oyun_aktif:
            # BAŞLA TIKLANIRSA
            if self.btn_basla.collidepoint(pos):
                self.baslat()
            
            # ÇIKIŞ TIKLANIRSA
            elif self.btn_cikis.collidepoint(pos):
                return "CIKIS"
            
            # SES BUTONU TIKLANIRSA
            elif self.btn_ses.collidepoint(pos):
                self.ses_acik = not self.ses_acik # Durumu tersine çevir (Açıksa kapat, kapalıysa aç)
                
                if self.ses_modu:
                    if self.ses_acik:
                        # Sesi açtıysa müziği başlat
                        try: pygame.mixer.music.play(-1)
                        except: pass
                    else:
                        # Sesi kapattıysa müziği durdur
                        try: pygame.mixer.music.stop()
                        except: pass

        elif self.oyun_bitti:
            self.baslat()

    def guncelle(self, kafa_yaw):
        if not self.oyun_aktif or self.oyun_bitti: return

        # Kafa Hareketi
        if kafa_yaw < -5: self.hiz_x = 8
        elif kafa_yaw > 5: self.hiz_x = -8
        else: self.hiz_x = 0
        
        self.oyuncu_x += self.hiz_x
        if self.oyuncu_x < 50: self.oyuncu_x = 50
        if self.oyuncu_x > ayarlar.EKRAN_GENISLIK - 50 - self.oyuncu_w:
            self.oyuncu_x = ayarlar.EKRAN_GENISLIK - 50 - self.oyuncu_w

        # Arkaplan
        self.bg_y1 += self.zemin_hizi
        self.bg_y2 += self.zemin_hizi
        if self.bg_y1 >= ayarlar.EKRAN_YUKSEKLIK: self.bg_y1 = -ayarlar.EKRAN_YUKSEKLIK
        if self.bg_y2 >= ayarlar.EKRAN_YUKSEKLIK: self.bg_y2 = -ayarlar.EKRAN_YUKSEKLIK

        # Nesne Üretme
        if random.randint(0, 100) < 6:
            secenekler = ["tas", "tas", "tas", "tas", "altin", "elma", "su", "hamburger"]
            tur = random.choice(secenekler)
            x_pos = random.randint(50, ayarlar.EKRAN_GENISLIK - 100)
            boyut_w, boyut_h = self.resim_boyutlari[tur]
            yeni_nesne = {"rect": pygame.Rect(x_pos, -100, boyut_w, boyut_h), "tur": tur}
            
            cakisma = False
            for n in self.nesneler:
                if yeni_nesne["rect"].colliderect(n["rect"]): cakisma = True
            if not cakisma:
                self.nesneler.append(yeni_nesne)

        # Hareket ve Çarpışma
        oyuncu_rect = pygame.Rect(self.oyuncu_x, self.oyuncu_y, self.oyuncu_w, self.oyuncu_h).inflate(-30, -30)

        for nesne in self.nesneler[:]:
            nesne["rect"].y += self.zemin_hizi
            
            if oyuncu_rect.colliderect(nesne["rect"]):
                tur = nesne["tur"]
                if tur == "tas":
                    # --- KAYA SESİ (Sadece ses açıksa) ---
                    if self.ses_acik and self.ses_kaya:
                        try: self.ses_kaya.play()
                        except: pass
                        
                    self.oyun_bitti = True
                    if self.skor > self.rekor:
                        self.rekor = self.skor
                        self.rekoru_kaydet()
                elif tur == "hamburger":
                    self.skor -= 10
                    if self.skor < 0: self.skor = 0
                    self.nesneler.remove(nesne)
                else:
                    # --- COIN SESİ (Sadece ses açıksa) ---
                    if self.ses_acik and self.ses_coin:
                        try: self.ses_coin.play()
                        except: pass
                        
                    self.skor += 10
                    self.nesneler.remove(nesne)
            elif nesne["rect"].y > ayarlar.EKRAN_YUKSEKLIK:
                self.nesneler.remove(nesne)

    def ciz(self):
        if not self.oyun_aktif:
            # MENÜ EKRANI
            if self.resim_modu: self.ekran.blit(self.gorseller["menu_bg"], (0,0))
            else: self.ekran.fill((40, 40, 60))
            
            # Başlık
            baslik = self.buyuk_font.render("SAĞLIKLI KOŞU OYUNU", True, ayarlar.SIYAH)
            baslik_rect = baslik.get_rect(center=(ayarlar.EKRAN_GENISLIK//2, 120))
            self.ekran.blit(baslik, baslik_rect)

            # 1. Başla Butonu
            pygame.draw.rect(self.ekran, ayarlar.BEYAZ, self.btn_basla, border_radius=10)
            yazi_basla = self.font.render("BAŞLA", True, ayarlar.SIYAH)
            self.ekran.blit(yazi_basla, yazi_basla.get_rect(center=self.btn_basla.center))

            # 2. Çıkış Butonu
            pygame.draw.rect(self.ekran, ayarlar.BEYAZ, self.btn_cikis, border_radius=10)
            yazi_cikis = self.font.render("ÇIKIŞ", True, ayarlar.SIYAH)
            self.ekran.blit(yazi_cikis, yazi_cikis.get_rect(center=self.btn_cikis.center))
            
            # 3. SES BUTONU (Renk Değiştiren)
            renk = ayarlar.YESIL if self.ses_acik else ayarlar.KIRMIZI
            yazi = "SES: AÇIK" if self.ses_acik else "SES: KAPALI"
            
            pygame.draw.rect(self.ekran, renk, self.btn_ses, border_radius=10)
            yazi_ses = self.font.render(yazi, True, ayarlar.SIYAH)
            self.ekran.blit(yazi_ses, yazi_ses.get_rect(center=self.btn_ses.center))

            # Rekor
            skor_yazi = self.font.render(f"En Yüksek Skor: {self.rekor}", True, ayarlar.BEYAZ)
            self.ekran.blit(skor_yazi, (20, ayarlar.EKRAN_YUKSEKLIK - 50))
        else:
            # OYUN EKRANI
            if self.resim_modu:
                self.ekran.blit(self.gorseller["yol"], (0, self.bg_y1))
                self.ekran.blit(self.gorseller["yol"], (0, self.bg_y2))
                self.ekran.blit(self.gorseller["oyuncu"], (self.oyuncu_x, self.oyuncu_y))
            else:
                self.ekran.fill(ayarlar.GRI)
                pygame.draw.rect(self.ekran, ayarlar.MAVI, (self.oyuncu_x, self.oyuncu_y, self.oyuncu_w, self.oyuncu_h))

            for nesne in self.nesneler:
                if self.resim_modu:
                    self.ekran.blit(self.gorseller[nesne["tur"]], nesne["rect"])
                else:
                    renk = ayarlar.YESIL
                    if nesne["tur"] == "tas": renk = ayarlar.SIYAH
                    elif nesne["tur"] == "hamburger": renk = ayarlar.KIRMIZI
                    elif nesne["tur"] == "altin": renk = ayarlar.SARI
                    pygame.draw.rect(self.ekran, renk, nesne["rect"])

            panel_genislik = 200
            panel_yukseklik = 80
            panel_x = ayarlar.EKRAN_GENISLIK - panel_genislik - 20
            panel_y = 15

            panel_yuzey = pygame.Surface((panel_genislik, panel_yukseklik))
            panel_yuzey.set_alpha(150)
            panel_yuzey.fill((0,0,0))
            self.ekran.blit(panel_yuzey, (panel_x, panel_y))

            skor_yazi = self.font.render(f"PUAN: {self.skor}", True, ayarlar.BEYAZ)
            rekor_yazi = self.font.render(f"REKOR: {self.rekor}", True, ayarlar.SARI)

            self.ekran.blit(skor_yazi, (panel_x + 10, panel_y + 10))
            self.ekran.blit(rekor_yazi, (panel_x + 10, panel_y + 45))

            if self.oyun_bitti:
                perde = pygame.Surface((ayarlar.EKRAN_GENISLIK, ayarlar.EKRAN_YUKSEKLIK))
                perde.set_alpha(150)
                perde.fill((100, 0, 0))
                self.ekran.blit(perde, (0,0))
                
                msg = self.buyuk_font.render("ÇARPTIN!", True, ayarlar.BEYAZ)
                msg2 = self.font.render("Tekrar oynamak için ekrana TIKLA", True, ayarlar.SARI)
                
                if self.skor == self.rekor and self.skor > 0:
                     rekor_msg = self.font.render("YENİ REKOR!", True, ayarlar.YESIL)
                     self.ekran.blit(rekor_msg, rekor_msg.get_rect(center=(ayarlar.EKRAN_GENISLIK//2, ayarlar.EKRAN_YUKSEKLIK//2 + 80)))

                self.ekran.blit(msg, msg.get_rect(center=(ayarlar.EKRAN_GENISLIK//2, ayarlar.EKRAN_YUKSEKLIK//2 - 20)))
                self.ekran.blit(msg2, msg2.get_rect(center=(ayarlar.EKRAN_GENISLIK//2, ayarlar.EKRAN_YUKSEKLIK//2 + 40)))

        pygame.display.flip()
        self.saat.tick(ayarlar.FPS)