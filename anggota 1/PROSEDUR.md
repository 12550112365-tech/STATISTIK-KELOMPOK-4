# Dokumentasi Prosedur Pengujian — Topik 01 (Anggota 1)

## 1. Tujuan
Mengukur waktu eksekusi (ms) QuickSort vs MergeSort pada data Random dan Nearly Sorted
(N = 50.000), n = 50 repetisi per kondisi. Timsort (`sorted`) dicatat hanya sebagai baseline.

## 2. Desain
| Aspek | Keputusan | Alasan |
|---|---|---|
| Algoritma | QuickSort (3-way, pivot acak) & MergeSort top-down, **keduanya murni Python** | Adil: tidak membandingkan kode Python dengan kode C bawaan |
| Pivot QuickSort | Acak (seed tetap) | Pivot pertama/terakhir -> O(n²) & recursion error pada data hampir terurut |
| Distribusi | `random`: integer acak seragam [0, 10N]; `nearly_sorted`: array terurut + 1% N (=500) pertukaran acak | Operasionalisasi "hampir terurut" |
| Desain data | **Berpasangan**: per repetisi, array identik untuk semua algoritma; seed = 2026 + rep | Mendukung paired t-test / Wilcoxon; array berbeda antar repetisi -> generalisasi lintas input |
| Repetisi | 50 per kondisi (≥ 30 syarat panduan) | Cadangan bila ada outlier dibuang |
| Urutan eksekusi | Diacak per repetisi, dicatat di kolom `urutan_eksekusi` | Mencegah order effect |
| Timer | `time.perf_counter_ns()`, hanya mencakup pemanggilan sort | Resolusi tinggi, monoton |
| Noise control | Warm-up (dibuang), `gc.collect()` lalu `gc.disable()` saat ukur, salinan data dibuat sebelum timer, verifikasi hasil di luar timer | Kurangi variasi GC/alokasi |
| α & arah uji | Ditetapkan **sebelum** run: α = 0,05, dua arah (H1: μ_QS ≠ μ_MS) | Sesuai panduan; ditetapkan bersama Anggota 3 |

## 3. Langkah menjalankan
1. Simpan `sorting.py` di satu folder, jalankan dari folder itu (output tersimpan di folder kerja terminal).
1. Tutup semua aplikasi lain (browser, IDE berat, chat, sinkronisasi cloud, antivirus scan).
2. Laptop: colok charger, mode **High Performance**/tidak hemat daya, hindari thermal throttling.
3. `python sorting.py` (opsional `--n 100000 --reps 30`).
4. Jangan menyentuh komputer selama run (± 1–2 menit).
5. Output: `hasil_mentah.csv`, `hasil_mentah_spesifikasi.json`.
6. Ulangi run penuh 1x lagi (ganti `--out`) bila ingin cek konsistensi antar sesi.

## 4. Kamus data `hasil_mentah.csv` (format long)
| Kolom | Arti |
|---|---|
| rep | Nomor repetisi (1..50) — kunci pasangan |
| distribusi | `random` / `nearly_sorted` |
| algoritma | `quicksort` / `mergesort` / `timsort` |
| n | Ukuran array |
| seed_data | Seed pembangkit array (reproduksi) |
| urutan_eksekusi | Posisi algoritma dalam repetisi itu (1–3) |
| waktu_ms | Waktu eksekusi (ms) |
| valid | Hasil sort sama dengan `sorted()` (semua harus True) |

Pasangan untuk uji berpasangan: baris dengan `rep` & `distribusi` yang sama, `algoritma` quicksort vs mergesort.
Dua uji terpisah (random, nearly_sorted) -> pertimbangkan koreksi Bonferroni (α = 0,025) — putuskan dengan Anggota 3.

## 5. Spesifikasi hardware/software (run final: 2026-12-02)
Dicatat otomatis oleh `sorting.py` ke `hasil_mentah_spesifikasi.json`:
- Laptop: LENOVO 83DV, BIOS NECN50WW
- CPU: 13th Gen Intel Core i5-13450HX (10 core fisik, 16 logical)
- RAM: 16 GB; Penyimpanan: KIOXIA KBG60ZNT512G (SSD NVMe 512 GB)
- GPU: NVIDIA RTX 3050 6GB Laptop GPU (tidak digunakan; semua proses di CPU)
- OS: Windows 11 Home Single Language 64-bit (build 26200)
- Python 3.14.0 (CPython), hanya stdlib untuk algoritma & pengukuran (psutil opsional)
- Kondisi run: charger terpasang, baterai 77%, power plan **Balanced** (bukan High Performance),
  aplikasi lain ditutup. Dicatat sebagai keterbatasan (lihat bagian 6).

## 6. Keterbatasan yang diketahui (untuk bagian Threats to Validity)
- Satu mesin, satu OS; hasil mutlak tidak otomatis berlaku di mesin lain.
- Implementasi murni Python: rasio QS/MS dipengaruhi overhead interpreter (alokasi list), bukan hanya kompleksitas.
- QuickSort non in-place (list comprehension) -> tidak mencerminkan QuickSort in-place klasik.
- Proses latar OS tidak bisa dihilangkan sepenuhnya.
- Power plan Balanced: frekuensi CPU dapat berubah selama run (turbo/penurunan frekuensi), menambah variasi.
- Seed dan urutan eksekusi tetap, tetapi waktu mutlak tidak identik antar run karena noise sistem.
