import pandas as pd
from scipy import stats

# 1. Membaca file dataset berpasangan dari Anggota 2
df = pd.read_csv("dataset_berpasangan.csv")

# Cek struktur tabel untuk memastikan kolom dan jumlah data sesuai
print("=== 5 BARIS PERTAMA DATA BERPASANGAN ===")
print(df.head())
print("\nJumlah pasangan per distribusi:")
print(df["distribusi"].value_counts())

# 2. Memeriksa asumsi normalitas pada kolom 'selisih_qs_ms' (QS - MS)
print("\n=== PEMERIKSAAN ASUMSI NORMALITAS (SHAPIRO-WILK) ===")
for dist in ["random", "nearly_sorted"]:
    # Ambil hanya baris sesuai distribusi yang sedang dicek
    sub = df[df["distribusi"] == dist]
    selisih = sub["selisih_qs_ms"]
    
    # Hitung statistik W dan p-value Shapiro-Wilk
    w_stat, p_val = stats.shapiro(selisih)
    
    print(f"\nDistribusi: {dist} (n = {len(selisih)})")
    print(f"  Statistik W = {w_stat:.4f}, p-value = {p_val:.4f}")
    if p_val > 0.05:
        print("  -> Kesimpulan Asumsi: Distribusi NORMAL (Gunakan Paired t-test)")
    else:
        print("  -> Kesimpulan Asumsi: TIDAK NORMAL (Gunakan Wilcoxon Signed-Rank Test)")