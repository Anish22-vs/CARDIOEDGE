\# CardioEdge

\### FPGA-Targeted ECG Signal Processing and Heartbeat Detection Using Verilog RTL



CardioEdge is a digital hardware design project that processes

electrocardiogram (ECG) signals to detect heartbeats, calculate

heart rate, and generate heart-rate alerts.



The project combines Python-based signal analysis, Verilog RTL

development, functional verification, and FPGA implementation analysis.



\## System Architecture



ECG Dataset

&#x20;   |

&#x20;   v

16-bit ECG Samples

&#x20;   |

&#x20;   v

ECG Noise Reduction Filter

&#x20;   |

&#x20;   v

Adaptive Heartbeat Detector

&#x20;   |

&#x20;   v

Heart Rate Calculator

&#x20;   |

&#x20;   v

BPM Output + Heart Rate Alerts



\## Technologies



\- Verilog HDL

\- Python

\- NumPy

\- WFDB

\- Icarus Verilog

\- AMD Vivado 2026.2

\- Raspberry Pi

\- MIT-BIH Arrhythmia Database



\## RTL Modules



| Module | Function |

|---|---|

| ecg\_filter.v | ECG signal smoothing |

| heartbeat\_detector\_optimized.v | Adaptive heartbeat detection |

| heart\_rate\_calculator.v | BPM calculation and alerts |

| cardioedge\_top.v | Complete system integration |



\## Verification Results



\### Integrated RTL ECG Validation



Dataset: MIT-BIH Arrhythmia Database, Record 100



Evaluation segment: 10 seconds



| Metric | Result |

|---|---|

| Reference heartbeats | 13 |

| Detected heartbeats | 13 |

| True positives | 13 |

| False positives | 0 |

| False negatives | 0 |

| Sensitivity | 100% |

| Precision | 100% |

| F1-score | 100% |

| Mean timing error | 3.632 ms |



These results apply to the evaluated ECG segment and

do not establish performance across the entire dataset.



\## FPGA Implementation Results



Target device: Xilinx Artix-7 XC7A35T



Target clock frequency: 20 MHz



| Metric | Result |

|---|---|

| Slice LUTs | 807 |

| Slice Registers | 247 |

| Worst Setup Slack | +1.618 ns |

| Total Negative Slack | 0 ns |

| Estimated On-Chip Power | 0.075 W |



Timing constraints were met in the Vivado implementation.



Power is a tool-generated estimate with low confidence,

not a physical power measurement.



\## Project Structure



\- rtl/ : Verilog design modules

\- testbench/ : RTL verification testbenches

\- python/ : Signal processing and validation scripts

\- results/ : Experimental results

\- vivado\_reports/ : FPGA implementation reports

\- docs/ : Project documentation



\## Current Development Status



\- ECG dataset processing completed

\- RTL heartbeat detector developed

\- Adaptive thresholding implemented

\- Integrated RTL simulation completed

\- FPGA synthesis completed

\- FPGA implementation completed

\- Timing analysis completed

\- Resource utilization analyzed

\- Power estimation completed



Physical FPGA deployment has not been performed.



\## Future Improvements



\- Validation across additional ECG records

\- Improved robustness to noise and arrhythmias

\- Hardware-in-the-loop verification

\- Physical FPGA deployment

\- Real-time ECG sensor integration



\## Disclaimer



CardioEdge is an educational engineering prototype.



It is not a certified medical device and must not

be used for clinical diagnosis or patient monitoring.

