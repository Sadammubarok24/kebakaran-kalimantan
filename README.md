# Bara di Bawah Gambut — Kebakaran Hutan Kalimantan (Sketchnote, 15 dtk)

Film pendek 15 detik (1920×1080, 24 fps) yang dibuat seluruhnya dari kode Canvas 2D dalam gaya **Sketchnote** (kertas dot-grid, fineliner hitam, spidol abu-abu 3 tingkat, satu aksen kuning sebagai benang merah bara api, dan tulisan tangan gores demi gores mengikuti kerangka glif) — tanpa narasi suara, diiringi foley pena/kertas dan skor akustik kayu.

## Pratinjau Storyboard
Setelah workflow **Render Storyboard** selesai di GitHub Actions, lembar storyboard 8 shot otomatis tersimpan di:
- [`preview/storyboard.png`](preview/storyboard.png)
- Hasil uji keterbacaan teks: [`preview/readcheck.txt`](preview/readcheck.txt)

## Dokumen Produksi
- Naskah & penyutradaraan: [`TREATMENT.md`](TREATMENT.md)
- Kredit & lisensi aset pihak ketiga: [`CREDITS`](CREDITS)
- Build satu perintah: [`build.sh`](build.sh)

## Render di GitHub Actions
1. **Storyboard (otomatis & manual):** tab **Actions → Render Storyboard (Sketchnote)** → menghasilkan `preview/storyboard.png` dan artifact `storyboard-preview`.
2. **Video Final MP4 (manual setelah storyboard disetujui):** tab **Actions → Render Final Film (15s 1080p MP4) → Run workflow** → menghasilkan artifact `kebakaran-kalimantan-film` berisi `kebakaran-kalimantan.mp4` (−14 LUFS) dan `poster.jpg`.
