
import wfdb
import numpy as np
from pathlib import Path

# Locate project folder
base = Path(__file__).resolve().parent.parent

# Read ECG samples
record = wfdb.rdrecord(
    str(base / "dataset" / "100"),
    sampto=3600
)

ecg = record.p_signal[:, 0]

# Convert mV into integer microvolts
samples = np.clip(
    np.rint(ecg * 1000),
    -32768,
    32767
).astype(np.int16)

# Create output memory file
output = base / "dataset" / "ecg_samples.mem"

with open(output, "w") as f:
    for sample in samples:
        f.write(f"{int(sample) & 0xFFFF:04X}\n")

print("CardioEdge - Conversion Successful")
print("Total samples:", len(samples))
print("Data width: 16 bits")
print("Minimum value:", samples.min())
print("Maximum value:", samples.max())
print("Memory file:", output)
