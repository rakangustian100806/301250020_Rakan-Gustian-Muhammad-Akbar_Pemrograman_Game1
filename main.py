"""Game Shmup (shoot 'em up) sederhana dengan Python dan Pygame.

Tugas 1 Pemrograman Game - Rakan Gustian Muhammad Akbar (301250020).
Semua gambar sprite digambar dengan kode, jadi tidak butuh file aset.
"""

import math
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


class Game:
    """Menampung keadaan permainan dan menggambar satu frame."""

    def __init__(self):
        self.pemain = Pemain()
        self.semua_sprite = pygame.sprite.Group(self.pemain)
        self.bintang = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                         random.choice([1, 1, 2])) for _ in range(90)]

    def update(self, dt, tombol):
        self.pemain.update(dt, tombol)
        # Bintang latar bergerak turun agar terasa pesawat sedang melaju.
        self.bintang = [(x, (y + 55 * dt) % HEIGHT, r)
                        for x, y, r in self.bintang]

    def gambar(self, layar):
        layar.fill(BLACK)
        for x, y, r in self.bintang:
            pygame.draw.circle(layar, WHITE, (int(x), int(y)), r)
        self.semua_sprite.draw(layar)


def tombol_tertekan():
    """Mengubah keadaan keyboard Pygame menjadi set kode tombol."""
    keadaan = pygame.key.get_pressed()
    kode = [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
            pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s, pygame.K_SPACE]
    return {k for k in kode if keadaan[k]}


def main():
    pygame.init()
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
