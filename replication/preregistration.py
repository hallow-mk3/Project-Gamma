"""
PORTAL-01
Module 9: Replication & Multi-Lab - Protocol Packaging & Preregistration

Enforces open-science preregistration and standardized experiment packages:
1. Freezes immutable experiment definitions (hypotheses, decision rules, sample counts)
2. Generates cryptographic SHA-256 preregistration signatures prior to data acquisition
3. Exports self-contained portable replication protocol packages
"""

import time
import json
import hashlib
from dataclasses import dataclass, field
from typing import Dict, Any, List
from pathlib import Path


@dataclass
class PreregistrationRecord:
    """Cryptographically sealed pre-study registration record."""
    preregistration_id: str
    study_title: str
    target_experiment_id: str
    primary_hypothesis_h1: str
    null_hypothesis_h0: str
    discovery_threshold_sigma: float
    planned_sample_size: int
    analysis_code_hash: str
    timestamp_utc: float
    seal_hash_sha256: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "preregistration_id": self.preregistration_id,
            "study_title": self.study_title,
            "target_experiment_id": self.target_experiment_id,
            "primary_hypothesis_h1": self.primary_hypothesis_h1,
            "null_hypothesis_h0": self.null_hypothesis_h0,
            "discovery_threshold_sigma": self.discovery_threshold_sigma,
            "planned_sample_size": self.planned_sample_size,
            "analysis_code_hash": self.analysis_code_hash,
            "timestamp_utc": self.timestamp_utc,
            "seal_hash_sha256": self.seal_hash_sha256,
        }


class PreregistrationEngine:
    """
    Manages preregistration sealing and verification before unblinded analysis.
    """

    @staticmethod
    def seal_preregistration(
        study_title: str,
        target_experiment_id: str,
        hypothesis_h1: str,
        null_h0: str,
        threshold_sigma: float = 5.0,
        sample_size: int = 500,
        analysis_code_hash: str = "v1.9.0-core-clean",
    ) -> PreregistrationRecord:
        now = time.time()
        reg_id = f"PREREG-{target_experiment_id}-{hashlib.sha256(str(now).encode('utf-8')).hexdigest()[:8].upper()}"
        
        payload = f"{reg_id}:{target_experiment_id}:{hypothesis_h1}:{null_h0}:{threshold_sigma}:{sample_size}:{now}"
        seal_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        return PreregistrationRecord(
            preregistration_id=reg_id,
            study_title=study_title,
            target_experiment_id=target_experiment_id,
            primary_hypothesis_h1=hypothesis_h1,
            null_hypothesis_h0=null_h0,
            discovery_threshold_sigma=threshold_sigma,
            planned_sample_size=sample_size,
            analysis_code_hash=analysis_code_hash,
            timestamp_utc=now,
            seal_hash_sha256=seal_hash,
        )


@dataclass
class ReplicationProtocolPackage:
    """Portable specification bundle for multi-site replication."""
    protocol_id: str
    preregistration: PreregistrationRecord
    hardware_requirements: Dict[str, Any]
    calibration_requirements: Dict[str, Any]
    control_rules: List[str]
    analysis_specification: Dict[str, Any]

    def export_json(self, output_path: str | Path) -> None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "protocol_id": self.protocol_id,
            "preregistration": self.preregistration.to_dict(),
            "hardware_requirements": self.hardware_requirements,
            "calibration_requirements": self.calibration_requirements,
            "control_rules": self.control_rules,
            "analysis_specification": self.analysis_specification,
        }
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
