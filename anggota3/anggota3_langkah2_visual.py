from pathlib import Path
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

folder = Path(__file__).parent
df = pd.read_csv(folder / "dataset_berpasangan.csv")

label = {"random": "Random", "nearly_sorted": "Nearly sorted"}
fig, axes = plt.subplots(2, 2, figsize=(10, 8))

for kolom, nama in enumerate(["random", "nearly_sorted"]):
    s = df[df["distribusi"] == nama]["selisih_qs_ms"]

    # Baris atas: histogram selisih
    axes[0, kolom].hist(s, bins=12, edgecolor="white")
    axes[0, kolom].axvline(0, color="k", linestyle="--")
    axes[0, kolom].set_title(f"Histogram selisih QS - MS ({label[nama]})")
    axes[0, kolom].set_xlabel("Selisih (ms)")
    axes[0, kolom].set_ylabel("Frekuensi")

    # Baris bawah: Q-Q plot
    stats.probplot(s, dist="norm", plot=axes[1, kolom])
    axes[1, kolom].set_title(f"Q-Q plot selisih ({label[nama]})")

plt.tight_layout()
plt.savefig(folder / "anggota3_grafik_asumsi.png", dpi=200)
plt.show()