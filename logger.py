import csv
import statistics as stats
from pathlib import Path
import argparse
import matplotlib.pyplot as plt

DATA_FILE = Path("sample_data.csv")
OUT_FILE = Path("logged_output.csv")
PLOT_FILE = Path("calibration_plot.png")
WINDOW = 3
OUTLIER_Z = 2.0


def load_csv(path):
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((float(row["time"]), float(row["value"])))
    return rows


def load_serial(path):
    rows = []
    with open(path) as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            rows.append((float(i), float(line)))
    return rows


def load_data(path):
    if str(path).endswith(".csv"):
        return load_csv(path)
    return load_serial(path)


def moving_average(values, window=WINDOW):
    out = []
    for i in range(len(values)):
        chunk = values[max(0, i - window + 1): i + 1]
        out.append(sum(chunk) / len(chunk))
    return out


def detect_outliers(values):
    if len(values) < 2:
        return [False] * len(values)
    mu = stats.mean(values)
    sd = stats.stdev(values) if len(values) > 2 else 0.0
    if sd == 0:
        return [False] * len(values)
    return [abs((v - mu) / sd) > OUTLIER_Z for v in values]


def calibrate(values):
    baseline = stats.mean(values[:3]) if len(values) >= 3 else stats.mean(values)
    calibrated = [v - baseline for v in values]
    filtered = moving_average(calibrated)
    return baseline, calibrated, filtered


def save_csv(times, raw, calibrated, filtered, outliers, path):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "raw_value", "calibrated_value", "filtered_value", "outlier"])
        for t, r, c, flt, o in zip(times, raw, calibrated, filtered, outliers):
            writer.writerow([t, r, c, flt, int(o)])


def plot_data(times, raw, calibrated, filtered, outliers, path):
    plt.figure(figsize=(9, 5))
    plt.plot(times, raw, marker="o", label="Raw")
    plt.plot(times, calibrated, marker="o", label="Calibrated")
    plt.plot(times, filtered, marker="o", label="Filtered")
    if any(outliers):
        xo = [t for t, o in zip(times, outliers) if o]
        yo = [v for v, o in zip(calibrated, outliers) if o]
        plt.scatter(xo, yo, color="red", s=80, label="Outlier")
    plt.axhline(0, color="gray", linewidth=1, linestyle="--")
    plt.title("Sensor-Style Data Logger")
    plt.xlabel("Time")
    plt.ylabel("Value")
    plt.grid(True, alpha=0.25)
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.savefig(path, dpi=160)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default=str(DATA_FILE))
    args = parser.parse_args()
    rows = load_data(args.input)
    times = [t for t, _ in rows]
    raw = [v for _, v in rows]
    baseline, calibrated, filtered = calibrate(raw)
    outliers = detect_outliers(raw)
    save_csv(times, raw, calibrated, filtered, outliers, OUT_FILE)
    plot_data(times, raw, calibrated, filtered, outliers, PLOT_FILE)
    print(f"Loaded {len(rows)} samples from {args.input}")
    print(f"Baseline: {baseline:.4f}")
    print(f"Mean raw: {stats.mean(raw):.4f}")
    print(f"Mean calibrated: {stats.mean(calibrated):.4f}")
    print(f"Outliers: {sum(outliers)}")
    print(f"Wrote {OUT_FILE}")
    print(f"Wrote {PLOT_FILE}")


if __name__ == "__main__":
    main()