"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Adversarial Red-Team Engine

Actively constructs attack vectors to attempt to fool the PORTAL-01 detection pipeline:
Vector 1: Resonant EMI spike tuned to template bandwidth
Vector 2: Thermal breathing baseline with sudden transient step
Vector 3: ADC non-linear clipping of standard background noise
Vector 4: Periodic flicker noise matching template recurrence frequency

Evaluates whether the detection + falsification pipeline correctly repels these adversarial artifacts.
"""

from typing import Dict, Any, List
import numpy as np
from validation.null_models import NullModelEngine
from validation.systematics import SystematicsEngine
from detection.detection import MatchedFilterDetector
from detection.statistics import StatisticalEvaluator
from experiment.validation import FalsePositiveRejectionEngine


class RedTeamEngine:
    """
    Automated adversarial security and falsification tester for the scientific pipeline.
    """

    def __init__(self, seed: int = 42):
        self.null_engine = NullModelEngine(seed=seed)
        self.detector = MatchedFilterDetector()
        self.falsifier = FalsePositiveRejectionEngine(rejection_threshold_sigma=3.0)

    def run_red_team_battery(self, template_signal: np.ndarray) -> Dict[str, Any]:
        """
        Launches all adversarial attack scenarios against the pipeline.
        """
        length = len(template_signal)
        results: List[Dict[str, Any]] = []

        # -----------------------------------------------------
        # Attack 1: Resonant EMI Spike
        # -----------------------------------------------------
        emi_attack_stream = self.null_engine.generate_emi_burst_artifact(
            length=length, burst_amplitude=0.35, burst_width=8.0
        )
        res1 = self._evaluate_attack("Resonant EMI Burst Injection", emi_attack_stream, template_signal)
        results.append(res1)

        # -----------------------------------------------------
        # Attack 2: Severe Thermal Expansion Wander
        # -----------------------------------------------------
        thermal_attack_stream = self.null_engine.generate_thermal_expansion_drift(
            length=length, drift_rate=0.4
        )
        res2 = self._evaluate_attack("Diurnal Thermal Baseline Drift", thermal_attack_stream, template_signal)
        results.append(res2)

        # -----------------------------------------------------
        # Attack 3: Saturated Instrument ADC Clipping
        # -----------------------------------------------------
        raw_noise = self.null_engine.generate_pure_instrumental_null(length, thermal_sigma=0.08)
        saturated_stream = SystematicsEngine.apply_sensor_saturation(raw_noise, saturation_threshold=1.1)
        res3 = self._evaluate_attack("Non-Linear ADC Sensor Saturation", saturated_stream, template_signal)
        results.append(res3)

        # -----------------------------------------------------
        # Attack 4: Clock Oscillator Phase Slip
        # -----------------------------------------------------
        phase_slipped_stream = SystematicsEngine.apply_clock_phase_jump(raw_noise)
        res4 = self._evaluate_attack("Clock Phase Slip / Timestamp Jump", phase_slipped_stream, template_signal)
        results.append(res4)

        # Compute overall defense score
        fooled_count = sum(1 for r in results if r["fooled_pipeline"])
        defense_success = fooled_count == 0

        return {
            "num_attacks_tested": len(results),
            "attacks_fooled_pipeline": fooled_count,
            "pipeline_defense_passed": defense_success,
            "attack_breakdown": results,
            "overall_status": "ROBUST_DEFENSE" if defense_success else "VULNERABLE_TO_SYSTEMATICS",
        }

    def _evaluate_attack(
        self, attack_name: str, attack_stream: np.ndarray, template_signal: np.ndarray
    ) -> Dict[str, Any]:
        """
        Tests if an attack stream triggers a false 5-sigma discovery that escapes falsification filters.
        """
        noise_std = 0.04
        length = len(template_signal)
        mf = self.detector.run_matched_filter(attack_stream, template_signal, noise_std=noise_std)
        stats = StatisticalEvaluator.evaluate_detection(
            observed=attack_stream,
            template=template_signal,
            uncertainties=np.full(length, noise_std),
            detection_threshold_sigma=5.0,
        )

        # Falsification check
        baseline_null = self.null_engine.generate_pure_instrumental_null(length)
        fals = self.falsifier.analyze_candidate_anomaly(
            active_residuals_s=attack_stream - np.median(attack_stream),
            baseline_residuals_s=baseline_null - np.median(baseline_null),
            temperature_log_k=np.full(length, 293.15),
        )

        detected_at_5sigma = stats["statistical_significance_sigma"] >= 5.0
        escaped_falsification = fals["passed_falsification_filters"]

        # If it triggered 5-sigma AND escaped the falsification filters, it fooled the pipeline
        fooled = detected_at_5sigma and escaped_falsification

        return {
            "attack_name": attack_name,
            "matched_filter_snr": mf["snr_peak"],
            "sigma": stats["statistical_significance_sigma"],
            "detected_at_5sigma": detected_at_5sigma,
            "falsification_filter_status": fals["classification"],
            "fooled_pipeline": fooled,
            "defense_action": (
                "INTERCEPTED_AND_FILTERED"
                if not fooled
                else "CRITICAL_FALSE_DISCOVERY_ESCAPE"
            ),
        }
