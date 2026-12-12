# Game Ninja vs Musuh

Tahap 5 — versi lengkap: asap, suara, layar mulai & game over.

Game tembak-tembakan bertema ninja dengan Python dan Pygame: ninja biru
di bawah layar melempar shuriken ke ninja musuh merah yang turun dari
atas, lengkap dengan skor, bilah tenaga, 3 nyawa, bonus shuriken ganda
dan obat penyembuh, efek asap, serta layar mulai dan game over.

Tugas 1 Pemrograman Game — Rakan Gustian Muhammad Akbar (301250020),
Pengantar Pemrograman Game (MWCA009), Universitas Bale Bandung.

## Cara menjalankan

```
pip install -r requirements.txt
python main.py
```

## Kontrol

- Panah atau WASD: menggerakkan ninja
- Spasi: melempar shuriken (tahan untuk melempar terus)
- Spasi / Enter / R: mulai lagi setelah misi gagal

## Isi game

Ninja biru melawan ninja musuh merah di latar malam berbintang dengan
bulan, siluet gunung, dan rumpun bambu. Musuh yang kena shuriken
berubah jadi kepulan asap dan daun, kadang menjatuhkan bintang emas
(shuriken ganda selama 5 detik) atau botol obat (tenaga +30). Musuh
yang menabrak ninja menguras bilah tenaga; tenaga habis berarti nyawa
berkurang satu.

## Catatan dan atribusi aset

- Konsep permainan mengikuti struktur seri tutorial Shmup KidsCanCode
  (pemain di bawah, musuh turun, tembakan, skor, perisai/tenaga,
  nyawa, powerup, efek hancur, game over), tetapi tema dan kodenya
  dibuat sendiri.
- Sprite ninja, samurai, dan ikon hati: paket "Ninja Adventure"
  oleh Pixel-Boy dan AAA, lisensi CC0 (domain publik) —
  https://pixel-boy.itch.io/ninja-adventure-asset-pack
  Musuh merah adalah varian warna (tint) dari sprite tersebut.
- Shuriken dan bintang emas: "Shuriken pixel art" oleh Loel,
  lisensi CC0 — https://opengameart.org/content/shuriken-pixel-art
- Latar malam digambar di dalam kode; efek asap berupa partikel kode.
- Suara dibuat dari gelombang sinus di dalam kode; tanpa file suara
  dan tanpa musik latar.
