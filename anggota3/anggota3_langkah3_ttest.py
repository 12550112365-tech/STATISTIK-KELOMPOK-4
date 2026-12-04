from pathlib import Path
import pandas as pd
from scipy import stats

folder = Path(__file__).parent
df = pd.read_csv(folder / "dataset_berpasangan.csv")

ALPHA = 0.025   # sudah dikoreksi Bonferroni

for nama in ["random", "nearly_sorted"]:
    g = df[df["distribusi"] == nama]

    # ttest_rel = paired t-test (pasangan = baris dengan rep yang sama)
    hasil = stats.ttest_rel(g["quicksort"], g["mergesort"])
    ci = hasil.confidence_interval(confidence_level=1 - ALPHA)

    # Cohen's d untuk data berpasangan
    s = g["selisih_qs_ms"]
    d = s.mean() / s.std(ddof=1)

    print(f"\n=== Paired t-test: {nama} ===")
    print(f"Rata-rata selisih (QS - MS): {s.mean():.3f} ms")
    print(f"t({int(hasil.df)}) = {hasil.statistic:.3f}")
    print(f"p-value = {hasil.pvalue:.3e}")
    print(f"CI {100 * (1 - ALPHA):.1f}% selisih: [{ci.low:.3f}, {ci.high:.3f}] ms")
    print(f"Cohen's d = {d:.3f}")
    print("Keputusan:", "TOLAK H0" if hasil.pvalue <= ALPHA else "GAGAL TOLAK H0")