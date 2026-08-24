"""
PORTAL-01
Module 11: Autonomous Research - Autonomous Campaign Planner

Plans and executes adaptive research campaigns:
1. Identifies model ambiguity regions using Information Gain
2. Generates optimized experiment configurations
3. Autonomously runs campaigns and stores updated knowledge into ResearchMemory
"""

from typing import Dict, Any, List
import numpy as np
from autonomy.parameter_explorer import ParameterExplorer
from autonomy.information_gain import InformationGainOptimizer
from autonomy.research_memory import ResearchMemory
from advanced_physics.competing_models import KnownAstrophysicalLensModel, TraversableWormholeModel
from orchestration.config import ExperimentConfig
from orchestration.experiment_runner import OrchestrationRunner


class AutonomousCampaignPlanner:
    """
    Autonomous research agent coordinating multi-campaign scientific exploration.
    """

    def __init__(self, memory: ResearchMemory = None):
        self.memory = memory if memory is not None else ResearchMemory()
        self.explorer = ParameterExplorer()
        self.optimizer = InformationGainOptimizer()

    def plan_optimal_experiment(self, experiment_id: str = "AUTO-EXP-001") -> ExperimentConfig:
        """
        Designs the optimal experiment that maximizes divergence between Schwarzschild and Wormhole models.
        """
        m_sch = KnownAstrophysicalLensModel()
        m_wh = TraversableWormholeModel()

        windows = [
            (-5.0, 5.0, 200),
            (-15.0, 15.0, 300),
            (-30.0, 30.0, 500),
        ]

        t_min, t_max, n_pts, max_div = self.optimizer.select_optimal_sampling_window(
            model_a=m_sch,
            model_b=m_wh,
            candidate_windows=windows,
            params_a=m_sch.default_parameters(),
            params_b=m_wh.default_parameters(),
        )

        return ExperimentConfig(
            experiment_id=experiment_id,
            name=f"Autonomous Optimized Campaign (Divergence: {max_div:.1f})",
            mode="digital-twin",
            samples_per_trial=n_pts,
            num_trials=16,
            parameters={"t_min": t_min, "t_max": t_max, "optimal_divergence": max_div},
        )

    def execute_autonomous_cycle(self, experiment_id: str = "AUTO-EXP-001") -> Dict[str, Any]:
        """
        Executes end-to-end autonomous research cycle.
        """
        cfg = self.plan_optimal_experiment(experiment_id=experiment_id)
        runner = OrchestrationRunner(config=cfg)
        results = runner.execute_campaign()

        # Update persistent memory
        stats = results["detection_statistics"]
        self.memory.record_campaign_conclusion(
            experiment_id=cfg.experiment_id,
            conclusion_type="NO_ANOMALY" if stats["statistical_significance_sigma"] < 5.0 else "CANDIDATE_ANOMALY",
            best_model="Null Standard Model",
            delta_bic=0.0,
        )

        return {
            "planned_config": cfg.to_dict(),
            "execution_results": results,
            "memory_status": self.memory.get_summary(),
        }
