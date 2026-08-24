# PORTAL-01: Autonomous Spacetime & Experimental Research Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-53%2F53%20Passing-success.svg)](tests/)
[![Architecture](https://img.shields.io/badge/Architecture-11%20Layers-purple.svg)](#2-11-layer-full-stack-architecture)

> [!IMPORTANT]
> **Scientific & Engineering Scope Disclaimer:**  
> **PORTAL-01 is an open-source theoretical research, mathematical simulation, experimental data analysis, and hypothesis-testing platform.**  
> It models theoretical spacetime metrics (e.g., Morris–Thorne wormhole geometry, gravitational lensing, and null-geodesic transit), simulates sensor noise streams, executes laboratory data acquisition protocols, and provides Bayesian model discrimination to test whether an observed anomaly is explained by conventional physics, instrumental artifacts, or speculative geometry.  
> **It is NOT a physical device or hardware mechanism for opening portals, warping space, or transmitting matter/signals across dimensions.**

---

## 1. Executive Summary & Overview

**PORTAL-01** bridges abstract General Relativity and theoretical metric physics with rigorous empirical laboratory standards:

```
THEORETICAL SPACETIME (Morris–Thorne Metric)
        ↓
OBSERVABLE SIGNATURES (Gravitational Lensing & Timing Residuals)
        ↓
SYNTHETIC SENSORS & REAL DAQ (Gaussian, Poisson, 1/f Pink Noise & Microcontroller TDCs)
        ↓
OPTIMAL MATCHED FILTER DETECTION (SNR Maximization & Chi-Square Filtering)
        ↓
ADVERSARIAL RED-TEAM VALIDATION (EMI, Thermal, Saturation, Phase Slip Rejection)
        ↓
MULTI-LAB INDEPENDENT REPLICATION (Preregistration, Heterogeneous Sites, Meta-Analysis)
        ↓
BAYESIAN MODEL SELECTION (AICc / BIC Competitive Model Discrimination)
        ↓
AUTONOMOUS SCIENTIFIC CAMPAIGN PLANNING (Information Gain & Parameter Sweeps)
```

---

## 2. 11-Layer Full-Stack Architecture

```
PORTAL-01
v1.0.0 / v1.10.0-core
│
├── Layer 1: Geometry Engine (3D coordinates, PortalFrame, Euclidean shortcuts)
├── Layer 2: Spacetime Engine (Morris-Thorne metric, b(r), flare-out, NEC, geodesics)
├── Layer 3: Detection Engine (Observables, matched filter SNR, chi-square)
├── Layer 4: Experiment Design Engine (Hypothesis H0/H1, calibration, randomized trials)
├── Layer 5: Instrumentation & DAQ Engine (Precision clocks, drift, raw SHA-256 storage)
├── Layer 6: Research Orchestration Engine (DigitalTwin, AnomalyTracker, report generator)
├── Layer 7: Scientific Validation & Red-Team (Null models, blind masking, injection grids)
├── Layer 8: Physical Laboratory Integration (Safety interlocks, serial MCU, benchmark transit)
├── Layer 9: Independent Replication (Preregistration, multi-lab heterogeneity, meta-analysis)
├── Layer 10: Model Discrimination Engine (Competitive AICc/BIC Bayesian model selection)
└── Layer 11: Autonomous Research Engine (Hypothesis generator, KL information gain)
```

| Layer | Engine / Module | Primary Capabilities & Functions |
|---|---|---|
| **Layer 1** | **Geometry Engine** | 3D Euclidean coordinates, orthonormal reference frames (`PortalFrame`), and geometric shortcut reductions. |
| **Layer 2** | **Spacetime Engine** | Morris–Thorne metric line elements $ds^2$, shape functions $b(r)$, flare-out criteria, stress-energy Null Energy Condition (NEC) evaluation, and null-geodesic transit integrals. |
| **Layer 3** | **Detection Engine** | Theoretical observable signatures (microlensing magnification $A(u)$, frequency shifts, timing residuals), realistic noise generators, matched filtering $(d \mid h)$, and $\chi^2$ hypothesis testing. |
| **Layer 4** | **Experiment Design Engine** | Formal hypothesis specifications ($H_0$ vs. $H_1$), zero-point loopback calibration, balanced randomized trial sequences, and false-positive rejection filters. |
| **Layer 5** | **Instrumentation & DAQ** | Hardware abstraction interfaces (`BaseSensorDevice`), precision reference clocks with drift tracking, environmental logging, and immutable `data/raw/` storage with SHA-256 digests. |
| **Layer 6** | **Research Orchestration** | `ExperimentConfig` management, `DigitalTwin` forward simulation, `AnomalyTracker` formal ledger, and automated markdown research report generation. |
| **Layer 7** | **Scientific Validation & Red-Team** | Parametric null models, double-blind trial masking (`BlindAnalysisEngine`), injection-recovery grids, Monte Carlo False-Alarm Probability (FAP) calibration, and automated adversarial attack batteries. |
| **Layer 8** | **Physical Lab Integration** | Laboratory safety interlocks (<5.5V, <500mA), serial microcontroller drivers, signed calibration certificates, and physical known-physics transit benchmarks. |
| **Layer 9** | **Multi-Lab Replication** | Open-science preregistration seals (`PREREG-`), heterogeneous site profiles (Lab A vs. Lab B), cross-lab normalizers, and inverse-variance meta-analysis (Cochran $Q$ & $I^2$). |
| **Layer 10** | **Model Discrimination Engine** | Multi-model competitive inference (Null, Instrumental Artifact, Known Schwarzschild Lens, Hypothetical Wormhole) with AICc/BIC Bayesian evidence and posterior weights $w_i$. |
| **Layer 11** | **Autonomous Research Engine** | Multi-dimensional parameter space sweeps, Kullback-Leibler information gain optimization, and persistent campaign memory (`ResearchMemory`). |

---

## 3. Installation & Setup

### Prerequisites
- **Python:** 3.10 or higher
- **Git**

### Installation Steps
```bash
# Clone the repository
git clone https://github.com/hallow-mk3/Project-Gamma.git
cd Project-Gamma

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies (NumPy, SciPy, Matplotlib, PyYAML, Pytest)
pip install -r requirements.txt
```

---

## 4. CLI Execution & Examples

PORTAL-01 provides a rich, single-entrypoint CLI through `main.py`:

```bash
# 1. Run standard digital-twin baseline experiment (Null control)
python main.py --experiment EXP-001 --mode digital-twin --no-plot

# 2. Run with injected candidate anomaly and evaluate pipeline detection
python main.py --experiment EXP-001 --mode digital-twin --inject-anomaly --no-plot

# 3. Run full adversarial red-team attack battery & Monte Carlo FAP calibration (200 iterations)
python main.py --experiment EXP-001 --mode digital-twin --red-team --monte-carlo 200 --no-plot

# 4. Execute physical laboratory hardware benchmark (Layer 8)
python main.py --experiment REAL-EXP-001 --mode hardware-live --no-plot

# 5. Execute independent multi-lab replication and meta-analysis (Layer 9)
python main.py --experiment REAL-EXP-001 --mode replication-sim --no-plot

# 6. Execute autonomous campaign planner & information gain sweep (Layer 11)
python main.py --experiment EXP-001 --mode autonomous --no-plot
```

---

## 5. Sample Output: Multi-Model Competitive Discrimination

```
======================================================================
                      RESEARCH REPORT SUMMARY
======================================================================
Hypothesis:               EXP-001-TIMING - High-Precision Dual-Clock Timing Correlation Experiment
Digital Twin Agreement:   CONVERGED (MAE: 0.0412, Pred SNR: 556.89, Obs SNR: 501.03)
Detection Significance:   0.00 Sigma (p-value: 1.0000e+00)
Detection Verdict:        NO SIGNIFICANT DETECTION (Consistent with noise)

[LAYER 10: MODEL DISCRIMINATION & SELECTION]
  Best Supported Model:   Null Standard Model (NULL)
  Delta BIC vs Null:      +0.0
  Model Selection Verdict:NO EXTRAORDINARY MODEL FAVORED (Consistent with Null Standard Model)
  Model Evidence Ranking:
    • Null Standard Model                    BIC:    296.8 | Akaike Weight:  73.6%
    • Instrumental / Systematic Artifact     BIC:    307.9 | Akaike Weight:  11.5%
    • Known Schwarzschild Gravitational Lens BIC:    308.1 | Akaike Weight:  10.0%
    • Hypothetical Traversable Wormhole      BIC:    313.2 | Akaike Weight:   4.9%

Falsification Filter:     EXPLAINED_BY_CONVENTIONAL_PHYSICS
Reproducibility Status:   TIER_1_CONFIRMED (Reduced Chi^2: 1.73)
```

---

## 6. Verification & Automated Test Suite

PORTAL-01 includes 53 comprehensive unit tests verifying every mathematical formula, detector filter, hardware interlock, meta-analysis calculation, and model selection routine:

```bash
python -m pytest -p no:cacheprovider
```

```
============================= test session starts =============================
tests/test_advanced_physics.py ....                                      [  7%]
tests/test_autonomy.py ....                                              [ 15%]
tests/test_detection.py .....                                            [ 24%]
tests/test_experiment.py ......                                          [ 35%]
tests/test_instrumentation.py ......                                     [ 47%]
tests/test_lab.py .....                                                  [ 56%]
tests/test_orchestration.py .....                                        [ 66%]
tests/test_replication.py .....                                          [ 75%]
tests/test_spacetime.py .......                                          [ 88%]
tests/test_validation.py ......                                          [100%]

============================= 53 passed in 0.45s ==============================
```

---

## 7. Project Roadmap

- [x] **v1.0.0 / v1.10.0-core**: Full 10-layer scientific pipeline with physical benchmarks, replication framework, and competitive AICc/BIC model discrimination.
- [x] **v1.11.0**: Layer 11 Autonomous Research Engine with KL divergence information gain and automated parameter search.
- [ ] **v1.20.0**: Distributed multi-node sensor mesh networking for synchronized distributed clock arrays.
- [ ] **v2.0.0**: Real-time FPGA-accelerated matched filter streaming engine.

---

## 8. Contributing & Code of Conduct

Contributions adhering to strict falsification standards and open science principles are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our testing requirements, ethical standards, and PR submission process.

---

## 9. Contact & Maintainer

- **Author / Lead Maintainer:** Swasthik Shetty
- **Email:** `swasthik.mk3@gmail.com`
- **GitHub Repository:** [https://github.com/hallow-mk3/Project-Gamma](https://github.com/hallow-mk3/Project-Gamma)
- **License:** [MIT License](LICENSE)
