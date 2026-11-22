# 📡 Slow Frequency Hopping Spread Spectrum (SFHSS) Simulation

A Python-based simulation of a **Slow Frequency Hopping Spread Spectrum (SFHSS)** digital communication system using **Binary Phase Shift Keying (BPSK)** modulation.

The project aims to simulate a complete digital communication chain, investigate the impact of noise and narrowband interference, and evaluate system performance using Bit Error Rate (BER).

---

## 📌 Project Overview

Frequency Hopping Spread Spectrum (FHSS) is a spread-spectrum technique in which the carrier frequency changes periodically according to a predefined pseudo-random hopping sequence shared between the transmitter and receiver.

This project focuses on **Slow Frequency Hopping (SFHSS)**, where multiple data bits are transmitted during each frequency-hopping interval.

The simulation models a complete communication system consisting of:

- **Transmitter:** Random bit generation, PN sequence generation, frequency hopping, and BPSK modulation.
- **Communication Channel:** AWGN noise and optional narrowband interference.
- **Receiver:** Frequency de-hopping, BPSK demodulation, and bit recovery.
- **Performance Analysis:** BER calculation, SNR analysis, and comparison with fixed-frequency transmission.
- **Dashboard:** Interactive visualization using Streamlit.

## 🎯 Project Objectives

- Implement a Slow Frequency Hopping Spread Spectrum system using Python.
- Generate pseudo-random frequency hopping sequences.
- Implement BPSK modulation and demodulation.
- Simulate an AWGN communication channel.
- Investigate the effect of narrowband interference on communication performance.
- Implement synchronized frequency de-hopping at the receiver.
- Calculate and analyze Bit Error Rate (BER).
- Compare FHSS and conventional fixed-frequency transmission.
- Visualize simulation results through an interactive Streamlit dashboard.

## 🏗️ System Architecture

The proposed system follows this communication flow:

```text
                SIMULATION CONFIGURATION
                       config.py
                           |
                           v
                  +------------------+
                  |   TRANSMITTER    |
                  |------------------|
                  | Random Bit Gen.  |
                  | PN Sequence Gen. |
                  | Frequency Hopping|
                  | BPSK Modulation  |
                  +------------------+
                           |
                           v
                  +------------------+
                  | COMMUNICATION    |
                  | CHANNEL          |
                  |------------------|
                  | AWGN Noise       |
                  | Narrowband       |
                  | Interference     |
                  +------------------+
                           |
                           v
                  +------------------+
                  |    RECEIVER      |
                  |------------------|
                  | Frequency        |
                  | De-hopping       |
                  | BPSK Demodulation|
                  | Bit Recovery     |
                  +------------------+
                           |
                           v
                  +------------------+
                  | PERFORMANCE      |
                  | ANALYSIS         |
                  |------------------|
                  | BER Calculation  |
                  | SNR Analysis     |
                  | System Comparison|
                  +------------------+
                           |
                           v
                  +------------------+
                  | STREAMLIT        |
                  | DASHBOARD        |
                  +------------------+
```

## ⚙️ Initial Simulation Parameters

| Parameter | Value |
|---|---:|
| Modulation Scheme | BPSK |
| Hopping Technique | Slow Frequency Hopping |
| Number of Bits | 10,000 |
| Number of Hopping Frequencies | 8 |
| Bits per Hop | 3 |
| Bit Rate | 1 kbps |
| Sampling Frequency | 100 kHz |
| Initial SNR | 10 dB |
| PN Generator Seed | 42 |
| Jammer | Optional Narrowband Interference |

**Available Carrier Frequencies:**

```python
carrier_frequencies = (
    5000, 7000, 9000, 11000,
    13000, 15000, 17000, 19000
)
```

These are initial development parameters and may be adjusted during testing and performance evaluation.

## 🧩 Project Structure

```text
FHSS_Project/
│
├── config.py              # Centralized simulation configuration
│
├── pn_generator.py        # Pseudo-random sequence generation
├── transmitter.py         # FHSS transmitter implementation
├── channel.py             # AWGN and interference models
├── receiver.py            # De-hopping and BPSK demodulation
│
├── performance.py         # BER and performance analysis
├── simulation.py          # Main simulation integration
├── dashboard.py           # Streamlit dashboard
│
├── requirements.txt       # Project dependencies
│
├── documentation/         # Technical documentation and report
│
└── README.md
```

## 🛠️ Technologies & Libraries

- **Python** – Main programming language.
- **NumPy** – Numerical computations and signal processing arrays.
- **SciPy** – Scientific computing and signal processing utilities.
- **Matplotlib** – Signal and performance visualization.
- **Pandas** – Data handling and analysis.
- **Streamlit** – Interactive simulation dashboard.

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/rahmah-eng/FHSS_Project.git

cd FHSS_Project
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Simulation

Once the simulation modules are integrated:

```bash
python simulation.py
```

### 5. Launch the Dashboard

```bash
streamlit run dashboard.py
```

## 📊 Performance Evaluation

The system performance will be evaluated through the following experiments:

1. FHSS transmission under AWGN only.
2. FHSS transmission under AWGN and narrowband interference.
3. Fixed-frequency transmission under AWGN.
4. Fixed-frequency transmission under AWGN and narrowband interference.
5. BER performance under different SNR values.
6. Comparison between fixed-frequency and FHSS communication systems.

**Key Performance Metric:**

Bit Error Rate (BER):

$$
BER = \frac{N_{\text{errors}}}{N_{\text{total bits}}}
$$

The results will be used to investigate the effectiveness of frequency hopping in mitigating narrowband interference.

## 👥 Team & Responsibilities

The project is developed by a team of four students.

| Member | Responsibility |
|---|---|
| Rahma Abdelaziz Omar | System Architecture, Configuration & Integration |
| Malak Ahmed Abo Elsoud | PN Generator & FHSS Transmitter |
| Mariam Ayman Katkat | Communication Channel & FHSS Receiver |
| Mai Gamal Abd El Maged | BER Analysis, Performance Evaluation & Dashboard |

## 📚 Documentation

Project documentation, theoretical background, implementation details, simulation results, and final report will be maintained in the `documentation/` directory.

## 📌 Project Status

**Currently under development.**

The implementation, integration, testing, and performance evaluation stages are being carried out progressively.

---

**Course Project – Mobile Communications**

**Topic:** Slow Frequency Hopping Spread Spectrum (SFHSS)

**Programming Language:** Python

**Repository:** [FHSS_Project](https://github.com/rahmah-eng/FHSS_Project)
