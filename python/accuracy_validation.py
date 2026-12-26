
from pathlib import Path
import wfdb
import numpy as np
import csv

# Project directory
base = Path(__file__).resolve().parent.parent

# ECG sampling frequency
fs = 360
total_samples = 3600

# Matching tolerance: 150 milliseconds
tolerance = int(0.15 * fs)

# Load expert annotations
annotation = wfdb.rdann(
    str(base / "dataset" / "100"), "atr"
)

beat_symbols = set(
    "NLRBAaJSVrFejnE/fQ"
)

reference = [
    int(sample)
    for sample, symbol in zip(
        annotation.sample, annotation.symbol
    )
    if 0 <= sample < total_samples
    and symbol in beat_symbols
]

# Load actual Verilog detections
with open(
    base / "results" / "rtl_detected_beats.csv"
) as f:
    detected = [
        int(row["sample"])
        for row in csv.DictReader(f)
    ]

# One-to-one heartbeat matching
matched = set()
errors = []
tp = 0

for ref in reference:
    candidates = [
        (abs(det - ref), i)
        for i, det in enumerate(detected)
        if i not in matched
        and abs(det - ref) <= tolerance
    ]

    if candidates:
        error, index = min(candidates)
        matched.add(index)
        errors.append(error * 1000 / fs)
        tp += 1

fp = len(detected) - tp
fn = len(reference) - tp

sensitivity = tp / (tp + fn) if tp + fn else 0
precision = tp / (tp + fp) if tp + fp else 0

f1 = (
    2 * precision * sensitivity
    / (precision + sensitivity)
    if precision + sensitivity else 0
)

print("=" * 45)
print("CARDIOEDGE - ACCURACY VALIDATION")
print("=" * 45)

print("Dataset: MIT-BIH Record 100")
print("ECG Duration: 10 seconds")
print("Sampling Frequency: 360 Hz")
print("Matching Tolerance: 150 ms")

print("-" * 45)

print("Reference Heartbeats:", len(reference))
print("RTL Detected Heartbeats:", len(detected))
print("True Positives:", tp)
print("False Positives:", fp)
print("False Negatives:", fn)

print("-" * 45)

print(f"Sensitivity: {sensitivity * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"F1 Score: {f1 * 100:.2f}%")

if errors:
    print(f"Mean Timing Error: {np.mean(errors):.2f} ms")
    print(f"Maximum Timing Error: {max(errors):.2f} ms")

print("=" * 45)
