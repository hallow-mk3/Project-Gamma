"""
Unit tests for PORTAL-01 Autonomous Research & Hypothesis Engine (Layer 11).
"""

import numpy as np
import pytest
from autonomy.parameter_explorer import ParameterExplorer
from autonomy.information_gain import InformationGainOptimizer
from autonomy.research_memory import ResearchMemory
from autonomy.campaign_planner import AutonomousCampaignPlanner
from advanced_physics.competing_models import KnownAstrophysicalLensModel, TraversableWormholeModel


def test_parameter_explorer_grid():
    explorer = ParameterExplorer()
    grid = explorer.generate_grid_sweep({
        "throat_radius": (1.0, 5.0, 3),
        "u0": (0.1, 0.5, 3),
    })
    assert len(grid) == 9
    assert "throat_radius" in grid[0]
    assert "u0" in grid[0]


def test_information_gain_divergence():
    m_sch = KnownAstrophysicalLensModel()
    m_wh = TraversableWormholeModel()
    t_axis = np.linspace(-10, 10, 100)

    div = InformationGainOptimizer.calculate_model_divergence(
        model_a=m_sch,
        model_b=m_wh,
        time_stamps=t_axis,
        params_a=m_sch.default_parameters(),
        params_b=m_wh.default_parameters(),
    )
    assert div > 0.0


def test_research_memory(tmp_path):
    mem_file = tmp_path / "test_memory.json"
    memory = ResearchMemory(memory_file=str(mem_file))
    
    memory.record_campaign_conclusion(
        experiment_id="TEST-AUTO-1",
        conclusion_type="NO_ANOMALY",
        best_model="Null Standard Model",
        delta_bic=0.0,
    )
    summary = memory.get_summary()
    assert summary["completed_campaigns_count"] == 1
    assert len(summary["campaign_history"]) == 1


def test_autonomous_campaign_planner(tmp_path):
    mem_file = tmp_path / "test_planner_mem.json"
    memory = ResearchMemory(memory_file=str(mem_file))
    planner = AutonomousCampaignPlanner(memory=memory)

    plan = planner.plan_optimal_experiment("AUTO-PLAN-TEST")
    assert plan.experiment_id == "AUTO-PLAN-TEST"
    assert "optimal_divergence" in plan.parameters
