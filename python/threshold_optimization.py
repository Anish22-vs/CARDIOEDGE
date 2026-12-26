from pathlib import Path
from itertools import product
import subprocess
import sys
import pandas as pd

BASE = Path(__file__).resolve().parent.parent

source = BASE / "python/adaptive_threshold_validation.py"
original = source.read_text()

temporary = BASE / "python/optimization_trial.py"
output = BASE / "results/optimization_trial.csv"

results = []

combinations = list(product(
    [300, 350, 400],
    [800, 1000, 1200],
    [4, 5, 6]
))

for index, (low, high, multiplier) in enumerate(combinations, 1):

    print(f"\nExperiment {index}/27", flush=True)
    print(f"Min={low}, Max={high}, Multiplier={multiplier/2}",
          flush=True)

    code = original.replace(
        "350,\n",
        f"{low},\n"
    ).replace(
        "min(1200, (magnitude_avg >> 8) * 3)",
        f"min({high}, ((magnitude_avg >> 8) * {multiplier}) >> 1)"
    ).replace(
        "adaptive_threshold_validation.csv",
        "optimization_trial.csv"
    )

    temporary.write_text(code)

    subprocess.run(
        [sys.executable, str(temporary)],
        stdout=subprocess.DEVNULL,
        check=True
    )

    df = pd.read_csv(output)

    tp = int(df["TP"].sum())
    fp = int(df["FP"].sum())
    fn = int(df["FN"].sum())

    sensitivity = 100 * tp / (tp + fn)
    precision = 100 * tp / (tp + fp)
    f1 = 200 * tp / (2 * tp + fp + fn)

    results.append({
        "min_threshold": low,
        "max_threshold": high,
        "multiplier": multiplier / 2,
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "sensitivity": sensitivity,
        "precision": precision,
        "F1": f1
    })

    print(f"Sensitivity: {sensitivity:.2f}%")
    print(f"Precision: {precision:.2f}%")
    print(f"F1-score: {f1:.2f}%")

    pd.DataFrame(results).sort_values(
        "F1", ascending=False
    ).to_csv(
        BASE / "results/threshold_optimization.csv",
        index=False
    )

ranking = pd.DataFrame(results).sort_values(
    "F1", ascending=False
)

print("\n===== TOP 5 CONFIGURATIONS =====")
print(ranking.head(5).to_string(index=False))

print("\n===== OPTIMIZATION COMPLETE =====")
