FHSS Studio - Final Academic Project Submission

Project Overview
----------------
This submission contains a real, educational Slow Frequency Hopping Spread Spectrum
simulation using BPSK modulation, AWGN, an optional narrowband jammer, BER analysis,
fixed-frequency comparison, and an interactive Streamlit dashboard.

Main Features
-------------
- Reproducible NumPy PRNG hopping sequence
- Independent transmitter and receiver sequence regeneration
- Three bits per 3 ms slow-hopping interval
- Eight configured carriers: 5, 7, 9, 11, 13, 15, 17, and 19 kHz
- Coherent BPSK demodulation
- AWGN and narrowband-jammer channel models
- Fixed-frequency versus FHSS comparison
- BER versus waveform-SNR analysis
- Visitor and Researcher Streamlit modes
- PNG and CSV export in Researcher Mode

Folder Structure
----------------
FHSS-Project/
  channel.py
  config.py
  pn_generator.py
  receiver.py
  snr_analysis.py
  system_simulation.py
  transmitter.py
  test/

FHSS_Streamlit/FHSS_Project/
  dashboard.py
  performance.py
  theme.py
  widgets.py
  visualizations/performance_plots.py
  tests/
  .streamlit/config.toml

documentation/
  final_report.docx
  README.txt

Dependencies
------------
Use the supplied requirements file:

  python -m pip install -r FHSS_Streamlit\FHSS_Project\requirements.txt

Launch Command
--------------
Run from the submission root:

  python -m streamlit run "FHSS_Streamlit\FHSS_Project\dashboard.py"

Modes
-----
Visitor Mode: simplified controls and performance results.
Researcher Mode: additional parameters, raw behavior, spectrogram, and PNG/CSV exports.

Synchronization Note
--------------------
The transmitter and receiver use the same PN seed and system parameters. The receiver
regenerates its hopping sequence and assumes ideal hop timing. No practical acquisition
or synchronization algorithm is implemented.
