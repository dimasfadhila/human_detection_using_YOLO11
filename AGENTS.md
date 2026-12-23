# AGENTS.md — Panduan untuk Agen AI

Dokumen ini adalah titik masuk utama bagi agen AI yang akan melanjutkan
pengembangan proyek ini. **Baca dokumen ini terlebih dahulu** sebelum mengubah
kode, konfigurasi, atau dokumentasi.

## Ringkasan proyek

- **Judul**: Deteksi Tingkat Kerumunan Manusia Menggunakan YOLO11.
- **Asal**: Skripsi Dimas Fadhila, Program Studi Sistem Komputer, Universitas
  Komputer Indonesia (2025).
- **Repo publik**: https://github.com/dimasfadhila/human_detection_using_YOLO11
  (branch `main`).
- **Model**: YOLO11l **pre-trained MS COCO** dari Ultralytics. Tidak ada
  training ulang, fine-tuning, atau dataset training kustom.
- **Pipeline**:
  1. Input gambar/video → resize ke `1280x720`.
  2. Inferensi YOLO11l, hanya kelas `person` (`conf=0.25`, `iou=0.7`).
  3. Filter pusat bounding box yang berada di dalam ROI polygon.
  4. Hitung jumlah orang.
  5. Hitung kepadatan = `jumlah orang / area_m2`.
  6. Klasifikasi tingkat kerumunan memakai ambang batas skripsi.
  7. Gambar bounding box + HUD, opsional simpan log CSV per frame.
- **Ambang batas** (sesuai naskah, Permen PU No. 26/PRT/M/2008, Dmax = 1/1,9 =
  0,526 orang/m²):
  - Rendah: `<= 0,316`
  - Sedang: `> 0,316` dan `<= 0,474`
  - Tinggi: `> 0,474`
- **Hasil skripsi yang direproduksi**:
  - Rata-rata akurasi jumlah orang: **61,40%** (hitung ulang dari 9 nilai
    Tabel 4.4; naskah menulis 61,73%, sudah dikoreksi di dokumentasi).
  - Akurasi klasifikasi tingkat kerumunan: **77,78%** (7 dari 9 data uji).
  - Metrik akurasi = `terdeteksi / aktual × 100%`, bukan mAP/precision/recall.

## Urutan wajib baca

1. `AGENTS.md` (dokumen ini).
2. `README.md` — ringkasan, cara install, cara pakai, hasil, batasan.
3. `docs/results.md` — metodologi, pemetaan data uji, tabel hasil, catatan
   reproduksi dan perbedaan angka naskah vs kode lama.
4. `data/thesis_results.csv` — data hasil 9 data uji yang dipakai skrip
   evaluasi.
5. `configs/*.yaml` — konfigurasi area, ambang batas, ROI.
6. Kode di `crowd_detection/` dan test di `tests/`.
7. `git status`, `git log --oneline -10`, `git branch -vv` — pahami kondisi
   repo sebelum mengubah apa pun.

## Aturan penting (jangan dilanggar)

- **Jangan pernah commit/unggah**:
  - `_private/` (PDF skripsi, `legacy_skripsi.py`, model YuNet),
  - `data_test/` (video/gambar mentah berisi orang),
  - `yolo11l.pt` dan file weight lain,
  - `outputs/` (hasil lokal).
  Semua sudah ada di `.gitignore`. Jangan memakai `git add -f`.
- **Privasi**: data mentah berisi wajah orang nyata. Media publik hanya boleh
  yang sudah diblur/pixelate. Gunakan `scripts/make_demo.py`; untuk demo
  publik, sertakan `--face-model _private/face_detection_yunet_2023mar.onnx`.
- **Ambang batas** harus tetap `0.316` dan `0.474`. Jangan dikembalikan ke
  `0.3` / `0.56` (nilai lama di `_private/legacy_skripsi.py`).
- **Label UI** mengikuti naskah: `Jumlah`, `Kepadatan`, `Tingkat`, dengan
  kategori `Rendah`, `Sedang`, `Tinggi` dan warna BGR hijau/kuning/merah.
- **Video Tabel 4.4** memakai nilai tengah rentang per frame yang dibulatkan:
  `(6+17)/2 ≈ 12`, `(12+22)/2 = 17`, `(8+15)/2 ≈ 12`.
- **`video_02.mp4`** adalah rekaman tambahan area lobi lantai dasar dan
  **bukan** bagian dari 9 data uji skripsi.
- **Lisensi**: AGPL-3.0-or-later karena memakai Ultralytics YOLO11.
- Setiap perubahan perilaku harus disertai update test, `docs/results.md` /
  `README.md` bila relevan, dan `assets/results/evaluation_summary.json` bila
  metrik berubah.

## Peta file

| Path | Isi |
|---|---|
| `crowd_detection/config.py` | Dataclass `AreaConfig`, `DensityThresholds`, loader YAML |
| `crowd_detection/density.py` | `calculate_density`, `classify_density`, warna/label |
| `crowd_detection/detector.py` | Wrapper `PersonDetector` (import Ultralytics lazy) |
| `crowd_detection/roi.py` | Konversi ROI ternormalisasi ke polygon piksel, cek titik |
| `crowd_detection/processor.py` | Pipeline gambar/video, anotasi HUD, CSV |
| `crowd_detection/cli.py` | CLI `python -m crowd_detection` |
| `crowd_detection/evaluation.py` | Evaluasi tabel hasil skripsi |
| `scripts/evaluate.py` | Hitung ulang metrik dari `data/thesis_results.csv` |
| `scripts/make_demo.py` | Buat demo gambar/GIF dengan blur privasi |
| `data/thesis_results.csv` | Rekaman 9 data uji (gambar + video) |
| `configs/kelas.yaml` | Area 58 m² |
| `configs/lobi_lantai_dasar.yaml` | Area 180 m² |
| `configs/selasar_lantai_7.yaml` | Area 98 m² |
| `assets/results/evaluation_summary.json` | Output JSON evaluasi terbaru |
| `tests/` | 28 unit test (pytest) |

## Perintah umum

Jalankan dari root proyek:

```powershell
# Kondisi repo
git status
git log --oneline -10
git branch -vv

# Test
python -m pytest -q

# Evaluasi tabel skripsi
python scripts/evaluate.py --json assets/results/evaluation_summary.json

# Deteksi gambar
python -m crowd_detection --input data_test/images/image_03.jpg --config configs/kelas.yaml --output outputs/test.jpg

# Deteksi video + log CSV
python -m crowd_detection --input data_test/videos/video_01.mp4 --config configs/lobi_lantai_dasar.yaml --output outputs/test.mp4 --csv outputs/test.csv

# Demo publik dengan blur
python scripts/make_demo.py --input data_test/images/image_03.jpg --config configs/kelas.yaml --output assets/demo_kelas.jpg --width 960 --face-model _private/face_detection_yunet_2023mar.onnx
```

Install environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

## Alur kerja agen

1. `git status` dan `git pull` bila perlu; pastikan tidak menimpa perubahan
   pengguna yang belum di-commit.
2. Baca dokumen pada bagian "Urutan wajib baca" dan file yang terkait tugas.
3. Buat perubahan sekecil dan sejelas mungkin; pertahankan gaya kode yang ada
   (Python 3.10+, type hints, docstring English, UI label Indonesian).
4. Tambah/ubah test untuk perilaku baru.
5. Jalankan `python -m pytest -q` dan `python scripts/evaluate.py`.
6. Periksa `git diff` dan `git status`; pastikan file privat/ter-ignore tidak
   ikut ter-stage.
7. Commit dengan pesan jelas (konvensi yang sudah dipakai: `feat:`, `docs:`,
   `chore:`) lalu `git push` bila diminta.
8. Laporkan ringkas: apa yang diubah, hasil test, dan catatan/risiko.

## Jebakan teknis yang sudah diketahui

- Resize memakai `cv2.resize` langsung ke `1280x720` (mengikuti naskah, termasuk
  potensi perubahan rasio aspek untuk gambar portrait).
- ROI memakai koordinat ternormalisasi `0..1` relatif terhadap frame setelah
  resize; pengecekan memakai titik tengah bounding box dan
  `cv2.pointPolygonTest`.
- Menjalankan ulang model di environment sekarang memberi jumlah yang sama
  dengan skripsi untuk Uji 1, 2, 4, 5, tetapi berbeda 1 orang untuk Uji 7 dan 8
  (7 vs 8, 8 vs 7). Ini sudah dicatat di `docs/results.md`; jangan diam-diam
  mengubah data untuk "memperbaiki" perbedaan ini.
- `scripts/make_demo.py` membutuhkan Pillow dan opsional model YuNet. Tanpa
  model wajah, semua orang yang terdeteksi tetap dipixelate, tetapi pemeriksaan
  visual tetap wajib sebelum publikasi.
- OpenCV di environment saat ini (5.1.0.95) tidak menyediakan
  `cv2.CascadeClassifier`; karena itu face blur memakai `cv2.FaceDetectorYN`
  atau fallback Haar hanya jika tersedia.
- Unit test tidak membutuhkan Ultralytics/PyTorch karena import detector
  dilakukan lazy; inference nyata membutuhkan `ultralytics` dan weight
  `yolo11l.pt`.

## Prompt awal untuk agen baru (copy-paste)

```text
Baca AGENTS.md, README.md, docs/results.md, data/thesis_results.csv, dan
configs/*.yaml terlebih dahulu. Jalankan juga git status, git log --oneline -5,
dan python -m pytest -q untuk memahami kondisi repo. Jangan mengubah atau
meng-commit file di _private/, data_test/, yolo11l.pt, atau outputs/.
Setelah paham, kerjakan tugas berikut: <tulis tugasmu di sini>.
```
