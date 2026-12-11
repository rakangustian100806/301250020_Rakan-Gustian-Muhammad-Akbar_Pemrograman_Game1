"""Game Shmup (shoot 'em up) sederhana dengan Python dan Pygame.

Tugas 1 Pemrograman Game - Rakan Gustian Muhammad Akbar (301250020).
Semua gambar sprite digambar dengan kode, jadi tidak butuh file aset.
"""

import math
from array import array
import random
import sys

import pygame

WIDTH = 480
HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (8, 10, 26)
YELLOW = (255, 214, 64)
CYAN = (64, 224, 255)
GREEN = (64, 220, 120)
RED = (240, 80, 80)
GREY = (150, 150, 160)


def buat_gambar_pemain():
    """Menggambar pesawat pemain dengan polygon."""
    gambar = pygame.Surface((44, 40), pygame.SRCALPHA)
    badan = [(22, 0), (30, 18), (44, 36), (30, 32), (26, 40),
             (18, 40), (14, 32), (0, 36), (14, 18)]
    pygame.draw.polygon(gambar, CYAN, badan)
    pygame.draw.polygon(gambar, WHITE, badan, 2)
    pygame.draw.circle(gambar, YELLOW, (22, 16), 5)
    pygame.draw.polygon(gambar, RED, [(18, 40), (26, 40), (22, 48 - 8)])
    return gambar


class Pemain(pygame.sprite.Sprite):
    """Pesawat pemain yang digerakkan dengan tombol panah atau WASD."""

    def __init__(self):
        super().__init__()
        self.image = buat_gambar_pemain()
        self.rect = self.image.get_rect(centerx=WIDTH // 2, bottom=HEIGHT - 16)
        self.posisi = pygame.Vector2(self.rect.center)
        self.kecepatan = 330
        self.jeda_tembak = 0

    def update(self, dt, tombol):
        arah = pygame.Vector2(0, 0)
        if pygame.K_LEFT in tombol or pygame.K_a in tombol:
            arah.x -= 1
        if pygame.K_RIGHT in tombol or pygame.K_d in tombol:
            arah.x += 1
        if pygame.K_UP in tombol or pygame.K_w in tombol:
            arah.y -= 1
        if pygame.K_DOWN in tombol or pygame.K_s in tombol:
            arah.y += 1
        if arah.length_squared() > 0:
            arah = arah.normalize()
        self.posisi += arah * self.kecepatan * dt
        self.posisi.x = max(22, min(WIDTH - 22, self.posisi.x))
        self.posisi.y = max(24, min(HEIGHT - 24, self.posisi.y))
        self.rect.center = (round(self.posisi.x), round(self.posisi.y))


def buat_gambar_meteor(ukuran):
    """Menggambar meteor sebagai polygon tidak beraturan berwarna cokelat."""
    gambar = pygame.Surface((ukuran, ukuran), pygame.SRCALPHA)
    titik = []
    for i in range(9):
        sudut = i * math.tau / 9
        jari = ukuran / 2 * random.uniform(0.72, 1.0)
        titik.append((ukuran / 2 + jari * math.cos(sudut),
                      ukuran / 2 + jari * math.sin(sudut)))
    pygame.draw.polygon(gambar, (146, 104, 72), titik)
    pygame.draw.polygon(gambar, (92, 64, 44), titik, 3)
    for _ in range(4):
        x = random.randrange(ukuran // 4, ukuran * 3 // 4)
        y = random.randrange(ukuran // 4, ukuran * 3 // 4)
        pygame.draw.circle(gambar, (110, 78, 54), (x, y), max(2, ukuran // 10))
    return gambar


class Meteor(pygame.sprite.Sprite):
    """Musuh berupa meteor yang turun dari atas layar sambil berputar."""

    def __init__(self):
        super().__init__()
        ukuran = random.choice([30, 38, 46, 56])
        self.gambar_asli = buat_gambar_meteor(ukuran)
        self.image = self.gambar_asli
        self.rect = self.image.get_rect(
            center=(random.randrange(30, WIDTH - 30), random.randrange(-160, -40)))
        self.posisi = pygame.Vector2(self.rect.center)
        self.kecepatan = pygame.Vector2(random.uniform(-35, 35),
                                        random.uniform(90, 230))
        self.sudut = 0
        self.putaran = random.uniform(-90, 90)
        self.radius = ukuran // 2 - 4

    def update(self, dt):
        self.posisi += self.kecepatan * dt
        self.sudut = (self.sudut + self.putaran * dt) % 360
        self.image = pygame.transform.rotate(self.gambar_asli, self.sudut)
        self.rect = self.image.get_rect(center=(round(self.posisi.x),
                                                round(self.posisi.y)))
        if self.rect.top > HEIGHT + 10 or self.rect.right < -20 or self.rect.left > WIDTH + 20:
            self.__init__()  # muncul lagi dari atas


class Peluru(pygame.sprite.Sprite):
    """Peluru yang ditembakkan pemain ke atas."""

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((6, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, YELLOW, (0, 0, 6, 16))
        pygame.draw.ellipse(self.image, WHITE, (2, 2, 2, 8))
        self.rect = self.image.get_rect(center=(x, y))
        self.posisi = pygame.Vector2(x, y)

    def update(self, dt):
        self.posisi.y -= 560 * dt
        self.rect.center = (round(self.posisi.x), round(self.posisi.y))
        if self.rect.bottom < 0:
            self.kill()


class PowerUp(pygame.sprite.Sprite):
    """Bonus jatuh: 'gun' untuk tembakan ganda, 'shield' untuk perisai."""

    def __init__(self, x, y):
        super().__init__()
        self.jenis = random.choice(["gun", "shield"])
        self.image = pygame.Surface((26, 26), pygame.SRCALPHA)
        warna = YELLOW if self.jenis == "gun" else GREEN
        pygame.draw.circle(self.image, warna, (13, 13), 12)
        pygame.draw.circle(self.image, WHITE, (13, 13), 12, 2)
        if self.jenis == "gun":
            pygame.draw.line(self.image, BLACK, (9, 18), (9, 8), 3)
            pygame.draw.line(self.image, BLACK, (17, 18), (17, 8), 3)
        else:
            pygame.draw.polygon(self.image, BLACK,
                                [(13, 6), (19, 9), (18, 16), (13, 20), (8, 16), (7, 9)])
        self.rect = self.image.get_rect(center=(x, y))
        self.posisi = pygame.Vector2(x, y)

    def update(self, dt):
        self.posisi.y += 150 * dt
        self.rect.center = (round(self.posisi.x), round(self.posisi.y))
        if self.rect.top > HEIGHT:
            self.kill()


def buat_nada(frekuensi, durasi=0.12, volume=0.25):
    """Membuat bunyi nada sederhana tanpa file suara eksternal."""
    try:
        laju = pygame.mixer.get_init()[0]
    except (TypeError, pygame.error):
        return None
    jumlah = int(laju * durasi)
    sampel = array("h")
    for i in range(jumlah):
        redam = 1 - i / jumlah
        nilai = int(32767 * volume * redam *
                    math.sin(2 * math.pi * frekuensi * i / laju))
        sampel.append(nilai)
        sampel.append(nilai)  # stereo: kanal kiri dan kanan sama
    return pygame.mixer.Sound(buffer=sampel.tobytes())


class Ledakan:
    """Partikel ledakan sederhana yang menyebar lalu memudar."""

    def __init__(self, x, y, warna=YELLOW):
        self.partikel = []
        for _ in range(26):
            sudut = random.uniform(0, math.tau)
            cepat = random.uniform(40, 240)
            self.partikel.append({
                "pos": pygame.Vector2(x, y),
                "vel": pygame.Vector2(math.cos(sudut), math.sin(sudut)) * cepat,
                "umur": random.uniform(0.35, 0.7),
                "warna": random.choice([warna, RED, WHITE]),
            })

    def update(self, dt):
        for p in self.partikel:
            p["pos"] += p["vel"] * dt
            p["vel"] *= 0.92
            p["umur"] -= dt
        self.partikel = [p for p in self.partikel if p["umur"] > 0]

    def gambar(self, layar):
        for p in self.partikel:
            pygame.draw.circle(layar, p["warna"],
                               (round(p["pos"].x), round(p["pos"].y)),
                               max(1, int(p["umur"] * 6)))

    @property
    def selesai(self):
        return not self.partikel


class Game:
    """Menampung keadaan permainan dan menggambar satu frame."""

    def __init__(self):
        self.pemain = Pemain()
        self.meteor = pygame.sprite.Group(Meteor() for _ in range(8))
        self.peluru = pygame.sprite.Group()
        self.powerup = pygame.sprite.Group()
        self.shield = 100
        self.nyawa = 3
        self.tembakan_ganda = 0  # sisa waktu powerup tembakan ganda
        self.kebal = 0           # sisa waktu kebal setelah kena meteor
        self.semua_sprite = pygame.sprite.Group(self.pemain, *self.meteor)
        self.skor = 0
        self.font = pygame.font.Font(None, 30)
        self.font_besar = pygame.font.Font(None, 64)
        self.ledakan = []
        self.game_over = False
        self.suara_tembak = buat_nada(880, 0.07, 0.12)
        self.suara_ledak = buat_nada(140, 0.25, 0.3)
        self.suara_bonus = buat_nada(1320, 0.15, 0.18)
        self.bintang = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                         random.choice([1, 1, 2])) for _ in range(90)]

    def update(self, dt, tombol):
        if self.game_over:
            if pygame.K_r in tombol or pygame.K_RETURN in tombol:
                self.__init__()  # mulai lagi dari awal
            return
        self.pemain.update(dt, tombol)
        self.meteor.update(dt)
        self.peluru.update(dt)
        self.pemain.jeda_tembak -= dt
        if pygame.K_SPACE in tombol and self.pemain.jeda_tembak <= 0:
            self.pemain.jeda_tembak = 0.22
            posisi_x = [self.pemain.rect.centerx]
            if self.tembakan_ganda > 0:
                posisi_x = [self.pemain.rect.centerx - 14,
                            self.pemain.rect.centerx + 14]
            if self.suara_tembak:
                self.suara_tembak.play()
            for x in posisi_x:
                peluru = Peluru(x, self.pemain.rect.top)
                self.peluru.add(peluru)
                self.semua_sprite.add(peluru)
        # Tabrakan peluru dengan meteor: keduanya hilang, skor bertambah.
        kena = pygame.sprite.groupcollide(self.meteor, self.peluru, True, True)
        for meteor_kena in kena:
            self.skor += 10
            self.ledakan.append(Ledakan(*meteor_kena.rect.center))
            if self.suara_ledak:
                self.suara_ledak.play()
            if random.random() < 0.18:
                bonus = PowerUp(*meteor_kena.rect.center)
                self.powerup.add(bonus)
                self.semua_sprite.add(bonus)
            meteor_baru = Meteor()
            self.meteor.add(meteor_baru)
            self.semua_sprite.add(meteor_baru)
        self.powerup.update(dt)
        self.tembakan_ganda = max(0, self.tembakan_ganda - dt)
        self.kebal = max(0, self.kebal - dt)
        # Pemain mengambil powerup.
        for bonus in pygame.sprite.spritecollide(self.pemain, self.powerup, True):
            if self.suara_bonus:
                self.suara_bonus.play()
            if bonus.jenis == "gun":
                self.tembakan_ganda = 6
            else:
                self.shield = min(100, self.shield + 40)
        # Meteor menabrak pemain mengurangi shield; shield habis = nyawa berkurang.
        if self.kebal <= 0:
            tabrakan = pygame.sprite.spritecollide(
                self.pemain, self.meteor, True, pygame.sprite.collide_circle)
            for _meteor in tabrakan:
                self.shield -= 34
                self.ledakan.append(Ledakan(*self.pemain.rect.center, CYAN))
                meteor_baru = Meteor()
                self.meteor.add(meteor_baru)
                self.semua_sprite.add(meteor_baru)
                if self.shield <= 0:
                    self.nyawa -= 1
                    self.shield = 100
                    self.kebal = 2
                    self.pemain.posisi.update(WIDTH // 2, HEIGHT - 44)
                    if self.nyawa <= 0:
                        self.game_over = True
        for ledakan in self.ledakan:
            ledakan.update(dt)
        self.ledakan = [l for l in self.ledakan if not l.selesai]
        # Bintang latar bergerak turun agar terasa pesawat sedang melaju.
        self.bintang = [(x, (y + 55 * dt) % HEIGHT, r)
                        for x, y, r in self.bintang]

    def gambar(self, layar):
        layar.fill(BLACK)
        for x, y, r in self.bintang:
            pygame.draw.circle(layar, WHITE, (int(x), int(y)), r)
        for sprite in self.semua_sprite:
            if sprite is self.pemain and self.kebal > 0 and int(self.kebal * 8) % 2:
                continue  # berkedip selama kebal
            layar.blit(sprite.image, sprite.rect)
        teks = self.font.render(f"Skor: {self.skor}", True, WHITE)
        layar.blit(teks, (12, 10))
        # Bilah shield di bawah skor.
        pygame.draw.rect(layar, GREY, (12, 42, 130, 12), 2)
        pygame.draw.rect(layar, GREEN, (14, 44, int(126 * self.shield / 100), 8))
        # Ikon nyawa berupa pesawat kecil di kanan atas.
        ikon = pygame.transform.scale(buat_gambar_pemain(), (24, 22))
        for i in range(max(0, self.nyawa)):
            layar.blit(ikon, (WIDTH - 34 - i * 30, 10))
        for ledakan in self.ledakan:
            ledakan.gambar(layar)
        if self.game_over:
            lapisan = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            lapisan.fill((0, 0, 0, 170))
            layar.blit(lapisan, (0, 0))
            judul = self.font_besar.render("GAME OVER", True, RED)
            layar.blit(judul, judul.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
            skor = self.font.render(f"Skor akhir: {self.skor}", True, WHITE)
            layar.blit(skor, skor.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            ulang = self.font.render("Tekan R untuk main lagi", True, YELLOW)
            layar.blit(ulang, ulang.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 44)))


def tombol_tertekan():
    """Mengubah keadaan keyboard Pygame menjadi set kode tombol."""
    keadaan = pygame.key.get_pressed()
    kode = [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
            pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s, pygame.K_SPACE,
            pygame.K_r, pygame.K_RETURN]
    return {k for k in kode if keadaan[k]}


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass  # tanpa perangkat suara game tetap berjalan
    layar = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Shmup Pygame")
    clock = pygame.time.Clock()
    game = Game()
    # Argumen --test-frames dipakai untuk pengujian otomatis tanpa layar.
    test_frames = 0
    if "--test-frames" in sys.argv:
        test_frames = int(sys.argv[sys.argv.index("--test-frames") + 1])
    frame = 0
    berjalan = True
    while berjalan:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                berjalan = False
        game.update(dt, tombol_tertekan())
        game.gambar(layar)
        pygame.display.flip()
        frame += 1
        if test_frames and frame >= test_frames:
            berjalan = False
    pygame.quit()


if __name__ == "__main__":
    main()
