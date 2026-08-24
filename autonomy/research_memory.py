"""
PORTAL-01
Module 11: Autonomous Research - Research Memory & Long-Term Ledger

Maintains persistent scientific memory across campaigns:
- Discovered constraint bounds
- Falsified parameter domains
- Historical sensitivity frontiers
"""

import json
from pathlib import Path
from typing import Dict, Any, List


class ResearchMemory:
    """
    Persists historical campaign knowledge and parameter boundary constraints.
    """

    def __init__(self, memory_file: str = "data/processed/research_memory.json"):
        self.memory_path = Path(memory_file)
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        self._data: Dict[str, Any] = {
            "completed_campaigns_count": 0,
            "falsified_parameter_regions": [],
            "current_sensitivity_limit_sigma": 0.04,
            "anomalies_registered_total": 0,
        }
        self._load()

    def _load(self) -> None:
        if self.memory_path.exists():
            with open(self.memory_path, "r", encoding="utf-8") as f:
                self._data = json.load(f)

    def _save(self) -> None:
        with open(self.memory_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def record_campaign_conclusion(
        self, experiment_id: str, conclusion_type: str, best_model: str, delta_bic: float
    ) -> None:
        self._data["completed_campaigns_count"] += 1
        self._data.setdefault("campaign_history", []).append({
            "experiment_id": experiment_id,
            "conclusion_type": conclusion_type,
            "best_model": best_model,
            "delta_bic": delta_bic,
        })
        self._save()

    def get_summary(self) -> Dict[str, Any]:
        return self._data
