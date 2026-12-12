"""Game Ninja vs Musuh — tembak-tembakan bertema ninja.

Tugas 1 Pemrograman Game
Rakan Gustian Muhammad Akbar (301250020)
Pengantar Pemrograman Game (MWCA009), Universitas Bale Bandung

Konsep permainan mengikuti struktur seri tutorial Shmup KidsCanCode
(pemain di bawah, musuh turun dari atas, tembakan, skor, perisai,
nyawa, powerup, efek hancur, dan layar game over), tetapi tema dan
kodenya dibuat sendiri: ninja biru melawan ninja musuh merah dengan
shuriken. Sprite memakai aset CC0 (domain publik) dari paket
"Ninja Adventure" oleh Pixel-Boy dan AAA serta "Shuriken pixel art"
oleh Loel; latar malam digambar di kode. Suara dibuat dari gelombang
sinus di dalam kode, tanpa file suara dan tanpa musik latar.
"""

import math
import random
import sys
from array import array
from pathlib import Path

import pygame

# ---------------------------------------------------------------------------
# Pengaturan permainan
# ---------------------------------------------------------------------------
CONFIG = {
    "lebar": 480,
    "tinggi": 600,
    "fps": 60,
    "jumlah_musuh": 8,
    "kecepatan_ninja": 340,       # piksel per detik
    "kecepatan_shuriken": 620,    # piksel per detik
    "jeda_lempar": 0.22,          # detik antar lemparan shuriken
    "durasi_ganda": 5.0,          # detik shuriken ganda
    "peluang_bonus": 0.12,        # peluang musuh menjatuhkan bonus
    "lama_sembunyi": 1.0,         # detik ninja hilang setelah kalah
}

WARNA = {
    "putih": (255, 255, 255),
    "hitam": (10, 10, 18),
    "kulit": (242, 200, 160),
    "biru": (38, 74, 160),
    "biru_gelap": (22, 42, 96),
    "merah": (176, 32, 40),
    "merah_gelap": (110, 18, 28),
    "emas": (255, 196, 48),
    "hijau": (64, 210, 110),
    "baja": (205, 212, 222),
    "baja_gelap": (120, 130, 145),
    "asap": (180, 188, 200),
    "daun": (74, 160, 84),
}


# ---------------------------------------------------------------------------
# Gambar yang dibuat dari kode (tanpa file aset)
# ---------------------------------------------------------------------------
def buat_latar():
    """Latar malam: langit gelap, bintang, bulan, gunung, dan bambu."""
    latar = pygame.Surface((CONFIG["lebar"], CONFIG["tinggi"]))
    # Langit malam bergradasi dari biru sangat gelap ke ungu gelap.
    for y in range(CONFIG["tinggi"]):
        t = y / CONFIG["tinggi"]
        warna = (int(8 + 22 * t), int(12 + 16 * t), int(38 + 30 * t))
        pygame.draw.line(latar, warna, (0, y), (CONFIG["lebar"], y))
    # Bintang-bintang kecil (posisi tetap agar tidak berkedip).
    acak = random.Random(2026)
    for _ in range(110):
        x = acak.randrange(CONFIG["lebar"])
        y = acak.randrange(430)
        r = acak.choice([1, 1, 1, 2])
        pygame.draw.circle(latar, (220, 228, 245), (x, y), r)
    # Bulan purnama di kanan atas.
    pygame.draw.circle(latar, (245, 240, 210), (402, 78), 34)
    pygame.draw.circle(latar, (228, 220, 188), (388, 66), 7)
    pygame.draw.circle(latar, (232, 224, 196), (414, 92), 5)
    # Siluet gunung di belakang.
    pygame.draw.polygon(latar, (26, 34, 64),
                        [(0, 600), (0, 470), (110, 390), (220, 480),
                         (330, 400), (480, 490), (480, 600)])
    pygame.draw.polygon(latar, (16, 22, 44),
                        [(0, 600), (0, 530), (150, 460), (300, 540),
                         (480, 470), (480, 600)])
    # Rumpun bambu di sisi kiri dan kanan.
    for dasar_x, tinggi in ((14, 300), (34, 240), (446, 280), (464, 330)):
        atas = CONFIG["tinggi"] - tinggi
        pygame.draw.line(latar, (34, 92, 58), (dasar_x, CONFIG["tinggi"]),
                         (dasar_x, atas), 7)
        for ruas in range(atas + 26, CONFIG["tinggi"], 42):
            pygame.draw.line(latar, (22, 64, 40),
                             (dasar_x - 4, ruas), (dasar_x + 4, ruas), 3)
        for i in range(5):
            daun_y = atas + 12 + i * 22
            arah = 1 if dasar_x < 240 else -1
            pygame.draw.polygon(latar, (44, 120, 66),
                                [(dasar_x, daun_y),
                                 (dasar_x + arah * 34, daun_y - 12),
                                 (dasar_x + arah * 6, daun_y + 6)])
    # Tanah gelap di bawah.
    pygame.draw.rect(latar, (12, 16, 30),
                     (0, CONFIG["tinggi"] - 26, CONFIG["lebar"], 26))
    return latar


FOLDER_ASET = Path(__file__).resolve().parent / "img"


def muat_gambar(nama, ukuran=None):
    """Memuat satu PNG dari folder img."""
    gambar = pygame.image.load(str(FOLDER_ASET / nama)).convert_alpha()
    if ukuran is not None:
        gambar = pygame.transform.scale(gambar, ukuran)
    return gambar


def tint_merah(gambar):
    """Mengubah sprite biru menjadi merah untuk musuh.

    Piksel yang dominan biru digeser warnanya ke merah: kanal biru
    menjadi merah, hijau dan biru ditekan. Warna kulit dan gelap
    dibiarkan apa adanya.
    """
    hasil = gambar.copy()
    for y in range(hasil.get_height()):
        for x in range(hasil.get_width()):
            r, g, b, a = hasil.get_at((x, y))
            if a > 0 and b > r + 20:
                hasil.set_at((x, y),
                             (min(255, b + 30), int(g * 0.42),
                              int(r * 0.55), a))
    return hasil


class Gambar:
    """Memuat semua sprite CC0 dari folder img sekali di awal.

    Ninja dan samurai dari paket "Ninja Adventure" (Pixel-Boy & AAA,
    CC0); musuh adalah varian merahnya lewat tint di kode. Shuriken
    dan bintang emas dari "Shuriken pixel art" oleh Loel (CC0).
    Ikon hati juga dari paket Ninja Adventure. Latar malam digambar
    di kode oleh buat_latar().
    """

    def __init__(self):
        self.latar = buat_latar()
        self.ninja = [muat_gambar(f"ninja_{i}.png") for i in range(4)]
        self.ninja_kecil = pygame.transform.scale(self.ninja[0], (24, 24))
        samurai = [muat_gambar(f"samurai_{i}.png") for i in range(4)]
        # Musuh: ninja merah dan samurai merah, dua ukuran.
        self.musuh = []
        for rangkaian in (self.ninja, samurai):
            merah = [tint_merah(bingkai) for bingkai in rangkaian]
            self.musuh.append(merah)
            self.musuh.append(
                [pygame.transform.scale(b, (60, 60)) for b in merah])
        self.shuriken = muat_gambar("shuriken.png")
        self.bonus = {"ganda": muat_gambar("bintang.png"),
                      "obat": muat_gambar("hati.png")}


class PembuatSuara:
    """Membuat efek suara dari gelombang sinus; tanpa file audio."""

    def __init__(self):
        try:
            pygame.mixer.init()
            self.aktif = True
        except pygame.error:
            self.aktif = False
        self.lempar = self._nada(1100, 0.08, 0.10, turun=True)
        self.kena = self._nada(180, 0.22, 0.26, turun=True)
        self.bonus = self._nada(700, 0.10, 0.16, turun=False)
        self.bonus2 = self._nada(1050, 0.12, 0.16, turun=False)
        self.kalah = self._nada(110, 0.5, 0.32, turun=True)

    def _nada(self, frekuensi, durasi, volume, turun):
        if not self.aktif:
            return None
        try:
            laju = pygame.mixer.get_init()[0]
        except (TypeError, pygame.error):
            return None
        jumlah = int(laju * durasi)
        sampel = array("h")
        for i in range(jumlah):
            t = i / jumlah
            nada = frekuensi * (1 - 0.6 * t) if turun \
                else frekuensi * (1 + 0.5 * t)
            nilai = int(32767 * volume * (1 - t)
                        * math.sin(2 * math.pi * nada * i / laju))
            sampel.append(nilai)
            sampel.append(nilai)  # stereo: kiri dan kanan sama
        return pygame.mixer.Sound(buffer=sampel.tobytes())

    @staticmethod
    def mainkan(suara):
        if suara is not None:
            suara.play()


# ---------------------------------------------------------------------------
# Sprite
# ---------------------------------------------------------------------------
class Ninja(pygame.sprite.Sprite):
    """Ninja pemain: gerak 4 arah, lempar shuriken, ambil bonus."""

    def __init__(self, gambar):
        super().__init__()
        self.bingkai = gambar.ninja
        self.image = self.bingkai[0]
        self.rect = self.image.get_rect(
            centerx=CONFIG["lebar"] // 2, bottom=CONFIG["tinggi"] - 10)
        self.waktu_animasi = 0.0
        self.posisi = pygame.Vector2(self.rect.center)
        self.tenaga = 100
        self.nyawa = 3
        self.level_shuriken = 1
        self.sisa_ganda = 0.0
        self.sisa_jeda = 0.0
        self.tersembunyi = False
        self.waktu_sembunyi = 0.0

    def gerak(self, dt, tombol):
        """Gerak dengan Vector2 + delta time; diagonal dinormalisasi."""
        if self.tersembunyi:
            self.waktu_sembunyi -= dt
            if self.waktu_sembunyi <= 0:
                self.tersembunyi = False
                self.posisi.update(CONFIG["lebar"] // 2,
                                   CONFIG["tinggi"] - 37)
                self.rect.center = (round(self.posisi.x),
                                    round(self.posisi.y))
            return
        arah = pygame.Vector2(0, 0)
        if tombol[pygame.K_LEFT] or tombol[pygame.K_a]:
            arah.x -= 1
        if tombol[pygame.K_RIGHT] or tombol[pygame.K_d]:
            arah.x += 1
        if tombol[pygame.K_UP] or tombol[pygame.K_w]:
            arah.y -= 1
        if tombol[pygame.K_DOWN] or tombol[pygame.K_s]:
            arah.y += 1
        if arah.length_squared() > 0:
            arah = arah.normalize()
        self.posisi += arah * CONFIG["kecepatan_ninja"] * dt
        # Animasi langkah: ganti frame saat ninja bergerak.
        if arah.length_squared() > 0:
            self.waktu_animasi += dt
            indeks = int(self.waktu_animasi / 0.14) % len(self.bingkai)
        else:
            indeks = 0
        tengah = self.rect.center
        self.image = self.bingkai[indeks]
        self.rect = self.image.get_rect(center=tengah)
        self.posisi.x = max(26, min(CONFIG["lebar"] - 26, self.posisi.x))
        self.posisi.y = max(30, min(CONFIG["tinggi"] - 30, self.posisi.y))
        self.rect.center = (round(self.posisi.x), round(self.posisi.y))
        self.sisa_jeda = max(0.0, self.sisa_jeda - dt)
        if self.level_shuriken >= 2:
            self.sisa_ganda -= dt
            if self.sisa_ganda <= 0:
                self.level_shuriken = 1

    def boleh_lempar(self):
        return not self.tersembunyi and self.sisa_jeda <= 0

    def catat_lemparan(self):
        self.sisa_jeda = CONFIG["jeda_lempar"]

    def naikkan_shuriken(self):
        self.level_shuriken = 2
        self.sisa_ganda = CONFIG["durasi_ganda"]

    def tambah_tenaga(self, jumlah):
        self.tenaga = min(100, self.tenaga + jumlah)

    def sembunyikan(self):
        self.tersembunyi = True
        self.waktu_sembunyi = CONFIG["lama_sembunyi"]
        self.rect.center = (CONFIG["lebar"] // 2, CONFIG["tinggi"] + 200)


class Musuh(pygame.sprite.Sprite):
    """Ninja musuh merah yang turun dari atas sambil bergoyang."""

    def __init__(self, gambar):
        super().__init__()
        self.bingkai = random.choice(gambar.musuh)
        self.image = self.bingkai[0]
        self.rect = self.image.get_rect()
        self.waktu_animasi = random.uniform(0, 1)
        self.radius = max(14, int(self.rect.width * 0.45))
        self.nilai = max(10, 70 - self.radius)
        self.posisi = pygame.Vector2(
            random.randrange(40, CONFIG["lebar"] - 40),
            random.randrange(-180, -50))
        self.kecepatan_turun = random.uniform(90, 230)
        self.goyang = random.uniform(0, math.tau)
        self.lebar_goyang = random.uniform(20, 60)
        self.sudut = 0.0
        self.rect.center = (round(self.posisi.x), round(self.posisi.y))

    def update(self, dt):
        self.posisi.y += self.kecepatan_turun * dt
        self.goyang += dt * 2.2
        x = self.posisi.x + math.sin(self.goyang) * self.lebar_goyang * dt
        self.sudut = math.sin(self.goyang) * 14  # miring kiri-kanan
        self.waktu_animasi += dt
        indeks = int(self.waktu_animasi / 0.16) % len(self.bingkai)
        self.image = pygame.transform.rotate(self.bingkai[indeks],
                                             self.sudut)
        self.rect = self.image.get_rect(center=(round(x),
                                                round(self.posisi.y)))
        if self.rect.top > CONFIG["tinggi"] + 12:
            # Muncul lagi dari atas dengan kecepatan baru.
            self.posisi.update(
                random.randrange(40, CONFIG["lebar"] - 40),
                random.randrange(-180, -50))
            self.kecepatan_turun = random.uniform(90, 230)
            self.rect.center = (round(self.posisi.x),
                                round(self.posisi.y))


class Shuriken(pygame.sprite.Sprite):
    """Bintang lempar yang melesat ke atas sambil berputar."""

    def __init__(self, gambar, x, y):
        super().__init__()
        self.gambar_asli = gambar.shuriken
        self.image = self.gambar_asli
        self.rect = self.image.get_rect(center=(x, y))
        self.posisi = pygame.Vector2(x, y)
        self.sudut = random.uniform(0, 360)

    def update(self, dt):
        self.posisi.y -= CONFIG["kecepatan_shuriken"] * dt
        self.sudut = (self.sudut + 900 * dt) % 360
        self.image = pygame.transform.rotate(self.gambar_asli, self.sudut)
        self.rect = self.image.get_rect(
            center=(round(self.posisi.x), round(self.posisi.y)))
        if self.rect.bottom < 0:
            self.kill()


class BonusJatuh(pygame.sprite.Sprite):
    """Bonus jatuh: 'ganda' = shuriken ganda, 'obat' = tenaga +30."""

    def __init__(self, gambar, x, y):
        super().__init__()
        self.jenis = random.choice(["ganda", "obat"])
        self.image = gambar.bonus[self.jenis]
        self.rect = self.image.get_rect(center=(x, y))
        self.posisi = pygame.Vector2(x, y)

    def update(self, dt):
        self.posisi.y += 150 * dt
        self.rect.center = (round(self.posisi.x), round(self.posisi.y))
        if self.rect.top > CONFIG["tinggi"]:
            self.kill()


class Asap(pygame.sprite.Sprite):
    """Kepulan asap dan daun beterbangan saat musuh kena shuriken."""

    def __init__(self, x, y, besar=False):
        super().__init__()
        self.ukuran = 84 if besar else 58
        self.image = pygame.Surface((self.ukuran, self.ukuran),
                                    pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.umur = 0.0
        self.lama = 0.55
        self.partikel = []
        for _ in range(14 if besar else 10):
            sudut = random.uniform(0, math.tau)
            laju = random.uniform(30, 110)
            self.partikel.append({
                "x": self.ukuran / 2, "y": self.ukuran / 2,
                "vx": math.cos(sudut) * laju,
                "vy": math.sin(sudut) * laju - 30,
                "r": random.uniform(4, 9),
                "daun": random.random() < 0.4,
            })
        self._gambar()

    def _gambar(self):
        self.image.fill((0, 0, 0, 0))
        sisa = max(0.0, 1 - self.umur / self.lama)
        for p in self.partikel:
            if p["daun"]:
                warna = WARNA["daun"] + (int(230 * sisa),)
                pygame.draw.ellipse(
                    self.image, warna,
                    (p["x"] - 6, p["y"] - 3, 12, 6))
            else:
                warna = WARNA["asap"] + (int(190 * sisa),)
                pygame.draw.circle(self.image, warna,
                                   (round(p["x"]), round(p["y"])),
                                   round(p["r"] * (1.6 - sisa)))

    def update(self, dt):
        self.umur += dt
        if self.umur >= self.lama:
            self.kill()
            return
        for p in self.partikel:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] -= 40 * dt  # asap naik perlahan
        self._gambar()


# ---------------------------------------------------------------------------
# Permainan
# ---------------------------------------------------------------------------
class Permainan:
    """Memegang seluruh keadaan game: state, grup sprite, skor, HUD."""

    def __init__(self):
        self.gambar_aset = Gambar()
        self.suara = PembuatSuara()
        self.font_kecil = pygame.font.Font(None, 30)
        self.font_besar = pygame.font.Font(None, 76)
        self.font_sedang = pygame.font.Font(None, 36)
        self.state = "mulai"  # mulai | main | selesai
        self.asap_kekalahan = None
        self.mulai_baru()
        self.state = "mulai"  # layar mulai dulu; Spasi memulai misi

    def mulai_baru(self):
        self.ninja = Ninja(self.gambar_aset)
        self.semua = pygame.sprite.Group(self.ninja)
        self.musuh = pygame.sprite.Group()
        self.shuriken = pygame.sprite.Group()
        self.bonus = pygame.sprite.Group()
        self.skor = 0
        for _ in range(CONFIG["jumlah_musuh"]):
            self.tambah_musuh()
        self.state = "main"

    def tambah_musuh(self):
        musuh = Musuh(self.gambar_aset)
        self.musuh.add(musuh)
        self.semua.add(musuh)

    # -- lemparan ------------------------------------------------------------
    def lempar(self):
        ninja = self.ninja
        if not ninja.boleh_lempar():
            return
        ninja.catat_lemparan()
        self.suara.mainkan(self.suara.lempar)
        if ninja.level_shuriken >= 2:
            posisi = [ninja.rect.left, ninja.rect.right]
            titik_y = ninja.rect.centery
        else:
            posisi = [ninja.rect.centerx]
            titik_y = ninja.rect.top
        for x in posisi:
            bintang = Shuriken(self.gambar_aset, x, titik_y)
            self.shuriken.add(bintang)
            self.semua.add(bintang)

    # -- update --------------------------------------------------------------
    def update(self, dt, tombol):
        if self.state == "mulai":
            if tombol[pygame.K_SPACE] or tombol[pygame.K_RETURN]:
                self.mulai_baru()
            return
        if self.state == "selesai":
            if tombol[pygame.K_SPACE] or tombol[pygame.K_RETURN] \
                    or tombol[pygame.K_r]:
                self.mulai_baru()
            return

        self.ninja.gerak(dt, tombol)
        if tombol[pygame.K_SPACE]:
            self.lempar()
        self.semua.update(dt)

        # Shuriken mengenai musuh: skor, asap, kadang bonus jatuh.
        kena = pygame.sprite.groupcollide(
            self.musuh, self.shuriken, True, True)
        for musuh_kena in kena:
            self.skor += musuh_kena.nilai
            self.suara.mainkan(self.suara.kena)
            self.semua.add(Asap(*musuh_kena.rect.center))
            if random.random() < CONFIG["peluang_bonus"]:
                bonus = BonusJatuh(self.gambar_aset,
                                   *musuh_kena.rect.center)
                self.bonus.add(bonus)
                self.semua.add(bonus)
            self.tambah_musuh()

        # Ninja mengambil bonus yang jatuh.
        for bonus in pygame.sprite.spritecollide(
                self.ninja, self.bonus, True):
            if bonus.jenis == "ganda":
                self.ninja.naikkan_shuriken()
                self.suara.mainkan(self.suara.bonus2)
            else:
                self.ninja.tambah_tenaga(30)
                self.suara.mainkan(self.suara.bonus)

        # Musuh menabrak ninja: tenaga berkurang, nyawa bisa hilang.
        if not self.ninja.tersembunyi:
            tabrakan = pygame.sprite.spritecollide(
                self.ninja, self.musuh, True, pygame.sprite.collide_circle)
            for musuh_kena in tabrakan:
                self.ninja.tenaga -= musuh_kena.radius * 2
                self.semua.add(Asap(*musuh_kena.rect.center))
                self.tambah_musuh()
                if self.ninja.tenaga <= 0:
                    self.ninja.nyawa -= 1
                    self.ninja.tenaga = 100
                    self.suara.mainkan(self.suara.kalah)
                    asap = Asap(*self.ninja.rect.center, besar=True)
                    self.semua.add(asap)
                    self.asap_kekalahan = asap
                    self.ninja.sembunyikan()

        # Nyawa habis dan asap kekalahan selesai -> misi gagal.
        if self.ninja.nyawa <= 0 and self.asap_kekalahan is not None \
                and not self.asap_kekalahan.alive():
            self.state = "selesai"

    # -- gambar --------------------------------------------------------------
    def tulis_teks(self, layar, teks, font, x, y, warna=WARNA["putih"]):
        permukaan = font.render(teks, True, warna)
        layar.blit(permukaan, permukaan.get_rect(center=(x, y)))

    def gambar_bilah_tenaga(self, layar, x, y, persen):
        persen = max(0, min(100, persen))
        pygame.draw.rect(layar, WARNA["putih"], (x - 2, y - 2, 104, 14), 2)
        warna_isi = WARNA["hijau"] if persen > 30 else (240, 70, 70)
        pygame.draw.rect(layar, warna_isi, (x, y, int(persen), 10))

    def gambar(self, layar):
        layar.blit(self.gambar_aset.latar, (0, 0))
        if self.state == "mulai":
            self.tulis_teks(layar, "NINJA", self.font_besar,
                            CONFIG["lebar"] // 2, CONFIG["tinggi"] // 4,
                            WARNA["emas"])
            self.tulis_teks(layar, "Lawan ninja musuh merah!",
                            self.font_sedang, CONFIG["lebar"] // 2,
                            CONFIG["tinggi"] // 2 - 40)
            self.tulis_teks(layar, "Panah/WASD gerak, Spasi lempar shuriken",
                            self.font_kecil, CONFIG["lebar"] // 2,
                            CONFIG["tinggi"] // 2)
            self.tulis_teks(layar, "Tekan Spasi untuk mulai",
                            self.font_kecil, CONFIG["lebar"] // 2,
                            CONFIG["tinggi"] * 3 // 4, WARNA["emas"])
            return
        for sprite in self.semua:
            if sprite is self.ninja and self.ninja.tersembunyi:
                continue
            layar.blit(sprite.image, sprite.rect)
        self.tulis_teks(layar, str(self.skor), self.font_kecil,
                        CONFIG["lebar"] // 2, 20)
        self.gambar_bilah_tenaga(layar, 10, 10, self.ninja.tenaga)
        for i in range(max(0, self.ninja.nyawa)):
            layar.blit(self.gambar_aset.ninja_kecil,
                       (CONFIG["lebar"] - 86 + i * 26, 6))
        if self.state == "selesai":
            gelap = pygame.Surface((CONFIG["lebar"], CONFIG["tinggi"]),
                                   pygame.SRCALPHA)
            gelap.fill((0, 0, 0, 170))
            layar.blit(gelap, (0, 0))
            self.tulis_teks(layar, "MISI GAGAL", self.font_besar,
                            CONFIG["lebar"] // 2, CONFIG["tinggi"] // 2 - 70,
                            (240, 80, 80))
            self.tulis_teks(layar, f"Skor akhir: {self.skor}",
                            self.font_sedang, CONFIG["lebar"] // 2,
                            CONFIG["tinggi"] // 2)
            self.tulis_teks(layar, "Tekan Spasi untuk main lagi",
                            self.font_kecil, CONFIG["lebar"] // 2,
                            CONFIG["tinggi"] // 2 + 50, WARNA["emas"])


# ---------------------------------------------------------------------------
# Loop utama
# ---------------------------------------------------------------------------
def jalankan():
    pygame.init()
    layar = pygame.display.set_mode((CONFIG["lebar"], CONFIG["tinggi"]))
    pygame.display.set_caption("Ninja vs Musuh — Pygame")
    jam = pygame.time.Clock()
    permainan = Permainan()

    # --uji-frame N: keluar setelah N frame (untuk pengujian otomatis).
    uji_frame = 0
    if "--uji-frame" in sys.argv:
        uji_frame = int(sys.argv[sys.argv.index("--uji-frame") + 1])
    frame = 0
    berjalan = True
    while berjalan:
        dt = min(jam.tick(CONFIG["fps"]) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                berjalan = False
        permainan.update(dt, pygame.key.get_pressed())
        permainan.gambar(layar)
        pygame.display.flip()
        frame += 1
        if uji_frame and frame >= uji_frame:
            berjalan = False
    pygame.quit()


if __name__ == "__main__":
    jalankan()
