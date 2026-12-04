from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

folder = Path(__file__).parent
df = pd.read_csv(folder / "dataset_berpasangan.csv")

ALPHA = 0.025
UJI_UTAMA = {"random": "Wilcoxon", "nearly_sorted": "Paired t-test"}


def keputusan(p):
    return "Tolak H0" if p <= ALPHA else "Gagal tolak H0"


baris = []
for nama in ["random", "nearly_sorted"]:
    g = df[df["distribusi"] == nama]
    s = g["selisih_qs_ms"].to_numpy()
    n = len(s)
    p_shapiro = stats.shapiro(s).pvalue

    # --- Paired t-test
    t = stats.ttest_rel(g["quicksort"], g["mergesort"])
    ci = t.confidence_interval(confidence_level=1 - ALPHA)
    baris.append({
        "distribusi": nama, "uji": "Paired t-test",
        "peran": "utama" if UJI_UTAMA[nama] == "Paired t-test" else "pembanding",
        "n": n, "statistik": round(t.statistic, 3), "df": int(t.df),
        "p_value": t.pvalue, "alpha": ALPHA,
        "ukuran_selisih": round(s.mean(), 3),
        "keterangan_ukuran": "rata-rata selisih (ms)",
        "ci_bawah": round(ci.low, 3), "ci_atas": round(ci.high, 3),
        "effect_size": round(s.mean() / s.std(ddof=1), 3),
        "jenis_effect_size": "Cohen's d (berpasangan)",
        "keputusan": keputusan(t.pvalue), "p_shapiro_selisih": round(p_shapiro, 4),
    })

    # --- Wilcoxon
    w = stats.wilcoxon(s, alternative="two-sided")
    peringkat = stats.rankdata(np.abs(s))
    w_plus, w_minus = peringkat[s > 0].sum(), peringkat[s < 0].sum()
    i, j = np.triu_indices(n)
    hl = np.median((s[i] + s[j]) / 2)
    baris.append({
        "distribusi": nama, "uji": "Wilcoxon",
        "peran": "utama" if UJI_UTAMA[nama] == "Wilcoxon" else "pembanding",
        "n": n, "statistik": w.statistic, "df": np.nan,
        "p_value": w.pvalue, "alpha": ALPHA,
        "ukuran_selisih": round(hl, 3),
        "keterangan_ukuran": "Hodges-Lehmann (ms)",
        "ci_bawah": np.nan, "ci_atas": np.nan,
        "effect_size": round((w_plus - w_minus) / (n * (n + 1) / 2), 3),
        "jenis_effect_size": "Rank-biserial r",
        "keputusan": keputusan(w.pvalue), "p_shapiro_selisih": round(p_shapiro, 4),
    })

hasil = pd.DataFrame(baris)
hasil.to_csv(folder / "hasil_inferensial.csv", index=False)

# Tampilan ringkas di terminal
tampil = hasil[["distribusi", "uji", "peran", "statistik", "p_value",
                "ukuran_selisih", "effect_size", "keputusan"]].copy()
tampil["p_value"] = tampil["p_value"].map(lambda x: f"{x:.2e}")
print(tampil.to_string(index=False))
print("\nTersimpan: hasil_inferensial.csv")