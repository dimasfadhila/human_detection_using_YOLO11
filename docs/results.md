# Hasil Pengujian dan Catatan Reproduksi

Dokumen ini merangkum metode perhitungan, pemetaan data uji, hasil pengujian
skripsi, serta catatan penting yang ditemukan saat merapikan kode dan naskah.

## 1. Metode Perhitungan

Kepadatan dihitung dengan:

```text
Kepadatan (orang/m²) = jumlah orang / luas area (m²)
```

Ambang batas mengikuti Permen PU No. 26/PRT/M/2008 dengan faktor beban hunian
1,9 m²/orang:

```text
Dmax = 1 / 1,9 = 0,526 orang/m²

Rendah : <= 60% Dmax  -> <= 0,316 orang/m²
Sedang : 60%–90% Dmax -> > 0,316 dan <= 0,474 orang/m²
Tinggi : > 90% Dmax   -> > 0,474 orang/m²
```

Akurasi deteksi jumlah orang yang dipakai pada skripsi adalah:

```text
Akurasi (%) = (jumlah orang terdeteksi / jumlah orang sebenarnya) × 100%
```

Metrik ini berbeda dari mAP/precision/recall; skripsi tidak melakukan anotasi
bounding box ground truth dan tidak menghitung metrik tersebut.

## 2. Pemetaan Data Uji

Pemetaan file di `data_test/` ke nomor Data Uji 1–9 diverifikasi dengan
mencocokkan gambar pada naskah dengan file asli.

| Data Uji | Area | Luas (m²) | Jenis | File | Jumlah Aktual |
|---:|---|---:|---|---|---:|
| 1 | Ruang Kelas | 58 | Gambar | `image_03.jpg` | 20 |
| 2 | Ruang Kelas | 58 | Gambar | `image_04.jpg` | 12 |
| 3 | Ruang Kelas | 58 | Video | `video_03.mp4` | 20 |
| 4 | Lobi Lantai Dasar | 180 | Gambar | `image_01.jpg` | 40 |
| 5 | Lobi Lantai Dasar | 180 | Gambar | `image_02.jpg` | 32 |
| 6 | Lobi Lantai Dasar | 180 | Video | `video_01.mp4` | 40 |
| 7 | Selasar Lantai 7 | 98 | Gambar | `image_05.jpg` | 14 |
| 8 | Selasar Lantai 7 | 98 | Gambar | `image_06.jpg` | 15 |
| 9 | Selasar Lantai 7 | 98 | Video | `video_04.mp4` | 16 |

Catatan: `data_test/videos/video_02.mp4` adalah video tambahan area lobi lantai
dasar dan bukan bagian dari 9 data uji pada skripsi.

## 3. Tabel Hasil (sesuai Tabel 4.4 dan 4.5 Skripsi)

Data yang sama tersimpan di [`../data/thesis_results.csv`](../data/thesis_results.csv)
dan diolah oleh [`../scripts/evaluate.py`](../scripts/evaluate.py).

| Uji | Area | Aktual | Terdeteksi | Akurasi | Kepadatan Sistem | Tingkat Sistem | Kepadatan Manual | Tingkat Manual | Sesuai |
|---:|---|---:|---:|---:|---:|---|---:|---|---|
| 1 | Ruang Kelas | 20 | 12 | 60,00% | 0,21/m² | Rendah | 0,34/m² | Sedang | Tidak |
| 2 | Ruang Kelas | 12 | 12 | 100,00% | 0,21/m² | Rendah | 0,21/m² | Rendah | Ya |
| 3 | Ruang Kelas | 20 | 12* | 60,00% | 0,21/m² | Rendah | 0,34/m² | Sedang | Tidak |
| 4 | Lobi Lantai Dasar | 40 | 22 | 55,00% | 0,12/m² | Rendah | 0,22/m² | Rendah | Ya |
| 5 | Lobi Lantai Dasar | 32 | 18 | 56,25% | 0,10/m² | Rendah | 0,18/m² | Rendah | Ya |
| 6 | Lobi Lantai Dasar | 40 | 17* | 42,50% | 0,09/m² | Rendah | 0,22/m² | Rendah | Ya |
| 7 | Selasar Lantai 7 | 14 | 8 | 57,14% | 0,08/m² | Rendah | 0,14/m² | Rendah | Ya |
| 8 | Selasar Lantai 7 | 15 | 7 | 46,67% | 0,07/m² | Rendah | 0,15/m² | Rendah | Ya |
| 9 | Selasar Lantai 7 | 16 | 12* | 75,00% | 0,12/m² | Rendah | 0,16/m² | Rendah | Ya |

\*Angka deteksi video mengikuti Tabel 4.4 skripsi, yaitu nilai tengah rentang
deteksi per frame yang dibulatkan:

- Uji 3: rentang 6–17 → (6 + 17) / 2 = 11,5 ≈ **12**
- Uji 6: rentang 12–22 → (12 + 22) / 2 = **17**
- Uji 9: rentang 8–15 → (8 + 15) / 2 = 11,5 ≈ **12**

### Ringkasan

| Metrik | Nilai |
|---|---:|
| Jumlah data uji | 9 |
| Rata-rata akurasi deteksi jumlah orang | **61,40%** |
| Akurasi klasifikasi tingkat kerumunan | **77,78%** (7/9) |
| Data uji dengan klasifikasi sistem = manual | 7 dari 9 |

Rata-rata akurasi = `(60,00 + 100,00 + 60,00 + 55,00 + 56,25 + 42,50 + 57,14 + 46,67 + 75,00) / 9 = 61,40%`.

### Matriks Klasifikasi Tingkat Kerumunan

| Manual \ Sistem | Rendah | Sedang | Tinggi |
|---|---:|---:|---:|
| Rendah | 7 | 0 | 0 |
| Sedang | 2 | 0 | 0 |
| Tinggi | 0 | 0 | 0 |

Sistem berhasil mengklasifikasikan 7 data uji manual "Rendah" dengan benar,
tetapi dua data uji manual "Sedang" (Uji 1 dan Uji 3) terdeteksi sebagai
"Rendah" karena jumlah orang yang terdeteksi sistem lebih rendah daripada
jumlah aktual.

## 4. Catatan Konsistensi Naskah dan Perbaikan Kode

1. **Ambang batas kepadatan**
   - Naskah Bab III: `0,316` dan `0,474`.
   - `skripsi.py` lama: `0,3` dan `0,56`.
   - Kode baru mengikuti naskah: `0,316` dan `0,474`. Jika memakai `0,56`, data
     manual Uji 1 dan Uji 3 (kepadatan 0,34) akan salah diklasifikasikan
     sebagai Rendah, sehingga hasil 77,78% tidak tercapai.

2. **Rata-rata akurasi**
   - Naskah menulis **61,73%** di abstrak, Bab IV, dan Bab V.
   - Hasil hitung ulang dari sembilan nilai Tabel 4.4 adalah **61,40%**.
   - README dan skrip evaluasi menggunakan **61,40%** (hasil hitung tabel).

3. **Angka deteksi video**
   - Tabel 4.2 menampilkan rentang deteksi per frame, sedangkan Tabel 4.4
     memakai satu angka (12, 17, 12). Angka tersebut sesuai dengan nilai tengah
     rentang yang dibulatkan.
   - Gambar hasil di naskah menampilkan frame dengan nilai maksimum rentang
     (17, 22, 15).

4. **Perbaikan bug kode lama**
   - `VideoWriter` lama dibuat dengan ukuran video asli padahal frame sudah
     di-resize ke 1280×720 sebelum ditulis.
   - `font_scale` memakai tinggi frame asli, bukan tinggi setelah resize.
   - Input masih dipilih dengan comment/uncomment dan nama file tidak cocok
     dengan file `data_test`.
   - Kode video dan gambar duplikat; konfigurasi area/ambang ditulis manual di
     dalam kode.
   - Kode baru memisahkan modul, membaca konfigurasi YAML, memperbaiki ukuran
     writer, dan mendukung CLI.

## 5. Catatan Reproduksi

- Environment yang dipakai saat merapikan proyek: Python 3.10.11 (Windows),
  `ultralytics==8.4.253`, `opencv-python==5.1.0.95`, `PyYAML==6.0.5`,
  `numpy==2.2.6`, CPU-only.
- Menjalankan ulang model pada 6 gambar dengan `yolo11l.pt` yang tersedia
  menghasilkan jumlah yang sama persis dengan skripsi untuk Uji 1, 2, 4, dan 5.
  Untuk Uji 7 dan 8 hasil ulang berbeda 1 orang (7 vs 8 dan 8 vs 7), kemungkinan
  karena perbedaan versi library/NMS atau kondisi batas deteksi.
- Pengambilan sampel frame video (sekitar 1 frame per detik) menghasilkan
  rentang yang berdekatan dengan rentang skripsi; angka yang dilaporkan pada
  README tetap mengikuti tabel skripsi.
- Karena data uji mentah dan weight tidak disertakan di repo, `scripts/evaluate.py`
  mengevaluasi kembali tabel hasil skripsi yang tersimpan di `data/thesis_results.csv`.
