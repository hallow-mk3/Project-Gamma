# Contributing to PORTAL-01

Thank you for your interest in contributing to the **PORTAL-01 Open Scientific Research Platform**.

PORTAL-01 is dedicated to rigorous, transparent, and reproducible scientific inquiry into theoretical spacetime geometries, detection algorithms, and experimental calibration standards.

> [!IMPORTANT]
> **Scope of This Project**: PORTAL-01 is a **theoretical research and experimental analysis platform only**. It is not a hardware device or mechanism for generating real spacetime effects. All contributions must be consistent with this scope.

---

## 1. Scientific & Ethical Principles

1. **Falsification-First Standard**: Any new proposed theoretical signature or anomalous effect must be accompanied by an explicit null hypothesis ($H_0$), falsification criteria, and physical baseline controls.
2. **Skepticism Over Speculation**: The framework enforces Bayesian penalties on model complexity (AICc/BIC). Extraordinary claims require surviving rigorous red-team adversarial attacks and independent multi-lab replication before being logged as unresolved.
3. **Safety First**: Physical hardware drivers must adhere to safe low-voltage ($V \le 5.5\text{ V}$, $I \le 500\text{ mA}$) and low-power optical operating regimes.
4. **Open Science**: All experimental parameters submitted via Layer 9 (Replication) must include preregistration metadata (`PREREG-`) and be double-blinded prior to unmasking.

---

## 2. Development Workflow

1. **Fork the Repository**: Create your feature branch:
   ```bash
   git checkout -b feature/your-layer-enhancement
   ```

2. **Implement Unit Tests**: Every new module must have companion unit tests under `tests/`. Coverage for all mathematical formulae, filter operations, and hardware interlocks is mandatory.

3. **Ensure 100% Test Pass Rate** before submitting a PR:
   ```bash
   python -m pytest -p no:cacheprovider
   ```

4. **Code Quality**:
   - Follow **PEP 8** style guidelines with clear type annotations
   - Use descriptive docstrings on all public classes and functions
   - Avoid magic numbers — define physical constants at the module level with unit comments

5. **Submit a Pull Request**: Your PR description must include:
   - **Layer(s) affected** (e.g., Layer 3: Detection Engine)
   - **Theoretical or algorithmic references** (paper DOI or arXiv link if applicable)
   - **Verification logs** (pytest output and sample CLI run)

---

## 3. Architecture Conventions

| Convention | Rule |
|---|---|
| **New Layer Module** | Place under its own package directory (e.g., `mymodule/`), with `__init__.py` |
| **Hardware Drivers** | Must subclass `BaseSensorDevice` from Layer 5 and enforce safety interlocks |
| **Model Discrimination** | New candidate models must implement the `ModelCandidate` interface in Layer 10 |
| **Data Storage** | Raw data must be written to `data/raw/` with SHA-256 provenance via `ProvenanceEngine` |

---

## 4. Contact & Maintainer

- **Lead Maintainer:** Swasthik Shetty
- **Contact:** `swasthik.mk3@gmail.com`
- **Repository:** [https://github.com/hallow-mk3/Project-Gamma](https://github.com/hallow-mk3/Project-Gamma)
