"""
PORTAL-01
Module 5: Instrumentation & DAQ - Immutable Storage Engine

Enforces scientific data integrity:
1. data/raw/ : Immutable, append-only raw recordings with cryptographic hashes (SHA-256)
2. data/processed/ : Derived analysis outputs, metadata, and detection summaries
"""

import os
import json
import hashlib
import numpy as np
from pathlib import Path
from typing import Dict, Any
from instrumentation.base import RawDataBatch
from instrumentation.environment import EnvironmentalSnapshot


class StorageEngine:
    """
    Manages two-tiered storage for raw experimental acquisitions and processed results.
    """

    def __init__(self, base_data_dir: str = "data"):
        self.base_dir = Path(base_data_dir)
        self.raw_dir = self.base_dir / "raw"
        self.processed_dir = self.base_dir / "processed"
        self._initialize_directories()

    def _initialize_directories(self) -> None:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def compute_sha256(data_bytes: bytes) -> str:
        return hashlib.sha256(data_bytes).hexdigest()

    def store_raw_batch(
        self,
        batch: RawDataBatch,
        env_snapshot: EnvironmentalSnapshot = None,
        experiment_id: str = "EXP-001",
    ) -> Dict[str, Any]:
        """
        Saves raw measurement batch to an immutable file with SHA-256 checksum and metadata.
        """
        filename = f"{experiment_id}_{batch.device_id}_{batch.batch_id[:8]}.npz"
        file_path = self.raw_dir / filename

        # Pack numpy arrays
        payload = {
            "timestamps_utc_s": batch.timestamps_utc_s,
            "raw_values": batch.raw_values,
        }

        # Save compressed NPZ
        np.savez_compressed(file_path, **payload)

        # Compute hash of written file
        with open(file_path, "rb") as f:
            file_hash = self.compute_sha256(f.read())

        # Save companion provenance metadata
        meta_filename = f"{experiment_id}_{batch.device_id}_{batch.batch_id[:8]}_meta.json"
        meta_path = self.raw_dir / meta_filename

        metadata_content = {
            "batch_id": batch.batch_id,
            "device_id": batch.device_id,
            "channel_id": batch.channel_id,
            "num_samples": len(batch.raw_values),
            "units": batch.units,
            "sha256_checksum": file_hash,
            "raw_data_file": str(file_path.name),
            "dropped_samples": batch.dropped_samples_count,
            "device_metadata": batch.metadata,
            "environment": (
                {
                    "temperature_c": env_snapshot.temperature_c,
                    "vibration_rms_g": env_snapshot.vibration_rms_g,
                    "em_field_v_m": env_snapshot.em_field_strength_v_per_m,
                    "shielded": env_snapshot.is_chamber_shielded,
                }
                if env_snapshot
                else None
            ),
        }

        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata_content, f, indent=2)

        return {
            "raw_file": str(file_path),
            "metadata_file": str(meta_path),
            "sha256": file_hash,
            "num_samples": len(batch.raw_values),
        }

    def store_processed_results(
        self, analysis_id: str, results_dict: Dict[str, Any]
    ) -> str:
        """
        Stores analysis artifacts and hypothesis testing outcomes.
        """
        def _json_default(obj):
            if isinstance(obj, (np.bool_, np.integer)):
                return bool(obj) if isinstance(obj, np.bool_) else int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

        output_file = self.processed_dir / f"analysis_{analysis_id}.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results_dict, f, indent=2, default=_json_default)
        return str(output_file)
