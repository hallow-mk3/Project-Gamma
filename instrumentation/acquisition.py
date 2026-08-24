"""
PORTAL-01
Module 5: Instrumentation & DAQ - Continuous Acquisition Pipeline

Coordinates:
- Buffered sampling from registered hardware devices
- Synchronous timestamp capture
- Environmental logging
- Automatic storage ingestion to data/raw/
"""

from typing import Dict, Any, Optional
import numpy as np
from instrumentation.base import BaseSensorDevice, RawDataBatch
from instrumentation.environment import EnvironmentalMonitor, EnvironmentalSnapshot
from instrumentation.storage import StorageEngine


class AcquisitionPipeline:
    """
    Manages continuous and triggered data acquisition sessions.
    """

    def __init__(self, storage_engine: Optional[StorageEngine] = None):
        self.storage = storage_engine if storage_engine is not None else StorageEngine()
        self.env_monitor = EnvironmentalMonitor()

    def run_acquisition_session(
        self,
        device: BaseSensorDevice,
        num_samples: int,
        sample_rate_hz: float = 1000.0,
        shielded: bool = True,
        experiment_id: str = "EXP-001",
        synthetic_signal: Optional[np.ndarray] = None,
    ) -> Dict[str, Any]:
        """
        Executes a complete acquisition cycle:
        1. Connects & configures device
        2. Acquires calibrated batch
        3. Captures environmental snapshot
        4. Saves to immutable raw storage with SHA-256 verification
        """
        if not device.is_connected():
            device.connect()

        device.configure(sample_rate_hz=sample_rate_hz, trigger_mode="CONTINUOUS")

        # Acquire batch
        batch: RawDataBatch = device.acquire_batch(
            num_samples=num_samples,
            synthetic_signal_input=synthetic_signal,
        )

        # Environmental conditions
        current_time = batch.timestamps_utc_s[0] if len(batch.timestamps_utc_s) > 0 else 0.0
        env_snap = self.env_monitor.capture_snapshot(current_time_s=current_time, shielded=shielded)

        # Commit to raw storage
        storage_record = self.storage.store_raw_batch(
            batch=batch,
            env_snapshot=env_snap,
            experiment_id=experiment_id,
        )

        return {
            "batch": batch,
            "environment": env_snap,
            "storage_record": storage_record,
        }
