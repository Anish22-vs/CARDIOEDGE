
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

base = Path(__file__).resolve().parent.parent

# Load original 16-bit ECG samples
with open(base / "dataset" / "ecg_samples.mem") as f:
    clean = np.array([
        int(line.strip(), 16)
        for line in f if line.strip()
    ], dtype=np.uint16).view(np.int16)

fs = 360
t = np.arange(len(clean)) / fs

# Generate reproducible noise
rng = np.random.default_rng(42)

noise = (
    150 * np.sin(2 * np.pi * 50 * t)
    + rng.normal(0, 80, len(clean))
)

# Add noise to original ECG
noisy = np.clip(
    clean.astype(float) + noise,
    -32768, 32767
).astype(np.int16)

# Export noisy samples for Vivado
output = base / "dataset" / "ecg_noisy.mem"

with open(output, "w") as f:
    for sample in noisy:
        f.write(f"{int(sample) & 0xFFFF:04x}\n")

print("=" * 40)
print("CARDIOEDGE - NOISE GENERATION")
print("=" * 40)
print("Total samples:", len(noisy))
print("Sampling frequency:", fs, "Hz")
print("Interference frequency: 50 Hz")
print("Memory file:", output)
print("Noise generation successful!")

# Compare clean and noisy ECG
fig, ax = plt.subplots(2, 1, figsize=(12, 7))

ax[0].plot(t, clean, color="green")
ax[0].set_title("Original ECG Signal")
ax[0].grid(True)

ax[1].plot(t, noisy, color="red")
ax[1].set_title("Noisy ECG Signal")
ax[1].set_xlabel("Time (seconds)")
ax[1].grid(True)

plt.tight_layout()

plt.savefig(
    base / "results" / "07_noisy_ecg.png",
    dpi=200
)

plt.show()
