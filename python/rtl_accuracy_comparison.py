from pathlib import Path
import pandas as pd
import wfdb

BASE = Path(__file__).resolve().parent.parent

SAMPLE_RATE = 360
TOLERANCE = 54
SAMPLE_LIMIT = 3600

BEAT_TYPES = {
    "N", "L", "R", "A", "V", "F",
    "e", "j", "E", "J", "S", "a", "/", "f", "Q"
}

# Read reference annotations
annotation = wfdb.rdann(
    str(BASE / "dataset" / "100"),
    "atr"
)

reference = sorted(
    int(sample)
    for sample, symbol in zip(
        annotation.sample,
        annotation.symbol
    )
    if sample < SAMPLE_LIMIT and symbol in BEAT_TYPES
)

# Read RTL detections
csv_path = BASE / "results" / "rtl_optimized_beats.csv"
df = pd.read_csv(csv_path)

detected = sorted(df["sample"].astype(int).tolist())

# Match each detection to at most one reference beat
candidates = sorted(
    (
        abs(d - r),
        d_index,
        r_index
    )
    for d_index, d in enumerate(detected)
    for r_index, r in enumerate(reference)
    if abs(d - r) <= TOLERANCE
)

matched_detected = set()
matched_reference = set()
errors = []

for error, d_index, r_index in candidates:
    if (
        d_index not in matched_detected
        and r_index not in matched_reference
    ):
        matched_detected.add(d_index)
        matched_reference.add(r_index)
        errors.append(error)

tp = len(errors)
fp = len(detected) - tp
fn = len(reference) - tp

sensitivity = 100 * tp / (tp + fn) if tp + fn else 0
precision = 100 * tp / (tp + fp) if tp + fp else 0

f1 = (
    2 * precision * sensitivity / (precision + sensitivity)
    if precision + sensitivity else 0
)

mean_error = (
    sum(errors) / len(errors) * 1000 / SAMPLE_RATE
    if errors else 0
)

print("\n===== CARDIOEDGE RTL ACCURACY REPORT =====")
print("Dataset: MIT-BIH Record 100")
print("Duration: 10 seconds")
print("Reference beats:", len(reference))
print("RTL detected beats:", len(detected))
print("True positives:", tp)
print("False positives:", fp)
print("False negatives:", fn)
print(f"Sensitivity: {sensitivity:.2f}%")
print(f"Precision: {precision:.2f}%")
print(f"F1-score: {f1:.2f}%")
print(f"Mean timing error: {mean_error:.3f} ms")

output = BASE / "results" / "rtl_accuracy_report.csv"

pd.DataFrame([{
    "record": "100",
    "samples": SAMPLE_LIMIT,
    "reference_beats": len(reference),
    "detected_beats": len(detected),
    "TP": tp,
    "FP": fp,
    "FN": fn,
    "sensitivity": sensitivity,
    "precision": precision,
    "F1": f1,
    "mean_timing_error_ms": mean_error
}]).to_csv(output, index=False)

print("\nReport saved:", output)
