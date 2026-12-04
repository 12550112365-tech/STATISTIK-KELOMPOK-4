from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

folder = Path(__file__).parent
df = pd.read_csv(folder / "dataset_berpasangan.csv")

ALPHA = 0.025

for nama in ["random", "nearly_sorted"]:
    s = df[df["distribusi"] == nama]["selisih_qs_ms"].to_numpy()
    n = len(s)

    # Uji Wilcoxon dua arah pada selisih
    hasil = stats.wilcoxon(s, alternative="two-sided")

    # Hitung W+ dan W- dari peringkat |selisih|
    peringkat = stats.rankdata(np.abs(s))
    w_plus = peringkat[s > 0].sum()
    w_minus = peringkat[s < 0].sum()

    # Effect size: rank-biserial correlation
    r_rb = (w_plus - w_minus) / (n * (n + 1) / 2)

    # Estimator Hodges-Lehmann: median dari semua rata-rata pasangan selisih
    i, j = np.triu_indices(n)
    hl = np.median((s[i] + s[j]) / 2)

    print(f"\n=== Wilcoxon: {nama} ===")
    print(f"Median selisih (QS - MS): {np.median(s):.3f} ms")
    print(f"Hodges-Lehmann: {hl:.3f} ms")
    print(f"W+ = {w_plus:.0f}, W- = {w_minus:.0f}, W (statistik scipy) = {hasil.statistic:.0f}")
    print(f"p-value = {hasil.pvalue:.3e}")
    print(f"Rank-biserial r = {r_rb:.3f}")
    print("Keputusan:", "TOLAK H0" if hasil.pvalue <= ALPHA else "GAGAL TOLAK H0")