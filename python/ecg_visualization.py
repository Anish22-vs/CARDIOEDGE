import wfdb
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

base = Path(__file__).resolve().parent.parent
dataset = base / "dataset" / "100"

record = wfdb.rdrecord(str(dataset), sampto=3600)

ecg = record.p_signal[:, 0]
fs = record.fs
time = np.arange(len(ecg)) / fs

print("CardioEdge - ECG Analysis")
print("Sampling frequency:", fs, "Hz")
print("Total samples:", len(ecg))

plt.figure(figsize=(12, 5))
plt.plot(time, ecg, color="red")
plt.title("CardioEdge - Real ECG Signal")
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude (mV)")
plt.grid(True)
plt.tight_layout()
plt.show()