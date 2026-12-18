# STATISTIK-KELOMPOK-4

# Evaluasi Performa Algoritma Pengurutan (Sorting) pada Variasi Distribusi Data

Repository ini merupakan dokumentasi proyek akhir semester mata kuliah **Statistik** yang dikerjakan oleh Kelompok 4, Program Studi Teknik Informatika, Universitas Islam Negeri Sultan Syarif Kasim Riau, Tahun Akademik 2026/2027.

## 1. Deskripsi Proyek

Proyek ini membahas evaluasi dan perbandingan performa dua algoritma pengurutan (*sorting*), yaitu **QuickSort** dan **MergeSort**, berdasarkan variasi distribusi data masukan.

Kedua algoritma memiliki kompleksitas waktu rata-rata \(O(n \log n)\), tetapi menggunakan mekanisme pengurutan yang berbeda. Perbedaan cara kerja tersebut dapat menghasilkan performa yang berbeda ketika diterapkan pada kondisi data tertentu.

Penelitian ini dilakukan untuk mengetahui apakah terdapat perbedaan waktu eksekusi yang signifikan antara QuickSort dan MergeSort pada dua kondisi distribusi data, yaitu:

- **Random:** data yang dibangkitkan secara acak tanpa pola pengurutan tertentu.
- **Nearly Sorted:** data yang telah diurutkan terlebih dahulu, kemudian mengalami sejumlah kecil pertukaran posisi secara acak.

## 2. Tujuan Penelitian

Penelitian ini memiliki beberapa tujuan utama:

1. Membandingkan waktu eksekusi QuickSort dan MergeSort pada data random.
2. Membandingkan waktu eksekusi QuickSort dan MergeSort pada data nearly sorted.
3. Mengidentifikasi apakah terdapat perbedaan performa yang signifikan secara statistik.
4. Mengukur besarnya perbedaan performa menggunakan *confidence interval* dan *effect size*.
5. Mengetahui bagaimana karakteristik distribusi data memengaruhi waktu eksekusi algoritma pengurutan.

## 3. Metodologi Eksperimen

Eksperimen dilakukan menggunakan implementasi algoritma dalam bahasa pemrograman Python.

Spesifikasi utama pengujian:

| Parameter | Keterangan |
|---|---|
| Algoritma utama | QuickSort dan MergeSort |
| Algoritma pembanding | Timsort (Python `sorted()`) |
| Bahasa pemrograman | Python |
| Ukuran data | 50.000 elemen |
| Distribusi data | Random dan Nearly Sorted |
| Jumlah repetisi | 50 kali per kondisi |
| Desain eksperimen | Berpasangan (*paired design*) |
| Parameter pengukuran | Waktu eksekusi |

Setiap algoritma utama diuji menggunakan array masukan yang identik pada setiap repetisi. Desain ini digunakan agar perbandingan waktu eksekusi lebih adil dan tidak dipengaruhi oleh perbedaan data masukan.

Pengukuran waktu dilakukan menggunakan fungsi `time.perf_counter_ns()` untuk memperoleh durasi eksekusi dengan resolusi tinggi.

Timsort digunakan sebagai pembanding tambahan (*baseline*), bukan sebagai bagian dari pengujian hipotesis utama.

## 4. Metode Analisis Statistik

Data hasil eksperimen dianalisis melalui beberapa tahapan:

1. **Pemeriksaan integritas data:** memastikan data hasil pengukuran valid dan dapat dianalisis.
2. **Statistik deskriptif:** menghitung ukuran pemusatan dan penyebaran data.
3. **Visualisasi data:** menggunakan grafik untuk memahami distribusi dan perbedaan waktu eksekusi.
4. **Pengujian asumsi:** melakukan pemeriksaan normalitas selisih berpasangan menggunakan Shapiro-Wilk serta pemeriksaan homogenitas varians menggunakan Levene.
5. **Pengujian hipotesis:** menggunakan Paired t-test atau Wilcoxon Signed-Rank sesuai hasil pemeriksaan asumsi.
6. **Interpretasi hasil:** menganalisis p-value, *confidence interval*, dan *effect size* untuk memahami signifikansi statistik dan praktis.

Pengujian dilakukan secara terpisah untuk distribusi random dan nearly sorted. Tingkat signifikansi awal ditetapkan sebesar 0,05 dengan koreksi Bonferroni menjadi 0,025 untuk setiap pengujian.

## 5. Struktur Repository

Repository ini disusun berdasarkan pembagian pekerjaan anggota kelompok.

- **anggota 1:** berisi script implementasi algoritma, prosedur eksperimen, data hasil pengukuran mentah, dan spesifikasi pengujian.
- **anggota 2:** berisi proses pemeriksaan dan pengolahan data, dataset hasil analisis, statistik deskriptif, pengujian asumsi, serta visualisasi.
- **anggota 3:** berisi script pengujian hipotesis, perhitungan statistik inferensial, rekapitulasi hasil pengujian, dan kesimpulan analisis.

Setiap folder memuat berkas pendukung sesuai tahapan pengerjaan masing-masing anggota.

## 6. Ruang Lingkup dan Keterbatasan

Penelitian ini dibatasi pada implementasi algoritma QuickSort dan MergeSort dalam Python dengan ukuran data 50.000 elemen serta dua variasi distribusi data.

Pengujian dilakukan sebanyak 50 repetisi pada satu mesin pengujian. Oleh karena itu, hasil penelitian menggambarkan performa implementasi algoritma pada lingkungan eksperimen yang digunakan dan tidak secara otomatis mewakili seluruh implementasi algoritma atau perangkat keras lainnya.

## 7. Anggota Kelompok

Kelompok 4 – Teknik Informatika

1. Dendi Setiawan
2. Muslim Abdul Aziz
3. Andra Ahlam Jonnius

## 8. Penutup

Melalui proyek ini, diharapkan dapat diperoleh pemahaman mengenai perbedaan performa algoritma pengurutan berdasarkan variasi distribusi data, sekaligus penerapan metode statistik dalam mengevaluasi hasil eksperimen komputasi secara sistematis dan objektif.

---

**Mata Kuliah:** Statistik  
**Program Studi:** Teknik Informatika  
**Fakultas:** Sains dan Teknologi  
**Universitas:** Universitas Islam Negeri Sultan Syarif Kasim Riau  
**Tahun Akademik:** 2026/2027
