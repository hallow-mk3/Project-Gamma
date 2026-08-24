"""
PORTAL-01
Module 6: Research Orchestration - Candidate Anomaly Tracker

Formally registers, tracks, and catalogs detected deviations and potential anomalies.
Guarantees scientific skepticism: anomalies are categorized as candidate signals
under investigation rather than premature physical discovery claims.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import time
import json
from pathlib import Path


@dataclass
class AnomalyRecord:
    """Formal ledger entry for an observed statistical anomaly."""
    anomaly_id: str
    experiment_id: str
    timestamp_utc: float
    detection_sigma: float
    p_value: float
    effect_size: float
    effect_units: str
    raw_data_hash: str
    status: str  # "UNDER_INVESTIGATION", "EXPLAINED_CONVENTIONAL", "REPRODUCED", "UNRESOLVED_ANOMALY"
    classification: str  # "NOISE_FLUCTUATION", "SYSTEMATIC_ARTIFACT", "UNRESOLVED_CANDIDATE"
    investigation_notes: List[str] = field(default_factory=list)
    replicated_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "anomaly_id": self.anomaly_id,
            "experiment_id": self.experiment_id,
            "timestamp_utc": self.timestamp_utc,
            "detection_sigma": self.detection_sigma,
            "p_value": self.p_value,
            "effect_size": self.effect_size,
            "effect_units": self.effect_units,
            "raw_data_hash": self.raw_data_hash,
            "status": self.status,
            "classification": self.classification,
            "investigation_notes": self.investigation_notes,
            "replicated_count": self.replicated_count,
        }


class AnomalyTracker:
    """
    Maintains the persistent ledger of registered anomalies.
    """

    def __init__(self, ledger_file: str = "data/processed/anomaly_ledger.json"):
        self.ledger_path = Path(ledger_file)
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self._records: Dict[str, AnomalyRecord] = {}
        self._load_ledger()

    def _load_ledger(self) -> None:
        if self.ledger_path.exists():
            with open(self.ledger_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in data.items():
                    self._records[k] = AnomalyRecord(**v)

    def _save_ledger(self) -> None:
        with open(self.ledger_path, "w", encoding="utf-8") as f:
            json.dump({k: v.to_dict() for k, v in self._records.items()}, f, indent=2)

    def register_candidate_anomaly(
        self,
        experiment_id: str,
        detection_sigma: float,
        p_value: float,
        effect_size: float,
        effect_units: str,
        raw_data_hash: str,
        falsification_passed: bool,
        reproducible: bool,
    ) -> AnomalyRecord:
        """
        Registers a new anomaly and applies formal classification logic.
        """
        count = len(self._records) + 1
        anomaly_id = f"ANOM-{count:04d}"

        if not falsification_passed:
            status = "EXPLAINED_CONVENTIONAL"
            classification = "SYSTEMATIC_ARTIFACT"
            notes = ["Failed conventional physics falsification filters (e.g. thermal/EMI correlation)."]
        elif detection_sigma < 5.0:
            status = "UNDER_INVESTIGATION"
            classification = "NOISE_FLUCTUATION"
            notes = ["Below 5-sigma discovery threshold; statistical variation."]
        elif not reproducible:
            status = "UNDER_INVESTIGATION"
            classification = "UNREPRODUCED_EVENT"
            notes = ["Statistical significance met but failed multi-trial consistency test."]
        else:
            status = "UNRESOLVED_ANOMALY"
            classification = "UNRESOLVED_CANDIDATE"
            notes = ["Passed 5-sigma threshold, survived falsification filters, and verified across trials."]

        record = AnomalyRecord(
            anomaly_id=anomaly_id,
            experiment_id=experiment_id,
            timestamp_utc=time.time(),
            detection_sigma=detection_sigma,
            p_value=p_value,
            effect_size=effect_size,
            effect_units=effect_units,
            raw_data_hash=raw_data_hash,
            status=status,
            classification=classification,
            investigation_notes=notes,
            replicated_count=1 if reproducible else 0,
        )

        self._records[anomaly_id] = record
        self._save_ledger()
        return record
