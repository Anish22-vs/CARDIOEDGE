from pathlib import Path
import numpy as np
import time

BASE = Path(__file__).resolve().parent.parent

SAMPLE_RATE = 360
THRESHOLD = 500
REFRACTORY_SAMPLES = 72
LOW_BPM = 60
HIGH_BPM = 100

# Load the exact ECG samples used by Vivado
samples = []

with open(BASE / "dataset/ecg_samples.mem") as f:
    for line in f:
        value = int(line.strip(), 16)

        if value >= 32768:
            value -= 65536

        samples.append(value)

# Initialize processing registers
delay1 = delay2 = delay3 = 0
above_threshold = False
refractory_count = 0
previous_beat = None

filtered = []
beats = []
bpm_values = []

start = time.perf_counter()

for i, sample in enumerate(samples):

    # Four-sample moving average filter
    output = (sample + delay1 + delay2 + delay3) >> 2

    delay3 = delay2
    delay2 = delay1
    delay1 = sample

    filtered.append(output)

    # Heartbeat detection
    above = output > THRESHOLD

    if above and not above_threshold and refractory_count == 0:

        beats.append(i)
        refractory_count = REFRACTORY_SAMPLES

        if previous_beat is not None:

            rr = i - previous_beat
            bpm = (60 * SAMPLE_RATE) // rr

            bpm_values.append(bpm)

            if bpm < LOW_BPM:
                status = "LOW RATE ALERT"
            elif bpm > HIGH_BPM:
                status = "HIGH RATE ALERT"
            else:
                status = "WITHIN RANGE"

            print(f"Time: {i / SAMPLE_RATE:.2f}s | "
                  f"BPM: {bpm} | {status}")

        previous_beat = i

    elif refractory_count > 0:
        refractory_count -= 1

    above_threshold = above

elapsed = time.perf_counter() - start

print("\n===== CARDIOEDGE RESULTS =====")
print("Samples processed:", len(samples))
print("Detected heartbeats:", len(beats))

if bpm_values:
    print("Average BPM:", round(np.mean(bpm_values), 2))

print("Processing time:", round(elapsed * 1000, 3), "ms")
print("Throughput:", round(len(samples) / elapsed), "samples/sec")
print("==============================")
