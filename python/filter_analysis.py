
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

base = Path(__file__).resolve().parent.parent

# Load original ECG
with open(base / "dataset" / "ecg_samples.mem") as f:
    clean = np.array([
        int(line.strip(), 16)
        for line in f if line.strip()
    ], dtype=np.uint16).view(np.int16).astype(float)

# Load actual Verilog simulation output
data = np.loadtxt(
    base / "results" / "filtered_ecg.csv",
    delimiter=",",
    skiprows=1
)

noisy = data[:, 1]
filtered = data[:, 2]

assert len(clean) == len(noisy) == 3600
assert np.array_equal(data[:, 0], np.arange(3600))

fs = 360
t = np.arange(len(clean)) / fs

# Reference 4-tap moving average
reference = np.convolve(
    clean, np.ones(4) / 4, mode="full"
)[:len(clean)]

# Ignore filter startup transient
s = slice(3, None)

def snr(signal, error):
    return 10 * np.log10(
        np.mean(signal**2) / np.mean(error**2)
    )

snr_before = snr(
    clean[s], noisy[s] - clean[s]
)

snr_after = snr(
    reference[s], filtered[s] - reference[s]
)

improvement = snr_after - snr_before

print("=" * 45)
print("CARDIOEDGE - FILTER PERFORMANCE")
print("=" * 45)
print(f"Samples processed: {len(clean)}")
print(f"Input SNR: {snr_before:.2f} dB")
print(f"Output SNR: {snr_after:.2f} dB")
print(f"SNR improvement: {improvement:.2f} dB")
print("=" * 45)

# Plot all three signals
fig, ax = plt.subplots(
    3, 1, figsize=(14, 9),
    sharex=True, sharey=True
)

ax[0].plot(t, clean, color="green")
ax[0].set_title("Original ECG Signal")

ax[1].plot(t, noisy, color="red")
ax[1].set_title("Noisy ECG Signal")

ax[2].plot(t, filtered, color="blue")
ax[2].set_title("Verilog FIR Filter Output")
ax[2].set_xlabel("Time (seconds)")

for a in ax:
    a.grid(True, alpha=0.3)
    a.set_ylabel("Amplitude")

plt.tight_layout()

plt.savefig(
    base / "results" / "08_filter_performance.png",
    dpi=300
)

plt.show()
