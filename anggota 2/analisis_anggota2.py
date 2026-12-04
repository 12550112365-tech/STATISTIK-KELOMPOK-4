#!/usr/bin/env python3
"""
UAS Statistik 2026 - Topik 01 - Anggota 2 (Data Management & Descriptive Analyst)
Input : hasil_mentah.csv (dari Anggota 1)
Output: folder hasil_anggota2/ berisi dataset bersih, tabel deskriptif, grafik, dan log.

Pemakaian:  python analisis_anggota2.py [--csv hasil_mentah.csv] [--out hasil_anggota2]
Butuh    :  pip install pandas numpy scipy matplotlib seaborn
"""
import argparse, os
import numpy as np, pandas as pd
import matplotlib.pyplot as plt, seaborn as sns
from scipy import stats
from matplotlib.ticker import MaxNLocator
from matplotlib.lines import Line2D

ap = argparse.ArgumentParser()
ap.add_argument("--csv", default="hasil_mentah.csv")
ap.add_argument("--out", default="hasil_anggota2")
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
sns.set_theme(style="whitegrid", context="notebook")
log = []
def catat(t=""):
    print(t); log.append(t)

# ------------------------------------------------------------ 1. Pemeriksaan data
df = pd.read_csv(args.csv)
df["valid"] = df["valid"].astype(str).str.lower().eq("true")
catat("=== 1. PEMERIKSAAN DATA ===")
catat(f"Jumlah baris          : {len(df)}")
catat(f"Kolom                 : {list(df.columns)}")
catat(f"Missing value         : {int(df.isna().sum().sum())}")
catat(f"Baris duplikat (kunci): {int(df.duplicated(['rep','distribusi','algoritma']).sum())}")
catat(f"Hasil sort tidak valid: {int((~df['valid']).sum())}")
catat(f"Waktu <= 0            : {int((df['waktu_ms'] <= 0).sum())}")
catat("Banyak data per kondisi:")
catat(df.groupby(["distribusi", "algoritma"]).size().unstack().to_string())

# Pembersihan: buang hanya baris rusak (NA / duplikat / tidak valid / waktu<=0).
df_bersih = (df.dropna()
               .drop_duplicates(["rep", "distribusi", "algoritma"])
               .query("valid and waktu_ms > 0")
               .copy())
catat(f"Baris dibuang saat pembersihan: {len(df) - len(df_bersih)}")

# Outlier ditandai (aturan IQR 1,5x), TIDAK dibuang: itu pengukuran sah (noise CPU/OS).
def tandai(g):
    q1, q3 = g.quantile([.25, .75]); iqr = q3 - q1
    return (g < q1 - 1.5 * iqr) | (g > q3 + 1.5 * iqr)
df_bersih["outlier_iqr"] = df_bersih.groupby(["distribusi", "algoritma"])["waktu_ms"].transform(tandai)
catat(f"Outlier ditandai (tidak dibuang): {int(df_bersih['outlier_iqr'].sum())}")
df_bersih.to_csv(f"{args.out}/dataset_bersih.csv", index=False)

# ------------------------------------------------------------ 2. Statistik deskriptif
def ringkas(x):
    n = len(x); m = x.mean(); sd = x.std(ddof=1)
    q1, q3 = x.quantile([.25, .75])
    se = sd / np.sqrt(n); tcrit = stats.t.ppf(.975, n - 1)
    return pd.Series({
        "n": n, "mean": m, "median": x.median(), "SD": sd, "varians": sd ** 2,
        "Q1": q1, "Q3": q3, "IQR": q3 - q1, "min": x.min(), "max": x.max(),
        "skewness": stats.skew(x, bias=False), "kurtosis": stats.kurtosis(x, bias=False),
        "CI95_bawah": m - tcrit * se, "CI95_atas": m + tcrit * se,
        "jml_outlier": int(tandai(x).sum()),
    })
desk = (df_bersih.groupby(["distribusi", "algoritma"])["waktu_ms"].apply(ringkas)
        .unstack().round(3).reset_index())
desk.to_csv(f"{args.out}/tabel_deskriptif.csv", index=False)
catat("\n=== 2. STATISTIK DESKRIPTIF (ms) ===")
catat(desk.to_string(index=False))

# ------------------------------------------------------------ 3. Karakteristik distribusi
catat("\n=== 3. UJI NORMALITAS (Shapiro-Wilk, alpha 0,05) ===")
norm_rows = []
for (d, a), g in df_bersih.groupby(["distribusi", "algoritma"]):
    w, p = stats.shapiro(g["waktu_ms"])
    norm_rows.append({"distribusi": d, "data": a, "W": w, "p_value": p,
                      "normal": "ya" if p > .05 else "tidak"})

# Selisih berpasangan QuickSort - MergeSort per rep (bahan untuk Anggota 3)
wide = df_bersih.pivot_table(index=["distribusi", "rep"], columns="algoritma",
                             values="waktu_ms").reset_index()
wide["selisih_qs_ms"] = wide["quicksort"] - wide["mergesort"]
wide.to_csv(f"{args.out}/dataset_berpasangan.csv", index=False)
for d, g in wide.groupby("distribusi"):
    w, p = stats.shapiro(g["selisih_qs_ms"])
    norm_rows.append({"distribusi": d, "data": "SELISIH (QS - MS)", "W": w, "p_value": p,
                      "normal": "ya" if p > .05 else "tidak"})
norm = pd.DataFrame(norm_rows).round(4)
norm.to_csv(f"{args.out}/uji_normalitas.csv", index=False)
catat(norm.to_string(index=False))
catat("Catatan: yang menentukan paired t-test adalah normalitas SELISIH, bukan tiap algoritma.")

catat("\nLevene (kesamaan varians QS vs MS):")
for d, g in wide.groupby("distribusi"):
    s, p = stats.levene(g["quicksort"], g["mergesort"])
    catat(f"  {d:<14} statistik={s:.3f}  p={p:.4f}")

# ------------------------------------------------------------ 4. Visualisasi
utama = df_bersih[df_bersih["algoritma"].isin(["quicksort", "mergesort"])]
warna = {"quicksort": "#d95f02", "mergesort": "#1b9e77"}
urut_d = ["random", "nearly_sorted"]
lab = {"random": "Random", "nearly_sorted": "Nearly sorted"}

# 4a. Boxplot + titik data
fig, ax = plt.subplots(figsize=(8, 5))
sns.boxplot(data=utama, x="distribusi", y="waktu_ms", hue="algoritma", order=urut_d,
            palette=warna, fliersize=0, ax=ax)
sns.stripplot(data=utama, x="distribusi", y="waktu_ms", hue="algoritma", order=urut_d,
              dodge=True, palette=["#222222"]*2, alpha=.35, size=3, legend=False, ax=ax)
ax.set_xticks(range(2)); ax.set_xticklabels([lab[x] for x in urut_d]); ax.set_xlabel("Distribusi data")
ax.set_ylabel("Waktu eksekusi (ms)")
ax.set_title("Boxplot waktu eksekusi QuickSort vs MergeSort (N = 50.000, n = 50)")
ax.legend(title="Algoritma"); fig.tight_layout()
fig.savefig(f"{args.out}/grafik_1_boxplot.png", dpi=200); plt.close(fig)

# 4b. Histogram per kondisi
g = sns.displot(data=utama, x="waktu_ms", hue="algoritma", col="distribusi", col_order=urut_d,
                palette=warna, bins=15, kde=True, alpha=.5, height=4, aspect=1.2,
                facet_kws={"sharex": False})
g.set_axis_labels("Waktu eksekusi (ms)", "Frekuensi")
for ax, d in zip(g.axes.flat, urut_d):
    ax.set_title(lab[d]); ax.yaxis.set_major_locator(MaxNLocator(integer=True))
g._legend.set_title("Algoritma")
g.figure.suptitle("Histogram distribusi waktu eksekusi", y=1.03)
g.savefig(f"{args.out}/grafik_2_histogram.png", dpi=200); plt.close("all")

# 4c. Rata-rata + error bar 95% CI
fig, ax = plt.subplots(figsize=(8, 5))
lebar = .35
for i, a in enumerate(["quicksort", "mergesort"]):
    sub = desk[desk["algoritma"] == a].set_index("distribusi").loc[urut_d]
    x = np.arange(2) + (i - .5) * lebar
    err = [sub["mean"] - sub["CI95_bawah"], sub["CI95_atas"] - sub["mean"]]
    ax.bar(x, sub["mean"], lebar, yerr=err, capsize=5, color=warna[a], label=a, alpha=.9)
    for xi, m in zip(x, sub["mean"]):
        ax.text(xi, m + 2.2, f"{m:.1f}", ha="center", fontsize=9)
ax.set_xticks(range(2)); ax.set_xticklabels([lab[x] for x in urut_d])
ax.set_ylabel("Rata-rata waktu eksekusi (ms)"); ax.set_xlabel("Distribusi data")
ax.set_title("Rata-rata waktu eksekusi dengan 95% Confidence Interval")
ax.grid(axis="x", visible=False); ax.legend(title="Algoritma"); fig.tight_layout()
fig.savefig(f"{args.out}/grafik_3_mean_CI95.png", dpi=200); plt.close(fig)

# 4d. Histogram + Q-Q plot selisih berpasangan (bahan Anggota 3)
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
for j, d in enumerate(urut_d):
    s = wide.loc[wide["distribusi"] == d, "selisih_qs_ms"]
    sns.histplot(s, bins=12, kde=True, ax=axes[0, j], color="#7570b3")
    axes[0, j].axvline(0, color="k", ls="--", lw=1)
    axes[0, j].set_title(f"Selisih QS - MS ({lab[d]})"); axes[0, j].set_xlabel("Selisih (ms)"); axes[0, j].set_ylabel("Frekuensi")
    stats.probplot(s, dist="norm", plot=axes[1, j])
    axes[1, j].set_title(f"Q-Q plot selisih ({lab[d]})"); axes[1, j].set_xlabel("Kuantil teoretis"); axes[1, j].set_ylabel("Nilai terurut (ms)")
fig.tight_layout(); fig.savefig(f"{args.out}/grafik_4_selisih_qq.png", dpi=200); plt.close(fig)

# 4e. Tren per repetisi (cek drift termal / frekuensi CPU)
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=False)
for ax, d in zip(axes, urut_d):
    sub = utama[utama["distribusi"] == d]
    sns.lineplot(data=sub, x="rep", y="waktu_ms", hue="algoritma", palette=warna,
                 marker="o", ms=3, ax=ax, legend=False)
    ax.set_title(lab[d]); ax.set_xlabel("Repetisi"); ax.set_ylabel("Waktu (ms)")
fig.suptitle("Waktu eksekusi per repetisi (memeriksa drift selama run)")
fig.legend(handles=[Line2D([0], [0], color=warna[a], marker="o", ms=4, label=a) for a in warna],
           loc="lower center", ncol=2, title="Algoritma")
fig.tight_layout(rect=[0, 0.1, 1, 1]); fig.savefig(f"{args.out}/grafik_5_tren_repetisi.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------ 5. Ringkasan praktis
catat("\n=== 5. RINGKASAN BAGI LAPORAN ===")
for d in urut_d:
    q = desk[(desk.distribusi == d) & (desk.algoritma == "quicksort")].iloc[0]
    m = desk[(desk.distribusi == d) & (desk.algoritma == "mergesort")].iloc[0]
    sel = (q["mean"] - m["mean"]) / m["mean"] * 100
    catat(f"{lab[d]:<14}: mean QS {q['mean']:.2f} ms vs MS {m['mean']:.2f} ms "
          f"(QS {sel:+.1f}% terhadap MS)")
catat("Timsort hanya baseline (tidak diuji di H0/H1), lihat tabel_deskriptif.csv.")

with open(f"{args.out}/log_pengolahan_data.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print(f"\nSelesai. Semua output ada di folder: {args.out}/")
