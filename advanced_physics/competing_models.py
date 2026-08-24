"""
PORTAL-01
Module 10: Advanced Physics - Competing Physical Models

Implements competing physical and instrumental candidate models:
1. Model 0: Null Standard Model (Classical flat transit / constant baseline)
2. Model 1: Instrumental Artifact Model (HVAC thermal drift / ADC saturation / EMI)
3. Model 2: Known Conventional Astrophysical Lens (Schwarzschild Point-Source Point-Lens PSPL)
4. Model 3: Hypothetical Traversable Wormhole (Morris-Thorne / Ellis-Bronnikov with throat perturbation)
5. Model 4: Compact Exotic Object (Boson Star / Naked Singularity lensing profile)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, List
import numpy as np


class BaseCandidateModel(ABC):
    """Abstract base class for all competing scientific explanatory models."""

    def __init__(self, model_id: str, name: str, category: str, num_parameters: int):
        self.model_id = model_id
        self.name = name
        self.category = category  # "NULL", "INSTRUMENTAL", "KNOWN_PHYSICS", "HYPOTHETICAL"
        self.num_parameters = num_parameters

    @abstractmethod
    def evaluate(self, time_stamps: np.ndarray, params: Dict[str, float]) -> np.ndarray:
        """Evaluates model waveform given parameter dictionary."""
        pass

    @abstractmethod
    def default_parameters(self) -> Dict[str, float]:
        pass


class NullStandardModel(BaseCandidateModel):
    """Model 0: Standard flat baseline (no anomaly / pure known transit)."""

    def __init__(self):
        super().__init__("MODEL_0_NULL", "Null Standard Model", "NULL", num_parameters=1)

    def default_parameters(self) -> Dict[str, float]:
        return {"baseline": 1.0}

    def evaluate(self, time_stamps: np.ndarray, params: Dict[str, float]) -> np.ndarray:
        b = params.get("baseline", 1.0)
        return np.full_like(time_stamps, b)


class InstrumentalArtifactModel(BaseCandidateModel):
    """Model 1: Instrumental artifact (Thermal polynomial drift + high-Q resonant EMI spike)."""

    def __init__(self):
        super().__init__("MODEL_1_ARTIFACT", "Instrumental / Systematic Artifact", "INSTRUMENTAL", num_parameters=3)

    def default_parameters(self) -> Dict[str, float]:
        return {"baseline": 1.0, "thermal_drift": 0.05, "emi_amplitude": 0.2, "t0": 0.0}

    def evaluate(self, time_stamps: np.ndarray, params: Dict[str, float]) -> np.ndarray:
        b = params.get("baseline", 1.0)
        drift = params.get("thermal_drift", 0.05)
        emi_amp = params.get("emi_amplitude", 0.2)
        t0 = params.get("t0", 0.0)

        # Diurnal polynomial drift + Lorentzian RF burst
        t_norm = (time_stamps - np.min(time_stamps)) / max(np.ptp(time_stamps), 1e-4)
        thermal = drift * (t_norm ** 2 - 0.5 * t_norm)
        emi_burst = emi_amp / (1.0 + ((time_stamps - t0) / 2.0) ** 2)

        return b + thermal + emi_burst


class KnownAstrophysicalLensModel(BaseCandidateModel):
    """Model 2: Standard General Relativistic Schwarzschild Point-Source Point-Lens (PSPL)."""

    def __init__(self):
        super().__init__("MODEL_2_SCHWARZSCHILD", "Known Schwarzschild Gravitational Lens", "KNOWN_PHYSICS", num_parameters=3)

    def default_parameters(self) -> Dict[str, float]:
        return {"baseline": 1.0, "u0": 0.2, "tE": 5.0, "t0": 0.0}

    def evaluate(self, time_stamps: np.ndarray, params: Dict[str, float]) -> np.ndarray:
        b = params.get("baseline", 1.0)
        u0 = max(abs(params.get("u0", 0.2)), 1e-4)
        tE = max(abs(params.get("tE", 5.0)), 1e-4)
        t0 = params.get("t0", 0.0)

        tau = (time_stamps - t0) / tE
        u = np.sqrt(u0 ** 2 + tau ** 2)
        
        # Standard Paczynski (1986) PSPL magnification
        a_pspl = (u ** 2 + 2.0) / (u * np.sqrt(u ** 2 + 4.0))
        return b * a_pspl


class TraversableWormholeModel(BaseCandidateModel):
    """Model 3: Morris-Thorne / Ellis-Bronnikov Traversable Wormhole Geometry."""

    def __init__(self):
        super().__init__("MODEL_3_WORMHOLE", "Hypothetical Traversable Wormhole", "HYPOTHETICAL", num_parameters=4)

    def default_parameters(self) -> Dict[str, float]:
        return {"baseline": 1.0, "u0": 0.2, "tE": 5.0, "t0": 0.0, "throat_r0_scale": 0.5}

    def evaluate(self, time_stamps: np.ndarray, params: Dict[str, float]) -> np.ndarray:
        b = params.get("baseline", 1.0)
        u0 = max(abs(params.get("u0", 0.2)), 1e-4)
        tE = max(abs(params.get("tE", 5.0)), 1e-4)
        t0 = params.get("t0", 0.0)
        r0_scale = params.get("throat_r0_scale", 0.5)

        tau = (time_stamps - t0) / tE
        u = np.sqrt(u0 ** 2 + tau ** 2)
        
        # Standard PSPL core + specific throat caustic / divergent deflection perturbation
        a_pspl = (u ** 2 + 2.0) / (u * np.sqrt(u ** 2 + 4.0))
        throat_perturbation = 0.5 * np.exp(-u) * np.tanh((r0_scale / u) ** 2)

        return b * (a_pspl + throat_perturbation)
