# HASIL UAS STATISTIK ANGGOTA 2
# Anggota 2: Data Management dan Descriptive Analyst

**Proyek UAS Statistik (PIF251314) · Topik 01: Evaluasi Performa QuickSort vs MergeSort pada Variasi Distribusi Data**
Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, UIN Sultan Syarif Kasim Riau

Repositori ini berisi bagian **Anggota 2**: pemeriksaan dan pembersihan data, statistik deskriptif, pemeriksaan karakteristik distribusi, serta visualisasi data hasil eksperimen Anggota 1.

## Ringkasan

| Item | Keterangan |
|---|---|
| Data masukan | `hasil_mentah.csv` (300 baris: 50 repetisi × 2 distribusi × 3 algoritma, N = 50.000) |
| Algoritma | QuickSort dan MergeSort (murni Python); Timsort hanya sebagai baseline |
| Distribusi data | `random` dan `nearly_sorted` |
| Metrik | Waktu eksekusi (ms) |
| Desain | Berpasangan: tiap repetisi memakai array identik untuk semua algoritma |

## Struktur Folder

```
.
├── analisis_anggota2.py          # script analisis (satu file, dijalankan sekali)
├── hasil_mentah.csv              # data mentah dari Anggota 1
└── hasil_anggota2/               # seluruh keluaran script
    ├── dataset_bersih.csv        # dataset setelah pemeriksaan + kolom outlier_iqr
    ├── dataset_berpasangan.csv   # format lebar per repetisi + selisih QS - MS (untuk Anggota 3)
    ├── tabel_deskriptif.csv      # statistik deskriptif per kondisi
    ├── uji_normalitas.csv        # Shapiro-Wilk (per kelompok dan pada selisih)
    ├── log_pengolahan_data.txt   # log pemeriksaan, pembersihan, dan ringkasan
    ├── grafik_1_boxplot.png
    ├── grafik_2_histogram.png
    ├── grafik_3_mean_CI95.png
    ├── grafik_4_selisih_qq.png
    └── grafik_5_tren_repetisi.png
```

## Cara Menjalankan

Prasyarat: Python 3.9+.

```bash
pip install pandas numpy scipy matplotlib seaborn
python analisis_anggota2.py
```

Opsi:

```bash
python analisis_anggota2.py --csv hasil_mentah.csv --out hasil_anggota2
```

Semua keluaran tersimpan di folder `hasil_anggota2/`. Hasilnya deterministik untuk data masukan yang sama.

## Kamus Data (`hasil_mentah.csv`)

| Kolom | Arti |
|---|---|
| `rep` | Nomor repetisi (1 sampai 50), kunci pasangan |
| `distribusi` | `random` atau `nearly_sorted` |
| `algoritma` | `quicksort`, `mergesort`, atau `timsort` |
| `n` | Ukuran array |
| `seed_data` | Seed pembangkit array |
| `urutan_eksekusi` | Posisi algoritma dalam repetisi tersebut |
| `waktu_ms` | Waktu eksekusi (ms) |
| `valid` | Hasil sort sama dengan `sorted()` |

Kolom tambahan pada `dataset_bersih.csv`: `outlier_iqr` (True bila di luar batas 1,5 × IQR pada kelompoknya).

## Metode Pengolahan Data

1. **Pemeriksaan data**: missing value, duplikat (`rep`, `distribusi`, `algoritma`), hasil sort tidak valid, dan waktu ≤ 0. Hasil: tidak ada baris yang dibuang.
2. **Outlier**: ditandai dengan aturan IQR 1,5×, **tidak dihapus**, karena merupakan pengukuran sah akibat variabilitas CPU/OS.
3. **Statistik deskriptif** per kombinasi distribusi dan algoritma: n, mean, median, SD, varians, Q1, Q3, IQR, min, maks, skewness, kurtosis, CI 95% (distribusi t), dan jumlah outlier.
4. **Karakteristik distribusi**: uji Shapiro-Wilk pada tiap kelompok dan pada selisih berpasangan (QuickSort − MergeSort); uji Levene untuk kesamaan varians.
5. **Visualisasi**: boxplot, histogram, rata-rata dengan error bar CI 95%, histogram dan Q-Q plot selisih, serta tren per repetisi.

## Temuan Utama

Ringkasan untuk QuickSort (QS) dan MergeSort (MS), N = 50.000, n = 50 per kondisi:

| Distribusi | Mean QS (ms) | Mean MS (ms) | Selisih rata-rata | QS lebih lambat pada |
|---|---|---|---|---|
| Random | 74,32 | 67,95 | 6,37 ms (≈ 9,4%) | 48 dari 50 pasangan |
| Nearly sorted | 63,40 | 58,73 | 4,67 ms (≈ 7,9%) | 43 dari 50 pasangan |

- Distribusi waktu eksekusi miring ke kanan (skewness positif) dengan lonjakan sesekali.
- Normalitas **selisih berpasangan**: data random tidak normal (p = 0,0076), data nearly sorted normal (p = 0,0766).
- Varians QS dan MS tidak berbeda signifikan (Levene p = 0,3844 untuk random dan p = 0,3734 untuk nearly sorted).
- Lonjakan terjadi bersamaan pada kedua algoritma dalam repetisi yang sama, menandakan gangguan sistem sesaat. Tidak ada tren naik atau turun yang jelas selama 50 repetisi.
- Repetisi 1 pada data random paling lambat, kemungkinan efek pemanasan yang belum tuntas.

Pemilihan uji hipotesis dan keputusan terhadap H0 merupakan bagian Anggota 3.

## Keterbatasan

- Data berasal dari satu mesin dan satu sistem operasi (Windows 11, power plan Balanced), sehingga nilai mutlak tidak otomatis berlaku di perangkat lain.
- Uji Shapiro-Wilk pada n = 50 dapat sensitif terhadap penyimpangan kecil, sehingga hasilnya dibaca bersama Q-Q plot.
- Outlier dipertahankan, sehingga mean dan SD terpengaruh oleh lonjakan; median dan IQR dilaporkan sebagai ukuran yang lebih tahan.

## Hubungan dengan Anggota Lain

- **Masukan** dari Anggota 1: `hasil_mentah.csv` dan spesifikasi perangkat.
- **Keluaran** untuk Anggota 3: `dataset_berpasangan.csv`, `uji_normalitas.csv`, dan `grafik_4_selisih_qq.png`.

## Identitas

| Nama | NIM | Peran |
|---|---|---|
| Aziz | 12550112365| Anggota 2: Data Management dan Descriptive Analyst |

Kelas: F · Mata kuliah: Statistik (PIF251314) · Semester 3, TA 2026/2027
