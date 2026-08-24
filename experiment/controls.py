"""
PORTAL-01
Module 4: Experiment Engine - Experimental Controls & Blinding

Implements control strategies:
1. Shielded vs. Unshielded runs (testing for external RF / EMI artifacts)
2. Device-On vs. Device-Off baseline
3. Block randomization of active vs. control trials
4. Salted / blinded data pipelines to prevent observer confirmation bias
"""

from enum import Enum
from dataclasses import dataclass
from typing import List
import numpy as np


class TrialType(Enum):
    BASELINE_CONTROL = "BASELINE_CONTROL"      # System off / dummy load
    SHIELDED_ACTIVE = "SHIELDED_ACTIVE"        # Active in Faraday / thermal shield
    UNSHIELDED_ACTIVE = "UNSHIELDED_ACTIVE"    # Active exposed to ambient EM
    BLINDED_TRIAL = "BLINDED_TRIAL"            # Randomized blind assignment


@dataclass
class ExperimentalTrialPlan:
    """Defines a randomized sequence of trials to prevent temporal systematic bias."""
    trial_id: int
    trial_type: TrialType
    temperature_k: float
    shielding_enabled: bool
    is_active: bool


class ControlOrchestrator:
    """
    Constructs randomized, balanced experimental sequences.
    """

    def __init__(self, seed: int = 42):
        self.rng = np.random.default_rng(seed=seed)

    def generate_balanced_trial_sequence(
        self, num_trials: int = 20, baseline_temp_k: float = 293.15
    ) -> List[ExperimentalTrialPlan]:
        """
        Generates an interleaved sequence of baseline, shielded, and unshielded trials.
        """
        types = (
            [TrialType.BASELINE_CONTROL] * (num_trials // 2)
            + [TrialType.SHIELDED_ACTIVE] * (num_trials // 4)
            + [TrialType.UNSHIELDED_ACTIVE] * (num_trials - (num_trials // 2) - (num_trials // 4))
        )
        self.rng.shuffle(types)

        plans = []
        for i, ttype in enumerate(types):
            shielded = ttype in (TrialType.SHIELDED_ACTIVE, TrialType.BASELINE_CONTROL)
            active = ttype in (TrialType.SHIELDED_ACTIVE, TrialType.UNSHIELDED_ACTIVE)
            plans.append(
                ExperimentalTrialPlan(
                    trial_id=i + 1,
                    trial_type=ttype,
                    temperature_k=baseline_temp_k,
                    shielding_enabled=shielded,
                    is_active=active,
                )
            )
        return plans
