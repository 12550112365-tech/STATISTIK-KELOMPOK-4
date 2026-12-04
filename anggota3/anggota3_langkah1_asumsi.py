import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

# 1. Baca data berpasangan dari Anggota 2
df = pd.read_csv("dataset_berpasangan.csv")
print(df.head())          # lihat 5 baris pertama
print(df.shape)           # harus (100, 6)

# 2. Pisahkan dua kondisi
kondisi = {
    "random": df[df["distribusi"] == "random"]["selisih_qs_ms"],
    "nearly_sorted": df[df["distribusi"] == "nearly_sorted"]["selisih_qs_ms"],
}

# 3. Periksa asumsi: normalitas (Shapiro), kemencengan, dan banyaknya selisih negatif
for nama, s in kondisi.items():
    w, p = stats.shapiro(s)
    print(f"\n{nama}")
    print(f"  n = {len(s)}, rata-rata = {s.mean():.3f}, SD = {s.std(ddof=1):.3f}")
    print(f"  Shapiro-Wilk: W = {w:.4f}, p = {p:.4f}")
    print(f"  Skewness = {stats.skew(s, bias=False):.3f}")
    print(f"  Selisih negatif (QS lebih cepat): {(s < 0).sum()} dari {len(s)}")