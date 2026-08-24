# PORTAL-01 Research Platform: Version Release Notes

## Version: v1.10.0-core (Baseline Freeze)
**Date:** 2026-08-24  
**Status:** Certified Stable Research Baseline (49/49 Unit Tests Passing)  
**Software ID:** `PORTAL-01-v1.10.0-core`

---

## 1. Architectural Summary

PORTAL-01 v1.10.0-core establishes a 10-layer scientific research, simulation, measurement, and model discrimination pipeline:

```
PORTAL-01 (v1.10.0-core)
│
├── Layer 1: Geometry Engine
│   └── 3D coordinates, portal reference frames, coordinate transformations, and Euclidean shortcuts
│
├── Layer 2: Spacetime Engine
│   └── Morris-Thorne metric components, shape functions b(r), flare-out criteria, NEC/stress-energy, null geodesics
│
├── Layer 3: Detection Engine
│   └── Theoretical signatures (lensing, redshift, timing), noise generators, matched filtering, chi-square statistics
│
├── Layer 4: Experiment Design Engine
│   └── Formal hypotheses, instrument models, calibration, randomized controls, falsification filters, multi-trial reproducibility
│
├── Layer 5: Instrumentation & DAQ Engine
│   └── Base hardware interfaces, precision clocks & drift tracking, environmental logging, hardware emulators, immutable raw storage
│
├── Layer 6: Research Orchestration Engine
│   └── ExperimentConfig profiles, DigitalTwin forward simulations, AnomalyTracker ledger, SHA-256 ProvenanceEngine, ResearchReportGenerator
│
├── Layer 7: Scientific Validation & Red-Team Engine
│   └── Null models, blind trial masking, injection-recovery grids, hardware systematics, Monte Carlo FAP calibration, red-team attack battery
│
├── Layer 8: Physical Laboratory Integration
│   └── Safety limits (<5.5V, <500mA), serial microcontroller drivers, calibration certificates, physical pulse generators
│
├── Layer 9: Independent Replication & Multi-Lab Validation
│   └── Preregistration seals, heterogeneous site profiles (Lab A vs. Lab B), cross-lab normalizers, inverse-variance meta-analysis
│
└── Layer 10: Advanced Physics & Model Discrimination Engine
    └── Parameter inference, Bayesian evidence (AIC/AICc/BIC), model posterior weights, and formal competitive model selection
```

---

## 2. Core Scientific Integrity Guarantees

1. **Adversarial Falsification**: Every detected signal is systematically tested against thermal drift, RF/EMI bursts, ADC saturation, and baseline nulls before classification.
2. **Bayesian Model Discrimination**: Uses AICc and BIC to quantitatively penalize complex models. If an instrumental artifact or classical null explains the observations, the hypothetical geometry explanation is rejected.
3. **Preregistration & Double Blinding**: Cryptographically seals study parameters (`PREREG-`) and masks trial orders to prevent confirmation bias.
4. **Multi-Lab Heterogeneity**: Evaluates inter-site consistency with Cochran's $Q$ and $I^2$ metrics across heterogeneous hardware.
5. **Immutable Raw Provenance**: Raw data batches are recorded with SHA-256 digests and physical laboratory environment snapshots.

---

## 3. Test Suite Verification

- **Total Test Modules:** 8
- **Total Test Cases:** 49
- **Passing Status:** 49 / 49 (100% Pass)
- **Command:** `python -m pytest -p no:cacheprovider`

---

## 4. Next Milestone Roadmap: Layer 11 (Autonomous Research Engine)
- `autonomy/hypothesis_generator.py`: Automated parameter space exploration
- `autonomy/information_gain.py`: Optimal experimental design maximizing Kullback-Leibler (KL) divergence between competing models
- `autonomy/campaign_planner.py`: Automated experimental execution based on instrument sensitivity horizons
