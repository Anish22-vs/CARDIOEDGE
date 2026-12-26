from pathlib import Path
import time

import numpy as np
import pandas as pd
import wfdb

from optimized_config import (
    MIN_THRESHOLD,
    MAX_THRESHOLD,
    THRESHOLD_MULTIPLIER,
    REFRACTORY_SAMPLES,
    SAMPLE_RATE,
)

BASE = Path(__file__).resolve().parent.parent

RECORDS = ["100", "101", "103", "105", "200"]

TOLERANCE = 54

BEAT_TYPES = set("NLRBAaJSVrFejnE/fQ")


def detect_beats(samples):
    delay1 = 0
    delay2 = 0
    delay3 = 0

    baseline = 0
    magnitude_avg = 0

    above_threshold = False
    refractory_count = 0

    beats = []

    start = time.perf_counter()

    for i, sample in enumerate(samples):

        # Four-sample moving average
        output = (
            sample + delay1 + delay2 + delay3
        ) >> 2

        delay3 = delay2
        delay2 = delay1
        delay1 = sample

        # Baseline correction
        baseline += output - (baseline >> 8)

        corrected = output - (baseline >> 8)

        magnitude = abs(corrected)

        # Adaptive magnitude tracking
        magnitude_avg += magnitude - (magnitude_avg >> 8)

        # Optimized adaptive threshold
        adaptive_threshold = max(
            MIN_THRESHOLD,
            min(
                MAX_THRESHOLD,
                (
                    (magnitude_avg >> 8)
                    * int(THRESHOLD_MULTIPLIER * 2)
                ) >> 1
            )
        )

        above = magnitude > adaptive_threshold

        # Heartbeat detection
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

    return beats, elapsed


def validate_beats(beats, reference):

    tp = 0
    fp = 0
    fn = 0

    errors = []

    i = 0
    j = 0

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

    f1 = 200 * tp / max(
        2 * tp + fp + fn,
        1
    )

    timing_error = (
        np.mean(errors) * 1000 / SAMPLE_RATE
        if errors
        else float("nan")
    )

    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "sensitivity": sensitivity,
        "precision": precision,
        "F1": f1,
        "timing_error_ms": timing_error,
    }


def main():

    results = []

    total_tp = 0
    total_fp = 0
    total_fn = 0

    print("\n========== CARDIOEDGE ==========")
    print("Optimized ECG Heartbeat Detection")
    print("================================")

    for record_id in RECORDS:

        print(f"\nProcessing Record {record_id}...")

        folder = BASE / "dataset"

        if record_id != "100":
            folder = folder / "validation"

        path = str(folder / record_id)

        record = wfdb.rdrecord(path)
        annotation = wfdb.rdann(path, "atr")

        if record.fs != SAMPLE_RATE:
            raise ValueError(
                f"Unexpected sample rate for {record_id}: "
                f"{record.fs}"
            )

        channel = record.sig_name.index("MLII")

        samples = np.clip(
            np.rint(
                record.p_signal[:, channel] * 1000
            ),
            -32768,
            32767
        ).astype(np.int16).tolist()

        reference = [
            int(position)
            for position, symbol in zip(
                annotation.sample,
                annotation.symbol
            )
            if symbol in BEAT_TYPES
        ]

        beats, elapsed = detect_beats(samples)

        metrics = validate_beats(
            beats,
            reference
        )

        throughput = len(samples) / max(
            elapsed,
            1e-12
        )

        result = {
            "record": record_id,
            "samples": len(samples),
            "reference_beats": len(reference),
            "detected_beats": len(beats),
            **metrics,
            "processing_ms": elapsed * 1000,
            "throughput": throughput,
        }

        results.append(result)

        total_tp += metrics["TP"]
        total_fp += metrics["FP"]
        total_fn += metrics["FN"]

        print("Reference beats:", len(reference))
        print("Detected beats:", len(beats))

        print(
            f"TP: {metrics['TP']} | "
            f"FP: {metrics['FP']} | "
            f"FN: {metrics['FN']}"
        )

        print(
            f"Sensitivity: "
            f"{metrics['sensitivity']:.2f}%"
        )

        print(
            f"Precision: "
            f"{metrics['precision']:.2f}%"
        )

        print(
            f"F1-score: "
            f"{metrics['F1']:.2f}%"
        )

        print(
            f"Mean timing error: "
            f"{metrics['timing_error_ms']:.3f} ms"
        )

    overall_sensitivity = (
        100 * total_tp / max(total_tp + total_fn, 1)
    )

    overall_precision = (
        100 * total_tp / max(total_tp + total_fp, 1)
    )

    overall_f1 = (
        200 * total_tp
        / max(2 * total_tp + total_fp + total_fn, 1)
    )

    print("\n===== OVERALL CARDIOEDGE VALIDATION =====")

    print("Records tested:", len(RECORDS))

    print("True positives:", total_tp)
    print("False positives:", total_fp)
    print("False negatives:", total_fn)

    print(
        f"Sensitivity: {overall_sensitivity:.2f}%"
    )

    print(
        f"Precision: {overall_precision:.2f}%"
    )

    print(
        f"F1-score: {overall_f1:.2f}%"
    )

    output_path = (
        BASE / "results" / "optimized_validation.csv"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    pd.DataFrame(results).to_csv(
        output_path,
        index=False
    )

    print("\nResults saved:", output_path)
    print("========================================")


if __name__ == "__main__":
    main()
