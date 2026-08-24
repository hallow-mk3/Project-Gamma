"""
PORTAL-01
Module 6: Research Orchestration - Configuration Engine

Manages structured experiment configurations, execution modes, parameter validation,
and persistent YAML/JSON experiment definition profiles.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import json
from pathlib import Path


@dataclass
class ExperimentConfig:
    """Configuration parameters defining a complete experimental run."""
    experiment_id: str = "EXP-001"
    name: str = "Precision Timing & Microlensing Campaign"
    mode: str = "digital-twin"  # "digital-twin", "emulated-live", "hardware-live"
    num_trials: int = 16
    samples_per_trial: int = 500
    sample_rate_hz: float = 100.0
    discovery_threshold_sigma: float = 5.0
    falsification_sigma: float = 3.0
    reproducibility_target_sigma: float = 2.0
    inject_synthetic_anomaly: bool = False
    synthetic_anomaly_amplitude: float = 0.0
    random_seed: int = 2026
    parameters: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "name": self.name,
            "mode": self.mode,
            "num_trials": self.num_trials,
            "samples_per_trial": self.samples_per_trial,
            "sample_rate_hz": self.sample_rate_hz,
            "discovery_threshold_sigma": self.discovery_threshold_sigma,
            "falsification_sigma": self.falsification_sigma,
            "reproducibility_target_sigma": self.reproducibility_target_sigma,
            "inject_synthetic_anomaly": self.inject_synthetic_anomaly,
            "synthetic_anomaly_amplitude": self.synthetic_anomaly_amplitude,
            "random_seed": self.random_seed,
            "parameters": self.parameters,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExperimentConfig":
        return cls(**data)

    def save_json(self, file_path: str | Path) -> None:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_json(cls, file_path: str | Path) -> "ExperimentConfig":
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data)
