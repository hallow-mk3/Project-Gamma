"""
PORTAL-01
Module 9: Replication & Multi-Lab - Cross-Lab Compatibility & Calibration Normalization

Normalizes measurements from heterogeneous hardware architectures, varying ADC bit widths,
and differing zero-point cable latencies across independent facilities.
"""

from typing import Dict, Any, Tuple
import numpy as np
from replication.site_profile import LaboratorySiteProfile
from lab.calibration.procedures import CalibrationCertificate


class CrossLabNormalizer:
    """
    Harmonizes measurements across sites with differing instrumental baselines.
    """

    @staticmethod
    def normalize_measurement_stream(
        raw_values: np.ndarray,
        site_profile: LaboratorySiteProfile,
        calibration_cert: CalibrationCertificate,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Subtracts site-specific zero-offset, scales by gain, and computes propagated uncertainty.
        Returns: (normalized_values_ns, uncertainty_per_sample_ns)
        """
        # Convert offset ps -> ns
        zero_offset_ns = calibration_cert.zero_offset_ps * 1e-3
        gain = calibration_cert.scale_factor_gain

        normalized_ns = (raw_values - zero_offset_ns) * gain
        
        # Propagated per-sample uncertainty (jitter + calibration uncertainty)
        sigma_jitter_ns = site_profile.hardware_rms_jitter_ps * 1e-3
        sigma_calib_ns = site_profile.calibration_uncertainty_ps * 1e-3
        total_sample_uncertainty_ns = np.sqrt(sigma_jitter_ns ** 2 + sigma_calib_ns ** 2)

        uncertainties = np.full_like(normalized_ns, total_sample_uncertainty_ns)
        return normalized_ns, uncertainties
