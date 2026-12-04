#!/usr/bin/env python3
"""
Benchmark QuickSort vs MergeSort (+ Timsort sebagai baseline) pada data
Random dan Nearly Sorted.  UAS Statistik 2026 - Topik 01 - Anggota 1.

Desain:
  * Paired: pada repetisi ke-i, setiap algoritma mengurutkan array yang IDENTIK
    (salinan dari array yang sama, dibangkitkan dari seed = SEED_DASAR + i).
  * Urutan eksekusi algoritma diacak per repetisi (mencegah order effect).
  * Warm-up dibuang sebelum pencatatan; GC dimatikan saat pengukuran.
  * Kebenaran hasil diverifikasi di luar jendela waktu.

Pemakaian:
  python benchmark.py                    # N=50000, 50 repetisi
  python benchmark.py --n 100000 --reps 30
  python benchmark.py --reps 3 --out pilot.csv   # pilot
Output: <out>.csv (data mentah) dan <out>_spesifikasi.json
"""
import argparse, csv, gc, json, os, platform, random, sys, time

SEED_DASAR = 2026          # seed tetap -> eksperimen dapat direplikasi
PERSEN_TUKAR = 0.01        # nearly sorted: 1% N pasangan elemen ditukar acak


# ---------------------------------------------------------------- algoritma
def quicksort(a, rng):
    """QuickSort 3-way, pivot ACAK (menghindari O(n^2) pada data terurut/hampir
    terurut). Murni Python, tidak in-place. Kedalaman rekursi ~O(log n) rata-rata."""
    if len(a) <= 1:
        return a
    p = a[rng.randrange(len(a))]
    kecil = [x for x in a if x < p]
    sama = [x for x in a if x == p]
    besar = [x for x in a if x > p]
    return quicksort(kecil, rng) + sama + quicksort(besar, rng)


def mergesort(a):
    """MergeSort top-down, murni Python."""
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    kiri, kanan = mergesort(a[:mid]), mergesort(a[mid:])
    i = j = 0
    out = []
    ap = out.append
    nk, nr = len(kiri), len(kanan)
    while i < nk and j < nr:
        if kiri[i] <= kanan[j]:
            ap(kiri[i]); i += 1
        else:
            ap(kanan[j]); j += 1
    out.extend(kiri[i:]); out.extend(kanan[j:])
    return out


def timsort(a):
    return sorted(a)


# ---------------------------------------------------------------- data
def buat_data(distribusi, n, seed):
    rng = random.Random(seed)
    if distribusi == "random":
        return [rng.randint(0, 10 * n) for _ in range(n)]
    if distribusi == "nearly_sorted":
        a = sorted(rng.randint(0, 10 * n) for _ in range(n))
        for _ in range(int(n * PERSEN_TUKAR)):
            i, j = rng.randrange(n), rng.randrange(n)
            a[i], a[j] = a[j], a[i]
        return a
    raise ValueError(distribusi)


# ---------------------------------------------------------------- pengukuran
def ukur_ms(fungsi, data):
    """Kembalikan (waktu_ms, hasil). Salinan data dibuat SEBELUM timer jalan."""
    salinan = list(data)
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        hasil = fungsi(salinan)
        t1 = time.perf_counter_ns()
    finally:
        gc.enable()
    return (t1 - t0) / 1e6, hasil


def _ps(perintah):
    """Jalankan perintah PowerShell, kembalikan teks (atau None bila gagal/diblokir)."""
    import subprocess
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", perintah],
                           capture_output=True, text=True, timeout=20)
        return r.stdout.strip() or None
    except Exception:
        return None


def _spesifikasi_windows(info):
    """Isi otomatis deskripsi laptop Windows. Semua langkah opsional (try/except)
    sehingga satu kegagalan tidak membatalkan yang lain."""
    import ctypes, winreg

    def reg(path, nama):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as k:
                return str(winreg.QueryValueEx(k, nama)[0]).strip()
        except OSError:
            return None

    bios = r"HARDWARE\DESCRIPTION\System\BIOS"
    info["laptop_manufacturer"] = reg(bios, "SystemManufacturer")
    info["laptop_model"] = reg(bios, "SystemProductName")
    info["bios"] = reg(bios, "BIOSVersion")
    info["cpu_model"] = reg(r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
                            "ProcessorNameString")
    # RAM total (stdlib ctypes)
    class MEM(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong),
                    ("total", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong),
                    ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                    ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong),
                    ("x", ctypes.c_ulonglong)]
    try:
        m = MEM(); m.l = ctypes.sizeof(MEM)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        info["ram_gb"] = round(m.total / 1024 ** 3)
    except Exception:
        pass
    # Charger terpasang? (stdlib ctypes)
    kondisi = {}
    class PWR(ctypes.Structure):
        _fields_ = [("ac", ctypes.c_ubyte), ("f", ctypes.c_ubyte), ("pct", ctypes.c_ubyte),
                    ("s", ctypes.c_ubyte), ("a", ctypes.c_ulong), ("b", ctypes.c_ulong)]
    try:
        p = PWR(); ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(p))
        kondisi["charger_terpasang"] = {1: True, 0: False}.get(p.ac, "tidak diketahui")
        kondisi["baterai_persen"] = p.pct if p.pct <= 100 else "tidak diketahui"
    except Exception:
        pass
    plan = _ps("powercfg /getactivescheme")
    if plan:
        kondisi["power_plan"] = plan
    kondisi["catatan"] = "ISI MANUAL bila perlu: aplikasi lain ditutup, tidak menyentuh PC saat run"
    info["kondisi_run"] = kondisi
    # Core fisik, GPU, tipe penyimpanan via PowerShell (opsional)
    core = _ps("(Get-CimInstance Win32_Processor | Measure-Object NumberOfCores -Sum).Sum")
    if core and core.isdigit():
        info["cpu_physical_cores"] = int(core)
    gpu = _ps("(Get-CimInstance Win32_VideoController | Select -Expand Name) -join '; '")
    if gpu:
        info["gpu"] = gpu
        info["gpu_catatan"] = "Tidak digunakan; semua algoritma berjalan di CPU (pure Python)"
    disk = _ps("(Get-PhysicalDisk | ForEach-Object { $_.FriendlyName + ' [' + "
               "$_.MediaType + '/' + $_.BusType + ']' }) -join '; '")
    info["penyimpanan"] = disk or "ISI MANUAL (SSD/HDD)"


def spesifikasi(args):
    info = {
        "waktu_run": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "os": platform.platform(),
        "cpu_platform": platform.processor() or platform.machine(),
        "cpu_logical_cores": os.cpu_count(),
        "python": sys.version.replace("\n", " "),
        "python_implementation": platform.python_implementation(),
        "parameter": vars(args),
        "seed_dasar": SEED_DASAR,
        "seed_data_per_repetisi": f"seed_dasar + nomor repetisi ({SEED_DASAR + 1}..{SEED_DASAR + args.reps})",
        "persen_tukar_nearly_sorted": PERSEN_TUKAR,
        "library_eksternal": "tidak ada; algoritma dan pengukuran hanya memakai stdlib",
    }
    if platform.system() == "Windows":
        try:
            _spesifikasi_windows(info)
        except Exception as e:
            info["catatan_spesifikasi"] = f"deteksi otomatis sebagian gagal: {e}; isi manual"
    else:  # Linux
        try:
            with open("/proc/cpuinfo") as f:
                for baris in f:
                    if baris.startswith("model name"):
                        info["cpu_model"] = baris.split(":", 1)[1].strip(); break
            with open("/proc/meminfo") as f:
                info["ram_gb"] = round(int(f.readline().split()[1]) / 1024 ** 2, 1)
        except OSError:
            info["cpu_model"] = info["ram_gb"] = "ISI MANUAL"
    try:  # opsional; tanpa psutil tetap jalan
        import psutil
        info.setdefault("cpu_physical_cores", psutil.cpu_count(logical=False))
    except ImportError:
        pass
    return info


def ringkasan(baris):
    """Ringkasan cepat untuk sanity check (bukan analisis resmi -> itu tugas Anggota 2 & 3)."""
    import statistics as st
    w = {}
    for b in baris:
        w.setdefault((b["distribusi"], b["algoritma"]), {})[b["rep"]] = b["waktu_ms"]
    print("\n=== RINGKASAN (ms) ===")
    print(f"{'distribusi':<14}{'algoritma':<11}{'n':>4}{'mean':>9}{'median':>9}{'SD':>8}{'min':>9}{'max':>9}")
    for (d, a), v in sorted(w.items()):
        x = list(v.values())
        print(f"{d:<14}{a:<11}{len(x):>4}{st.mean(x):>9.2f}{st.median(x):>9.2f}"
              f"{st.stdev(x):>8.2f}{min(x):>9.2f}{max(x):>9.2f}")
    print("\nSelisih berpasangan (QuickSort - MergeSort):")
    for d in ("random", "nearly_sorted"):
        q, m = w[(d, "quicksort")], w[(d, "mergesort")]
        diff = [q[i] - m[i] for i in q]
        print(f"  {d:<14} mean={st.mean(diff):6.2f} ms  SD={st.stdev(diff):5.2f}  "
              f"QS lebih lambat di {sum(x > 0 for x in diff)}/{len(diff)} pasangan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50_000)
    ap.add_argument("--reps", type=int, default=50)
    ap.add_argument("--out", default="hasil_mentah.csv")
    args = ap.parse_args()

    sys.setrecursionlimit(10_000)
    rng_pivot = random.Random(SEED_DASAR)    # pivot acak QuickSort (reprodusibel)
    algoritma = {
        "quicksort": lambda d: quicksort(d, rng_pivot),
        "mergesort": mergesort,
        "timsort": timsort,
    }
    kondisi = ["random", "nearly_sorted"]
    rng_urutan = random.Random(SEED_DASAR)   # mengacak urutan eksekusi

    # --- warm-up: dibuang, tidak dicatat
    print("Warm-up...")
    for d in kondisi:
        w = buat_data(d, args.n, seed=-1)
        for nama, f in algoritma.items():
            for _ in range(2):
                ukur_ms(f, w)

    baris = []
    for rep in range(1, args.reps + 1):
        for d in kondisi:
            data = buat_data(d, args.n, seed=SEED_DASAR + rep)
            acuan = sorted(data)
            urutan = list(algoritma)
            rng_urutan.shuffle(urutan)
            for pos, nama in enumerate(urutan, 1):
                ms, hasil = ukur_ms(algoritma[nama], data)
                baris.append({
                    "rep": rep, "distribusi": d, "algoritma": nama,
                    "n": args.n, "seed_data": SEED_DASAR + rep,
                    "urutan_eksekusi": pos, "waktu_ms": round(ms, 4),
                    "valid": hasil == acuan,
                })
        print(f"  rep {rep}/{args.reps} selesai", end="\r", flush=True)
    print()

    if not all(b["valid"] for b in baris):
        sys.exit("ERROR: ada hasil sorting yang salah, data tidak valid!")

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        w.writeheader(); w.writerows(baris)
    spec_path = os.path.splitext(args.out)[0] + "_spesifikasi.json"
    with open(spec_path, "w") as f:
        json.dump(spesifikasi(args), f, indent=2, ensure_ascii=False)
    print(f"Tersimpan: {args.out} ({len(baris)} baris), {spec_path}")
    ringkasan(baris)


if __name__ == "__main__":
    main()
