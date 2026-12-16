# Slow Frequency Hopping Spread Spectrum (FHSS) Communication System

A Python-based simulation and performance evaluation of a **Slow Frequency Hopping Spread Spectrum (FHSS)** digital communication system using **Binary Phase Shift Keying (BPSK)** modulation.

The project investigates the behavior of an FHSS communication link under Additive White Gaussian Noise (AWGN) and narrowband interference, evaluates its Bit Error Rate (BER), and compares its performance with conventional fixed-frequency transmission.

---

## 1. Project Overview

Frequency Hopping Spread Spectrum (FHSS) is a spread-spectrum technique in which the carrier frequency changes according to a pseudo-random hopping sequence shared between the transmitter and receiver.

This project implements a Slow Frequency Hopping system in which multiple information bits are transmitted during each hopping interval.

The simulated communication chain consists of:

1. **Transmitter:** Binary data generation, PN-based hopping sequence generation, frequency selection, and BPSK modulation.
2. **Wireless Channel:** AWGN noise and optional narrowband jamming interference.
3. **Receiver:** Frequency de-hopping, BPSK demodulation, and binary data recovery.
4. **Performance Evaluation:** BER calculation and comparison under different SNR, interference, and hopping-frequency conditions.
5. **Interactive Dashboard:** Streamlit-based visualization of simulation parameters, communication performance, and results.

## 2. Project Objectives

- Understand and simulate the principles of Slow Frequency Hopping Spread Spectrum.
- Generate a reproducible pseudo-random frequency hopping sequence.
- Implement BPSK modulation and demodulation.
- Model an AWGN communication channel.
- Investigate the impact of narrowband jamming interference.
- Evaluate BER under different channel conditions.
- Compare FHSS with fixed-frequency transmission.
- Study the effect of the number of hopping frequencies on interference resistance.
- Visualize the system behavior through an interactive dashboard.

## 3. System Architecture

The system follows this end-to-end communication flow:

```text
       Binary Information Data
                 |
                 v
       PN Sequence Generation
                 |
                 v
       Frequency Hopping Selection
                 |
                 v
          BPSK Transmitter
                 |
                 v
       Transmitted FHSS Signal
                 |
                 v
       Wireless Communication Channel
          AWGN + Narrowband Jammer
                 |
                 v
           FHSS Receiver
                 |
                 v
       Frequency De-hopping
                 |
                 v
          BPSK Demodulation
                 |
                 v
        Recovered Binary Data
                 |
                 v
        BER Performance Evaluation
```

## 4. Simulation Configuration

The simulation is configurable through the system configuration module.

The main configured parameters include:

- Modulation scheme: BPSK.
- Hopping technique: Slow FHSS.
- Number of carrier frequencies: Up to 8.
- Carrier frequencies: 5, 7, 9, 11, 13, 15, 17, and 19 kHz.
- Sampling frequency: 100 kHz.
- Bit rate: 1000 bits/s.
- Bits per hopping interval: 3.
- Default number of transmitted bits: 10,000.
- AWGN channel with configurable SNR.
- Optional narrowband jammer with configurable frequency and power.
- Reproducible PN sequence generation using a shared seed.

The exact simulation values can be adjusted through the configuration and dashboard controls.

## 5. Performance Evaluation

The project evaluates communication performance using Bit Error Rate:

BER = Number of Erroneous Bits / Total Number of Transmitted Bits

The implemented experiments investigate:

- BER versus SNR.
- Fixed-frequency versus FHSS transmission.
- The effect of narrowband jammer interference.
- The impact of increasing the number of hopping frequencies.

Simulation results are available in the `results/` directory and are visualized through the Streamlit dashboard.

## 6. Interactive Dashboard

The project includes an interactive dashboard developed using Streamlit.

It provides two user modes:

- **Visitor Mode:** A simplified interface for exploring the simulation and its main performance results.
- **Researcher Mode:** Extended simulation controls, detailed visualizations, spectrogram analysis, and PNG/CSV result downloads.

The dashboard uses the actual simulation modules rather than independent mock communication results.

## 7. Repository Structure

```text
FHSS_Project/
│
├── FHSS-Project/
│   ├── config.py
│   ├── pn_generator.py
│   ├── transmitter.py
│   ├── channel.py
│   ├── receiver.py
│   ├── snr_analysis.py
│   ├── diagnostic_analysis.py
│   ├── system_simulation.py
│   └── test/
│
├── FHSS_Streamlit/
│   └── FHSS_Project/
│       ├── dashboard.py
│       ├── home.py
│       ├── performance.py
│       ├── theme.py
│       ├── widgets.py
│       ├── visualizations/
│       ├── tests/
│       ├── requirements.txt
│       └── .streamlit/
│
├── documentation/
│   └── final_submission/
│       ├── final_report.docx
│       ├── final_report.pdf
│       ├── README.txt
│       └── assets/
│
├── results/
│   └── fhss_ber_vs_snr.csv
│
├── README.md
├── requirements.txt
├── .gitignore
├── fig2_first_nine_bits.csv
├── fig2_first_nine_bits.png
├── fig3_receiver_decision_distribution.csv
├── fig3_receiver_decision_distribution.png
└── .gitattributes
```

## 8. Installation and Execution

### Prerequisites

- Python 3.10 or later.
- pip.
- Git.

### Install Dependencies

From the repository root:

```bash
python -m pip install -r requirements.txt
```

### Run the Interactive Dashboard

From the repository root:

```bash
python -m streamlit run FHSS_Streamlit/FHSS_Project/dashboard.py
```

### Run the Core Simulation Tests

```powershell
cd FHSS-Project
python -m pytest test -q
```

### Run the Dashboard Tests

From the repository root:

```powershell
python -m pytest FHSS_Streamlit/FHSS_Project/tests -q
```

## 9. Technical Assumptions and Limitations

- The PN hopping sequence is generated using a seeded pseudo-random number generator to ensure reproducibility; it is not implemented using an LFSR.
- The receiver regenerates the hopping sequence using the shared configuration and seed.
- Perfect timing synchronization is assumed; a separate synchronization acquisition algorithm is not implemented.
- The channel model includes AWGN and narrowband interference.
- Multipath fading and other propagation effects are outside the scope of this simulation.
- SNR represents waveform SNR, not Eb/N0.
- A measured BER of zero in a finite simulation means that no bit errors were observed in that run; it does not imply that the theoretical BER is exactly zero.
- The simulation demonstrates the effect of frequency hopping against the modeled narrowband jammer and should not be interpreted as a guarantee against all interference conditions.

## 10. Documentation

The final academic report is available in:

`documentation/final_submission/`

It includes the system description, methodology, simulation results, performance analysis, and supporting figures.

## 11. Academic Project

**Course:** Mobile Communication I
**Program:** Communications Engineering
**University:** Benha National University
**Academic Year:** 2026/2027

**Project Title:** Design and Performance Evaluation of a Slow Frequency Hopping Spread Spectrum (FHSS) Communication System.

---

For further technical details, simulation methodology, and experimental results, please refer to the final project report in the documentation directory.
