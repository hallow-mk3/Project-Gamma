"""
PORTAL-01
Module 6: Research Orchestration - Automated Research Report Generator

Produces human-readable markdown scientific reports and structured JSON data artifacts.
"""

from typing import Dict, Any
import json
from pathlib import Path


class ResearchReportGenerator:
    """
    Generates scientific experiment reports with full provenance, statistics, and conclusions.
    """

    @staticmethod
    def generate_markdown_report(report_data: Dict[str, Any], output_path: str = None) -> str:
        """
        Builds a comprehensive markdown report.
        """
        hypo = report_data["hypothesis"]
        stats = report_data["detection_statistics"]
        fals = report_data["falsification_report"]
        repro = report_data["reproducibility_report"]
        twin = report_data.get("digital_twin_comparison", {})
        prov = report_data.get("provenance", {})
        anom = report_data.get("anomaly_record", {})

        md = []
        md.append(f"# PORTAL-01 Research Execution Report: {hypo.get('experiment_id', 'EXP')}")
        md.append(f"**Experiment Title:** {hypo.get('title', 'Experiment')}\n")
        md.append("## 1. Executive Summary")
        md.append(f"- **Verdict:** `{stats.get('verdict', 'N/A')}`")
        md.append(f"- **Statistical Significance:** `{stats.get('statistical_significance_sigma', 0.0):.2f} σ` (p-value: `{stats.get('p_value', 1.0):.4e}`)")
        md.append(f"- **Falsification Status:** `{fals.get('classification', 'N/A')}`")
        md.append(f"- **Reproducibility Status:** `{repro.get('reproducibility_tier', 'N/A')}` (Reduced χ²: `{repro.get('reduced_chi2', 0.0):.2f}`)\n")

        md.append("## 2. Digital Twin Prediction vs. Measurement")
        md.append(f"- **Predicted SNR:** `{twin.get('predicted_snr', 0.0):.2f}` | **Measured SNR:** `{twin.get('measured_snr', 0.0):.2f}`")
        md.append(f"- **Model Agreement:** `{'CONVERGED' if twin.get('twin_model_agreement', False) else 'DIVERGED'}` (MAE: `{twin.get('residual_mae', 0.0):.4f}`)\n")

        md.append("## 3. Falsification & Controls Breakdown")
        for t in fals.get("individual_tests", []):
            status = "REJECTED (Conventional)" if t["hypothesis_rejected"] else "PASSED FILTER"
            md.append(f"- **{t['test_name']}:** `{status}` — {t['explanation']}")
        md.append("")

        md.append("## 4. Anomaly Ledger Registration")
        if anom:
            md.append(f"- **Anomaly ID:** `{anom.get('anomaly_id')}`")
            md.append(f"- **Status:** `{anom.get('status')}`")
            md.append(f"- **Classification:** `{anom.get('classification')}`")
        else:
            md.append("- No candidate anomaly required ledger escalation.")
        md.append("")

        md.append("## 5. Cryptographic Provenance & Reproducibility")
        md.append(f"- **Software Version:** `{prov.get('software_version', 'N/A')}`")
        md.append(f"- **Master Digest SHA-256:** `{prov.get('master_provenance_hash', 'N/A')}`")
        md.append(f"- **Raw Dataset Digest:** `{prov.get('raw_dataset_hash', 'N/A')}`\n")

        report_str = "\n".join(md)

        if output_path:
            p = Path(output_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(report_str)

        return report_str
