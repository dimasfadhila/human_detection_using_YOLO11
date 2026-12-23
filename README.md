# Deteksi Tingkat Kerumunan Manusia Menggunakan YOLO11

Implementasi dan evaluasi sistem deteksi tingkat kerumunan manusia berbasis
**YOLO11 pre-trained (MS COCO)** dan perhitungan kepadatan area
(`jumlah orang / luas area`). Proyek ini merupakan hasil pengembangan dan
penyempurnaan dari skripsi penulis di Program Studi Sistem Komputer,
Universitas Komputer Indonesia (2025).

![Demo deteksi tingkat kerumunan](assets/demo.gif)

*Demo pada area lobi lantai dasar. Wajah dan tubuh orang pada media demo telah
diblur/pixelate untuk menjaga privasi.*

## Ringkasan Hasil

| Metrik | Nilai |
|---|---|
| Rata-rata akurasi deteksi jumlah orang (9 data uji) | **61,40%** |
| Akurasi klasifikasi tingkat kerumunan | **77,78%** (7 dari 9 data uji sesuai) |
| Rentang kepadatan hasil sistem | 0,07–0,29 orang/m² |
| Rentang kepadatan perhitungan manual | 0,14–0,34 orang/m² |
| Model | YOLO11l pre-trained COCO (tanpa training ulang) |

> Catatan: rata-rata 61,40% dihitung ulang dari sembilan nilai akurasi pada
> Tabel 4.4 skripsi; naskah asli menulis 61,73%. Rincian perhitungan, pemetaan
> file data uji, dan catatan reproduksi ada di [docs/results.md](docs/results.md).

## Latar Belakang Singkat

Menilai tingkat kerumunan hanya dari jumlah orang bisa menyesatkan karena setiap
ruangan memiliki luas berbeda. Sistem ini menghitung **kepadatan** orang per
meter persegi di dalam area yang dipantau, lalu mengklasifikasikannya menjadi
**Rendah**, **Sedang**, atau **Tinggi**.

Dasar ambang batas mengacu pada Permen PU No. 26/PRT/M/2008 dengan faktor beban
hunian ruang kelas 1,9 m²/orang:

```text
Dmax = 1 / 1,9 = 0,526 orang/m²

Rendah : kepadatan <= 60% Dmax  -> <= 0,316 orang/m²
Sedang : 60% < kepadatan <= 90% -> <= 0,474 orang/m²
Tinggi : kepadatan > 90% Dmax   -> >  0,474 orang/m²
```

## Fitur

- Deteksi objek kelas `person` menggunakan YOLO11l pre-trained.
- Penghitungan jumlah orang di dalam **ROI (Region of Interest)** berbentuk
  poligon yang dapat dikonfigurasi per ruangan.
- Perhitungan kepadatan `jumlah orang / luas area` dan klasifikasi tingkat
  kerumunan sesuai ambang batas skripsi.
- Konfigurasi YAML terpisah untuk setiap area (luas ruangan, ambang batas,
  resolusi, ROI).
- CLI untuk memproses gambar maupun video, menyimpan hasil beranotasi, dan
  mencatat log kepadatan per frame ke CSV.
- Skrip evaluasi untuk mereproduksi metrik dari tabel hasil skripsi.
- Unit test untuk perhitungan kepadatan, konfigurasi, ROI, alur pemrosesan, dan
  evaluasi.
- Skrip pembuatan aset demo dengan blur/pixelation untuk publikasi.

## Alur Sistem

```mermaid
flowchart LR
    A[Input gambar / video] --> B[Resize ke 1280x720]
    B --> C[YOLO11l pre-trained<br/>kelas person]
    C --> D[Filter pusat bounding box<br/>di dalam ROI]
    D --> E[Hitung jumlah orang]
    E --> F[Kepadatan = jumlah / luas area]
    F --> G{Klasifikasi ambang}
    G -->|<= 0,316| H[Rendah]
    G -->|<= 0,474| I[Sedang]
    G -->|> 0,474| J[Tinggi]
```

Kotak deteksi digambar di sekitar setiap orang yang berada di dalam ROI, lalu
HUD menampilkan `Jumlah`, `Kepadatan`, dan `Tingkat` kerumunan.

## Hasil Pengujian

Pengujian skripsi menggunakan 9 data uji: 6 gambar dan 3 video dari tiga lokasi
kampus (Ruang Kelas 58 m², Lobi Lantai Dasar 180 m², Selasar Lantai 7 98 m²).

| Uji | Area | Jenis | Aktual | Terdeteksi | Akurasi | Manual | Sistem | Sesuai |
|---:|---|---|---:|---:|---:|---|---|---|
| 1 | Ruang Kelas | Gambar | 20 | 12 | 60,00% | Sedang | Rendah | Tidak |
| 2 | Ruang Kelas | Gambar | 12 | 12 | 100,00% | Rendah | Rendah | Ya |
| 3 | Ruang Kelas | Video | 20 | 12* | 60,00% | Sedang | Rendah | Tidak |
| 4 | Lobi Lantai Dasar | Gambar | 40 | 22 | 55,00% | Rendah | Rendah | Ya |
| 5 | Lobi Lantai Dasar | Gambar | 32 | 18 | 56,25% | Rendah | Rendah | Ya |
| 6 | Lobi Lantai Dasar | Video | 40 | 17* | 42,50% | Rendah | Rendah | Ya |
| 7 | Selasar Lantai 7 | Gambar | 14 | 8 | 57,14% | Rendah | Rendah | Ya |
| 8 | Selasar Lantai 7 | Gambar | 15 | 7 | 46,67% | Rendah | Rendah | Ya |
| 9 | Selasar Lantai 7 | Video | 16 | 12* | 75,00% | Rendah | Rendah | Ya |

\*Untuk video, angka yang dicatat pada Tabel 4.4 skripsi adalah nilai tengah
rentang deteksi per frame yang dibulatkan: `(6+17)/2 ≈ 12`,
`(12+22)/2 = 17`, dan `(8+15)/2 ≈ 12`.

Contoh hasil visual pada area ruang kelas (media telah diblur):

![Contoh hasil deteksi ruang kelas](assets/demo_kelas.jpg)

Tabel lengkap, matriks klasifikasi, dan catatan reproduksi tersedia di
[docs/results.md](docs/results.md).

## Struktur Proyek

```text
human_detection_using_YOLO11/
├── README.md
├── AGENTS.md                   # Panduan untuk agen AI
├── LICENSE                     # AGPL-3.0
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── crowd_detection/            # Paket utama
│   ├── __init__.py
│   ├── __main__.py             # python -m crowd_detection
│   ├── cli.py                  # Argument parser & entry point
│   ├── config.py               # Model konfigurasi YAML
│   ├── density.py              # Kepadatan & klasifikasi
│   ├── detector.py             # Wrapper YOLO11 (kelas person)
│   ├── evaluation.py           # Evaluasi hasil skripsi
│   ├── processor.py            # Pipeline gambar/video + anotasi
│   └── roi.py                  # Polygon ROI
├── configs/
│   ├── kelas.yaml
│   ├── lobi_lantai_dasar.yaml
│   └── selasar_lantai_7.yaml
├── data/
│   └── thesis_results.csv      # Rekaman hasil 9 data uji
├── scripts/
│   ├── evaluate.py             # Hitung ulang metrik & ringkasan
│   └── make_demo.py            # Demo image/GIF dengan blur privasi
├── tests/                      # Unit test (pytest)
├── docs/
│   └── results.md
└── assets/
    ├── demo.gif
    ├── demo_kelas.jpg
    └── results/evaluation_summary.json
```

> Data uji mentah (`data_test/`), model weight (`yolo11l.pt`), dokumen skripsi,
> dan output eksperimen **tidak disertakan** di repository publik karena ukuran
> besar dan/atau alasan privasi.

## Instalasi

Prasyarat: Python 3.10+ dan koneksi internet untuk mengunduh weight model jika
`yolo11l.pt` belum tersedia.

```bash
git clone https://github.com/dimasfadhila/human_detection_using_YOLO11.git
cd human_detection_using_YOLO11

python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Ultralytics akan mengunduh `yolo11l.pt` secara otomatis saat pertama kali model
dimuat (atau letakkan file `yolo11l.pt` di root proyek secara manual). Untuk
menjalankan test dan skrip demo, install juga:

```bash
pip install -r requirements-dev.txt
```

Opsional, install paket sebagai editable untuk perintah `crowd-detect`:

```bash
pip install -e .
```

## Cara Menjalankan

### Gambar

```bash
python -m crowd_detection \
  --input path/to/image.jpg \
  --config configs/kelas.yaml \
  --output outputs/kelas_result.jpg \
  --csv outputs/kelas_result.csv
```

### Video

```bash
python -m crowd_detection \
  --input path/to/video.mp4 \
  --config configs/lobi_lantai_dasar.yaml \
  --output outputs/lobi_result.mp4 \
  --csv outputs/lobi_frames.csv
```

Jika `--output` tidak diisi, hasil disimpan ke
`outputs/<nama_input>_result.<ext>`. Jika `--output` berupa direktori (atau
diakhiri `/`), nama file default dipakai di dalam direktori tersebut. Opsi
`--show` dapat ditambahkan untuk menampilkan jendela preview OpenCV; tanpa itu
program berjalan headless.

| Opsi | Default | Keterangan |
|---|---|---|
| `--input`, `-i` | wajib | Path gambar atau video |
| `--config`, `-c` | wajib | Path konfigurasi YAML area |
| `--output`, `-o` | `outputs/<stem>_result.<ext>` | File atau direktori output |
| `--model` | `yolo11l.pt` | Path/nama weight YOLO11 |
| `--conf` | `0.25` | Ambang confidence |
| `--iou` | `0.7` | Ambang NMS IoU |
| `--device` | otomatis | Contoh: `cpu`, `0`, `cuda:0` |
| `--show` | nonaktif | Tampilkan preview hasil |
| `--csv` | nonaktif | Simpan log per frame: `frame,timestamp_s,person_count,density,level` |

Contoh output terminal untuk gambar:

```text
Media       : image
Input       : data_test/images/image_03.jpg
Output      : outputs/test_image_03.jpg
Person count: 12
Density     : 0.2069 people/m2
Level       : Rendah
CSV log     : outputs/test_image_03.csv
```

## Konfigurasi Area

Setiap area memiliki file YAML sendiri, misalnya `configs/kelas.yaml`:

```yaml
name: Ruang Kelas
area_m2: 58

thresholds:
  low_max: 0.316
  medium_max: 0.474

resize: [1280, 720]

# Koordinat poligon ternormalisasi (0..1) terhadap frame setelah resize.
roi:
  - [0.0, 0.0]
  - [1.0, 0.0]
  - [1.0, 1.0]
  - [0.0, 1.0]
```

- `area_m2`: luas area ruangan dalam meter persegi (harus sesuai pengukuran
  nyata).
- `thresholds`: mengikuti metode skripsi (`0.316` dan `0.474`). Nilai pada
  `skripsi.py` lama (`0.3` dan `0.56`) sudah diperbaiki agar konsisten dengan
  naskah.
- `roi`: pusat bounding box orang harus berada di dalam poligon ini agar
  dihitung. Default seluruh frame; ubah menjadi poligon yang lebih kecil untuk
  membatasi ke satu zona/area tertentu.

## Evaluasi & Test

Mereproduksi tabel hasil skripsi (membaca `data/thesis_results.csv`):

```bash
python scripts/evaluate.py --json assets/results/evaluation_summary.json
```

Menjalankan unit test:

```bash
python -m pytest -q
```

Skrip evaluasi akan menampilkan rata-rata akurasi jumlah orang, akurasi
klasifikasi tingkat kerumunan, dan kecocokan tiap data uji. Catatan penting:
metrik akurasi yang dipakai skripsi adalah rasio
`jumlah terdeteksi / jumlah aktual × 100%`, bukan mAP/precision/recall.

## Membuat Aset Demo dengan Blur Privasi

Skrip `scripts/make_demo.py` membuat gambar atau GIF beranotasi dengan
pixelation pada semua orang terdeteksi dan blur tambahan pada wajah yang
terdeteksi model face detector YuNet (`cv2.FaceDetectorYN`).

Contoh:

```bash
python scripts/make_demo.py \
  --input path/to/video.mp4 \
  --config configs/lobi_lantai_dasar.yaml \
  --output assets/demo.gif \
  --width 560 \
  --frame-step 20 \
  --max-frames 12 \
  --face-model path/to/face_detection_yunet_2023mar.onnx
```

Tanpa `--face-model`, skrip tetap mem-pixelate semua orang yang terdeteksi.
Untuk publikasi, tetap periksa ulang hasilnya dan jangan pernah mengunggah
video/gambar mentah tanpa izin.

## Dataset & Privasi

- Data uji asli terdiri dari 6 gambar dan 3 video dari tiga lokasi kampus,
  dengan total 9 data uji seperti pada skripsi. Pemetaan file ke nomor data uji
  ada di [docs/results.md](docs/results.md).
- `video_02.mp4` di `data_test/videos` adalah rekaman tambahan area lobi lantai
  dasar dan bukan bagian dari 9 data uji skripsi.
- Video dan gambar asli berisi orang; repository ini hanya menyimpan media demo
  yang sudah diblur/pixelate. Dokumen skripsi lengkap juga tidak disertakan.
- Model yang digunakan adalah **YOLO11l pre-trained MS COCO** dari Ultralytics;
  tidak ada training ulang atau dataset training kustom.

## Keterbatasan

- Penghitungan dilakukan per frame dan belum memakai object tracking/ID unik.
- Kesalahan umum: undercounting karena oklusi/tumpang tindih, objek jauh,
  pencahayaan tidak merata, serta potensi false positive dan duplikasi bounding
  box.
- Luas area dan ROI masih dimasukkan manual melalui konfigurasi.
- Evaluasi skripsi memakai rasio jumlah terdeteksi terhadap jumlah aktual;
  belum ada evaluasi mAP, precision, recall, atau F1-score.
- Untuk video, Tabel 4.4 menggunakan nilai tengah rentang deteksi per frame;
  belum ada ground truth per frame untuk semua frame video.
- Implementasi diuji pada environment CPU; kecepatan bergantung pada perangkat.

## Rencana Pengembangan

- Menambahkan tracking (mis. ByteTrack) untuk menghitung orang unik dan lintasan.
- Instance segmentation untuk menangani objek yang saling menutupi.
- Kalibrasi area/ROI otomatis menggunakan ArUco marker, homografi, atau
  segmentasi latar.
- Evaluasi dengan anotasi bounding box (mAP/precision/recall) serta dataset
  yang lebih beragam.
- Web demo (Streamlit/Gradio/Hugging Face Spaces) untuk unggah gambar/video.
- Logging time-series dan dashboard kepadatan per waktu.

## Pengembangan dengan Agen AI

Jika kamu melanjutkan proyek ini menggunakan agen AI (OpenCode, Codex, Claude
Code, Cursor, atau lainnya), minta agen membaca [`AGENTS.md`](AGENTS.md)
terlebih dahulu. Dokumen tersebut berisi ringkasan arsitektur, aturan privasi,
perintah penting, jebakan teknis, dan alur kerja yang harus diikuti. Jika tools
agen tidak memuat `AGENTS.md` secara otomatis, salin prompt awal yang tersedia
di bagian akhir file tersebut.

## Lisensi & Sitasi

Kode pada repository ini dilisensikan di bawah **GNU Affero General Public
License v3.0 (AGPL-3.0-or-later)** — lihat file [LICENSE](LICENSE). YOLO11 dan
weight-nya berasal dari [Ultralytics](https://github.com/ultralytics/ultralytics)
yang juga menggunakan lisensi AGPL-3.0; penggunaan komersial perlu mengikuti
ketentuan lisensi Ultralytics.

Sitasi skripsi:

```text
Fadhila, D. (2025). Deteksi Tingkat Kerumunan Manusia Menggunakan YOLO11
[Skripsi, Program Studi Sistem Komputer, Universitas Komputer Indonesia].
```

Referensi model:

```text
Jocher, G., & Qiu, J. (2024). Ultralytics YOLO11.
https://github.com/ultralytics/ultralytics
```
