"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Blind Analysis & Trial Masking

Enforces strict double-blind evaluation:
- Cryptographic salt hashes hide whether a trial is active or control
- Obscures injected signal parameters from the detection algorithm
- Automatically unblinds and tabulates unmasking statistics upon campaign completion
"""

import hashlib
from dataclasses import dataclass
from typing import List, Dict, Any
import numpy as np


@dataclass
class BlindTrialContainer:
    """Masked experimental trial containing encrypted provenance tags."""
    trial_uuid: str
    salt_hash: str
    observed_stream: np.ndarray
    is_unblinded: bool = False
    true_label: str = "MASKED"


class BlindAnalysisEngine:
    """
    Manages blinding keys, salt hashing, and unbiased trial order randomization.
    """

    def __init__(self, blinding_passphrase: str = "PORTAL01-RIGOROUS-BLINDING-SALT-2026"):
        self.salt = blinding_passphrase
        self._key_registry: Dict[str, Dict[str, Any]] = {}

    def blind_trial(
        self, trial_id: int, stream: np.ndarray, is_active: bool, injected_snr: float = 0.0
    ) -> BlindTrialContainer:
        """
        Locks true trial identity behind a cryptographic hash key.
        """
        payload = f"{self.salt}:{trial_id}:{is_active}:{injected_snr}"
        salt_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        uuid_tag = f"BLIND-TRIAL-{salt_hash[:10].upper()}"

        self._key_registry[uuid_tag] = {
            "trial_id": trial_id,
            "is_active": is_active,
            "injected_snr": injected_snr,
            "salt_hash": salt_hash,
        }

        return BlindTrialContainer(
            trial_uuid=uuid_tag,
            salt_hash=salt_hash,
            observed_stream=stream.copy(),
            is_unblinded=False,
            true_label="MASKED",
        )

    def unblind_all(self, blind_containers: List[BlindTrialContainer]) -> List[Dict[str, Any]]:
        """
        Unblinds all trials simultaneously after analysis decisions are finalized.
        """
        unblinded_records = []
        for container in blind_containers:
            key_data = self._key_registry.get(container.trial_uuid)
            if not key_data:
                raise KeyError(f"No key found for {container.trial_uuid}")

            container.is_unblinded = True
            container.true_label = "ACTIVE" if key_data["is_active"] else "CONTROL_NULL"

            unblinded_records.append({
                "trial_uuid": container.trial_uuid,
                "trial_id": key_data["trial_id"],
                "true_label": container.true_label,
                "injected_snr": key_data["injected_snr"],
            })
        return unblinded_records
