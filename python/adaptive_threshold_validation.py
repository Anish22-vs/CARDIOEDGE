from pathlib import Path
import numpy as np
import pandas as pd
import wfdb
import time

BASE = Path(__file__).resolve().parent.parent

RECORDS = ["100", "101", "103", "105", "200"]

THRESHOLD = 500
REFRACTORY_SAMPLES = 72
SAMPLE_RATE = 360
TOLERANCE = 54

BEAT_TYPES = set("NLRBAaJSVrFejnE/fQ")

results = []

for record_id in RECORDS:

    print(f"\nProcessing Record {record_id}...")

    folder = BASE / "dataset"

    if record_id != "100":
        folder = folder / "validation"

    path = str(folder / record_id)

    record = wfdb.rdrecord(path)
    annotation = wfdb.rdann(path, "atr")

    assert record.fs == SAMPLE_RATE

    channel = record.sig_name.index("MLII")

    samples = np.clip(
        np.rint(record.p_signal[:, channel] * 1000),
        -32768,
        32767
    ).astype(np.int16).tolist()

    reference = [
        int(s)
        for s, symbol in zip(
            annotation.sample, annotation.symbol
        )
        if symbol in BEAT_TYPES
        and 0 <= s < len(samples)
    ]

    delay1 = delay2 = delay3 = 0
    baseline = 0
    above_threshold = False
    refractory_count = 0
    beats = []

    start = time.perf_counter()

    for i, sample in enumerate(samples):

        output = (
            sample + delay1 + delay2 + delay3
        ) >> 2

        delay3 = delay2
        delay2 = delay1
        delay1 = sample

        baseline += output - (baseline >> 8)
        corrected = output - (baseline >> 8)
        magnitude = abs(corrected)

        if i == 0:
            magnitude_avg = 0

        magnitude_avg += magnitude - (magnitude_avg >> 8)

        adaptive_threshold = max(
            350,
            min(1200, (magnitude_avg >> 8) * 3)
        )

        above = magnitude > adaptive_threshold

        if (
            above
            and not above_threshold
            and refractory_count == 0
        ):
            beats.append(i)
            refractory_count = REFRACTORY_SAMPLES

        elif refractory_count > 0:
            refractory_count -= 1

        above_threshold = above

    elapsed = time.perf_counter() - start

    tp = fp = fn = 0
    errors = []
    i = j = 0

    while i < len(reference) and j < len(beats):

        difference = beats[j] - reference[i]

        if abs(difference) <= TOLERANCE:
            tp += 1
            errors.append(abs(difference))
            i += 1
            j += 1

        elif difference < -TOLERANCE:
            fp += 1
            j += 1

        else:
            fn += 1
            i += 1

    fp += len(beats) - j
    fn += len(reference) - i

    sensitivity = 100 * tp / max(tp + fn, 1)
    precision = 100 * tp / max(tp + fp, 1)
    f1 = 200 * tp / max(2 * tp + fp + fn, 1)

    timing_error = (
        np.mean(errors) * 1000 / SAMPLE_RATE
        if errors else float("nan")
    )

    result = {
        "record": record_id,
        "samples": len(samples),
        "reference_beats": len(reference),
        "detected_beats": len(beats),
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "sensitivity_percent": round(sensitivity, 3),
        "precision_percent": round(precision, 3),
        "f1_percent": round(f1, 3),
        "mean_error_ms": round(timing_error, 3),
        "processing_ms": round(elapsed * 1000, 3),
        "throughput": round(len(samples) / elapsed)
    }

    results.append(result)

    print(f"Reference beats: {len(reference)}")
    print(f"Detected beats: {len(beats)}")
    print(f"TP: {tp} | FP: {fp} | FN: {fn}")
    print(f"Sensitivity: {sensitivity:.2f}%")
    print(f"Precision: {precision:.2f}%")
    print(f"F1-score: {f1:.2f}%")
    print(f"Mean timing error: {timing_error:.3f} ms")

df = pd.DataFrame(results)

output = BASE / "results" / "adaptive_threshold_validation.csv"

df.to_csv(output, index=False)

tp = df["TP"].sum()
fp = df["FP"].sum()
fn = df["FN"].sum()

print("\n===== OVERALL CARDIOEDGE VALIDATION =====")

print("Records tested:", len(df))
print("Total samples:", df["samples"].sum())
print("Reference beats:", df["reference_beats"].sum())
print("True positives:", tp)
print("False positives:", fp)
print("False negatives:", fn)

print(f"Sensitivity: {100*tp/max(tp+fn,1):.2f}%")
print(f"Precision: {100*tp/max(tp+fp,1):.2f}%")
print(f"F1-score: {200*tp/max(2*tp+fp+fn,1):.2f}%")

print("Results saved:", output)
print("========================================")
