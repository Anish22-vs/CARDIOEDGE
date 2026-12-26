# CardioEdge 🫀
### FPGA-targeted ECG processing · Adaptive R-peak detection · Raspberry Pi validation

**CardioEdge** is an educational digital-design and embedded signal-processing prototype. It converts annotated ECG recordings into 16-bit samples, smooths the waveform, detects heartbeats with an adaptive threshold, calculates heart rate, and raises low/high-rate flags. The same problem is explored using a **Python reference model** on a Raspberry Pi and **synthesizable Verilog RTL** verified in simulation and implemented *virtually* for an Artix-7 device using AMD Vivado.

[Explore RTL](rtl/) · [Testbenches](testbench/) · [Python validation](python/) · [Validation CSVs](results/) · [Vivado reports](vivado_reports/)

> **Status:** RTL simulated and Vivado implementation completed. **No physical FPGA board or ECG sensor was used**; measurements below are software/simulation results or FPGA-tool estimates. **Not for clinical use.**

## Why this project?

ECG-based heart-rate detection must cope with noise, slow baseline drift and variations in signal amplitude. A fixed amplitude threshold can miss low-amplitude beats or create false detections. CardioEdge investigates a lightweight, **integer-arithmetic signal-processing datapath** suitable for RTL design and edge-system prototyping.

## Architecture

![CardioEdge RTL architecture — filter, optimized detector, BPM calculation and verification pipeline](docs/cardioedge_architecture.svg)

**Figure 1 — FPGA-targeted CardioEdge architecture** (author-drawn block diagram reflecting the RTL source files).

```mermaid
flowchart TD
    DB["MIT-BIH ECG records · 360 Hz"] --> CONV["Python: mV → signed 16-bit samples"]
    CONV --> STIM["Sample stream + sample_valid"]
    STIM --> FIR["ecg_filter.v<br/>4-tap moving average"]
    FIR --> DET["heartbeat_detector_optimized.v<br/>baseline tracking → |amplitude|<br/>adaptive threshold → refractory gating"]
    DET --> COUNT["Heartbeat pulse + beat counter"]
    COUNT --> BPM["heart_rate_calculator.v<br/>RR interval → BPM"]
    BPM --> ALERT["BPM valid + low/high rate flags"]
    DB -. "Reference beat annotations" .-> VAL["Python validation / annotation matching"]
    COUNT -. "RTL beat positions" .-> VAL
    VAL --> REPORT["TP · FP · FN · sensitivity · precision · F1"]
    subgraph RTL["cardioedge_top.v — synthesizable Verilog RTL"]
      STIM
      FIR
      DET
      COUNT
      BPM
      ALERT
    end
```

**Design details:** The filter computes a four-sample signed average; the detector tracks the baseline and absolute amplitude, applies an adaptive threshold clipped between **400 and 1200** with multiplier **3**, and uses a **72-sample refractory interval** (0.20 s at 360 Hz). The calculator derives BPM from beat-to-beat sample intervals and flags readings below **60 BPM** or above **100 BPM**. `sample_valid` gates state updates, separating the 360 Hz ECG sample rate from the RTL clock.

## Results at a glance

| Evidence | Result | Scope |
|:--|--:|:--|
| **Python detection F1** | **98.68%** | 5 MIT-BIH records; **3,250,000** samples; micro-averaged |
| **Python sensitivity / precision** | **98.82% / 98.55%** | 11,395 reference beats across those records |
| **Integrated RTL F1** | **100%** | **13/13** matched beats on **one 10-second** record-100 segment, ±150 ms tolerance |
| **Integrated RTL mean timing error** | **3.632 ms** | Same short segment, match-aligned |
| **Post-route target / WNS** | **20 MHz / +1.618 ns** | Vivado 2026.2; Artix-7 XC7A35T-1 |
| **Slice LUTs / registers** | **807 / 247** | **3.88% / 0.59%** of target-device capacity |
| **Estimated FPGA on-chip power** | **75 mW** | Vivado vectorless estimate; **LOW CONFIDENCE** |

### Validation details

**Python reference, five records (100, 101, 103, 105, 200):** 11,260 true positives, 166 false positives and 135 false negatives. A sweep of **27** threshold configurations selected minimum **400**, maximum **1200**, multiplier **3**. See [optimized_validation.csv](results/optimized_validation.csv), [optimized_config.py](python/optimized_config.py) and [optimization results](results/threshold_optimization.csv).

**Integrated RTL, one 10-second segment of record 100:** 13 annotated reference beats and 13 detected beats, with **TP = 13, FP = 0, FN = 0** when each detection is matched at most once within ±54 samples (±150 ms). See [integrated_heartbeat_results.csv](results/integrated_heartbeat_results.csv) and [integrated testbench](testbench/tb_cardioedge_integrated.v). The separate [standalone-detector evaluation](results/rtl_accuracy_report.csv) also matches 13/13 beats, but reports **10.470 ms** mean timing error; it is **not** the integrated-pipeline timing result.

**Interpretation:** The **98.68% F1** figure belongs to the **Python detector across five recordings**. The **100% F1** figure belongs **only to one short integrated RTL simulation**, not to a five-record RTL evaluation or clinical accuracy.

### FPGA implementation analysis

Vivado synthesized, placed and routed the **optimized** Verilog design for **XC7A35T-1**, with a **50 ns clock constraint**. The reported **+1.618 ns setup slack** and **0.000 ns TNS** indicate that the analyzed setup paths meet the target. **Input/output interface delays are not constrained** in the saved timing report, so this is not a complete external-interface timing sign-off.

- [Latest timing summary](vivado_reports/timing_summary.rpt)
- [Latest resource utilization](vivado_reports/utilization.rpt)
- [Latest power report](vivado_reports/power.rpt) — **0.075 W**, of which **0.005 W** is estimated dynamic and **0.070 W** static; switching assumptions yield **low confidence**.

**These are modeled FPGA implementation estimates, not on-board measurements, ASIC power numbers, or physical deployment results.**

![Vivado post-route implementation summary with LUT/register utilization and timing margin](docs/implementation_summary.svg)

**Figure 2 — Report-derived utilization and timing summary.** The **+1.618 ns** WNS is from the **optimized** routed design; this visualization is **not** a photo of the application or FPGA board.

![Estimated FPGA power split from the saved Vivado 2026.2 report](docs/estimated_fpga_power.svg)

**Figure 3 — Report-based power visualization**, not a photograph or measured power trace. The saved report marks overall confidence **Low**.


## Evidence gallery

### Recorded ECG waveform
![MIT-BIH record-100 ECG signal, 10 seconds](results/01_real_ecg_signal.png.png)
*Ten seconds of ECG from the dataset used to build the initial RTL stimulus.*

### Filtering experiment
![Clean, noisy and filtered ECG comparison](results/08_filter_performance.png)
*Original waveform, injected-noise example and moving-average filter output.*

### Earlier simulation waveforms
![Earlier Vivado RTL simulation waveform](results/09_integrated_noisy_ecg_simulation.png.png)
*Earlier-stage Vivado simulation capture from the development history; **not** the final optimized RTL timing/accuracy evidence. For final verification use the testbench, CSV and reports above.*

### Alert simulation evidence
![Earlier-stage Vivado alert verification waveform](results/05_alert_verification.png.jpg)
*Vivado alert verification waveform from an **earlier development stage**. The console in this capture reports all its test checks passed. The final optimized implementation evidence is the archived RTL, CSVs and post-route reports.*

### Synthesized netlist illustration
![Vivado schematic capture of the CardioEdge logical hierarchy](results/SCHEMATIC.png)
*Actual Vivado schematic capture retained from development. It is a structural netlist view, not the simplified architecture diagram above; do not interpret cell counts visible here as the final optimized utilization.*

## Code map

| Location | Responsibility |
|:--|:--|
| [`rtl/cardioedge_top.v`](rtl/cardioedge_top.v) | Filter → optimized detector → rate calculator connections |
| [`rtl/ecg_filter.v`](rtl/ecg_filter.v) | Signed 4-point average |
| [`rtl/heartbeat_detector_optimized.v`](rtl/heartbeat_detector_optimized.v) | Baseline, adaptive threshold and beat detection |
| [`rtl/heart_rate_calculator.v`](rtl/heart_rate_calculator.v) | Beat interval, BPM and alert flags |
| [`testbench/`](testbench/) | Standalone and integrated Verilog tests |
| [`python/optimized_detector.py`](python/optimized_detector.py) | Raspberry Pi Python reference and validation |
| [`python/rtl_accuracy_comparison.py`](python/rtl_accuracy_comparison.py) | Standalone RTL beat/annotation matching |
| [`results/`](results/) | Measured outputs, experiments and images |
| [`vivado_reports/`](vivado_reports/) | **Optimized** implementation reports |

Original/experimental detector versions are retained as development history under `rtl/backup/` and `results/`.

## Reproducing the evaluation

**Requirements:** Python 3 with `numpy`, `pandas` and `wfdb`; Icarus Verilog 12 or compatible. Dataset files are intentionally **not** included. Obtain the [MIT-BIH Arrhythmia Database from PhysioNet](https://physionet.org/content/mitdb/) and place record `100` under `dataset/` and records `101`, `103`, `105`, `200` under `dataset/validation/`, including `.dat`, `.hea` and `.atr` files. Dataset usage is subject to PhysioNet's terms and attribution requirements.

```bash
python -m pip install numpy pandas wfdb
python python/ecg_to_mem.py
python python/optimized_detector.py

# Integrated RTL test: run from repo root so $readmemh finds dataset/ecg_samples.mem
iverilog -g2012 -s tb_cardioedge_integrated -o /tmp/cardioedge_tb \
  testbench/tb_cardioedge_integrated.v \
  rtl/cardioedge_top.v rtl/ecg_filter.v \
  rtl/heartbeat_detector_optimized.v rtl/heart_rate_calculator.v
vvp /tmp/cardioedge_tb
```

The simulation writes `results/integrated_heartbeat_results.csv`. To recompute its comparison, align the detected sample indices to the record-100 annotation positions using the ±54-sample one-to-one tolerance noted above. The saved `python/rtl_accuracy_comparison.py` targets **standalone** detector detections and should not be labeled as an integrated-system evaluator without updating its input path.

## Practical advantages and potential applications

- **Hardware-oriented DSP:** Shifts, adds, registers, comparisons and counters create a synthesizable digital signal path.
- **Noise/baseline handling:** Fixed-length averaging and adaptive amplitude tracking make the detector less dependent on a single raw amplitude threshold; robustness still requires larger RTL testing.
- **Reproducible verification:** Annotated ECG records and testbench CSVs make algorithm-versus-RTL comparisons auditable.
- **FPGA-free development:** RTL simulation and device-targeted implementation let students analyze logic and timing without buying a board.
- **Exploratory use cases:** Biomedical DSP coursework, wearable-sensor algorithm prototyping, edge/FPGA co-design demonstrations and RTL-verification training. **Not** a medical monitor.

## Limitations & next experiments

- Validate **optimized integrated RTL across all five records**, including more arrhythmias and noise conditions.
- Add assertions and automated regression tests, and check BPM/alert flags across corner cases.
- Add realistic input/output timing constraints and representative switching-activity data for higher-confidence power analysis.
- Evaluate true sensor input, physical FPGA hardware, latency and energy only if hardware becomes available.

## Conclusion

**CardioEdge demonstrates the full engineering loop:** problem framing → Python reference and optimization → **Verilog RTL** → real-data simulation and annotation matching → Vivado synthesis, placement, routing, timing and utilization analysis → Raspberry Pi execution and reproducible evidence. The project is a **simulation-verified, FPGA-targeted educational prototype**, not an FPGA-board deployment or diagnostic system.

**Created by Anish Kuchipudi** · [Portfolio](https://anish-kuchipudi-portfolio.vercel.app/) · [GitHub](https://github.com/Anish22-vs)

*MIT-BIH Arrhythmia Database: Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng Med Biol Mag. 2001;20(3):45–50.*
