"""
Unit tests for PORTAL-01 Instrumentation and DAQ Engine (Layer 5).
"""

import os
import shutil
import numpy as np
import pytest
from instrumentation.base import RawDataBatch
from instrumentation.clock import PrecisionClock
from instrumentation.environment import EnvironmentalMonitor
from instrumentation.emulator import EmulatedPhotometerDevice
from instrumentation.storage import StorageEngine
from instrumentation.hardware_registry import HardwareRegistry
from instrumentation.acquisition import AcquisitionPipeline


@pytest.fixture
def temp_storage(tmp_path):
    storage = StorageEngine(base_data_dir=str(tmp_path / "test_data"))
    return storage


def test_precision_clock_timestamps():
    clock = PrecisionClock(resolution_ns=0.01, seed=42)
    timestamps, uncertainties = clock.generate_timestamps(num_samples=100, sample_rate_hz=1000.0)
    assert len(timestamps) == 100
    assert len(uncertainties) == 100
    assert np.all(np.diff(timestamps) > 0)


def test_environmental_monitor():
    env = EnvironmentalMonitor(nominal_temp_c=22.0)
    snap = env.capture_snapshot(current_time_s=100.0, shielded=True)
    assert abs(snap.temperature_c - 22.0) < 0.1
    assert snap.is_chamber_shielded is True
    assert snap.em_field_strength_v_per_m < 0.01


def test_emulated_photometer_device():
    dev = EmulatedPhotometerDevice(device_id="TEST-PH-01")
    assert dev.connect() is True
    assert dev.is_connected() is True
    
    batch = dev.acquire_batch(num_samples=50)
    assert batch.device_id == "TEST-PH-01"
    assert len(batch.raw_values) == 50
    dev.disconnect()
    assert dev.is_connected() is False


def test_storage_engine_immutable_raw(temp_storage):
    timestamps = np.linspace(0, 1, 100)
    raw_vals = np.random.normal(1.0, 0.05, size=100)
    batch = RawDataBatch(
        batch_id="BATCH-001",
        device_id="DEV-A",
        channel_id=1,
        timestamps_utc_s=timestamps,
        raw_values=raw_vals,
        units="V",
    )
    
    res = temp_storage.store_raw_batch(batch, experiment_id="EXP-TEST")
    assert os.path.exists(res["raw_file"])
    assert os.path.exists(res["metadata_file"])
    assert len(res["sha256"]) == 64


def test_hardware_registry():
    registry = HardwareRegistry()
    dev = EmulatedPhotometerDevice(device_id="REG-DEV-01")
    registry.register_device(dev)
    
    retrieved = registry.get_device("REG-DEV-01")
    assert retrieved is not None
    assert len(registry.list_devices()) == 1


def test_acquisition_pipeline(temp_storage):
    pipeline = AcquisitionPipeline(storage_engine=temp_storage)
    dev = EmulatedPhotometerDevice(device_id="DAQ-DEV-01")
    
    acq_result = pipeline.run_acquisition_session(
        device=dev,
        num_samples=200,
        sample_rate_hz=1000.0,
        shielded=True,
        experiment_id="EXP-DAQ-TEST",
    )
    assert acq_result["batch"] is not None
    assert acq_result["environment"].is_chamber_shielded is True
    assert "sha256" in acq_result["storage_record"]
