"""
PORTAL-01
Module 3: Detection Engine Visualizer

Visualizes the end-to-end detection pipeline:
1. Pure theoretical spacetime signature
2. Real-world noisy sensor stream (thermal + shot + pink noise)
3. Matched filter SNR output & peak detection
4. Residual comparison & statistical confidence metrics
"""

import numpy as np
import matplotlib.pyplot as plt
from detection.statistics import StatisticalEvaluator


def plot_detection_analysis(
    time_stamps: np.ndarray,
    clean_signal: np.ndarray,
    measured_data: np.ndarray,
    snr_series: np.ndarray,
    stats: dict,
    save_path: str = None,
) -> None:
    """
    Renders a 4-panel detection and statistical analysis plot.
    """
    fig, axs = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("PORTAL-01: Detection Engine — Synthetic Sensor & Statistical Significance", fontsize=14, fontweight="bold")

    # Panel 1: Clean Theoretical Signature vs Noisy Measurement
    ax1 = axs[0, 0]
    ax1.plot(time_stamps, measured_data, color="gray", alpha=0.6, label="Noisy Sensor Stream (Photometer)")
    ax1.plot(time_stamps, clean_signal, color="cyan", linewidth=2.2, label="Theoretical Wormhole Signature (H1)")
    ax1.axhline(y=np.median(measured_data), color="red", linestyle=":", label="Flat Baseline (H0)")
    ax1.set_title("1. Observed Sensor Data Stream")
    ax1.set_xlabel("Time (arbitrary units)")
    ax1.set_ylabel("Measured Flux / Amplitude")
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # Panel 2: Matched Filter SNR Time-Series
    ax2 = axs[0, 1]
    ax2.plot(time_stamps, snr_series, color="orange", linewidth=2, label="Matched Filter SNR(t)")
    ax2.axhline(y=5.0, color="red", linestyle="--", label="5-Sigma Discovery Threshold")
    ax2.axhline(y=3.0, color="yellow", linestyle=":", label="3-Sigma Candidate Threshold")
    ax2.set_title("2. Optimal Matched Filter SNR Output")
    ax2.set_xlabel("Time Lag")
    ax2.set_ylabel("Signal-to-Noise Ratio (SNR)")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    # Panel 3: Fit Residuals (Observed - Model)
    residuals_h1 = measured_data - clean_signal
    residuals_h0 = measured_data - np.median(measured_data)
    ax3 = axs[1, 0]
    ax3.scatter(time_stamps, residuals_h1, color="lime", alpha=0.5, s=10, label="H1 Residuals (Observed - Wormhole)")
    ax3.axhline(y=0.0, color="white", linestyle="-", alpha=0.7)
    ax3.set_title("3. Fit Residuals under Wormhole Hypothesis")
    ax3.set_xlabel("Time")
    ax3.set_ylabel("Residual Error")
    ax3.grid(True, alpha=0.3)
    ax3.legend()

    # Panel 4: Hypothesis Testing & Summary Card
    ax4 = axs[1, 1]
    ax4.axis("off")
    summary_text = (
        f"STATISTICAL DETECTION SUMMARY\n"
        f"====================================\n\n"
        f"• Null Hypothesis Chi^2 (H0):     {stats['chi2_null_h0']:.2f}\n"
        f"• Wormhole Hypothesis Chi^2 (H1): {stats['chi2_wormhole_h1']:.2f}\n"
        f"• Delta Chi^2 Improvement:       {stats['delta_chi2']:.2f}\n\n"
        f"• Statistical Significance:      {stats['statistical_significance_sigma']:.2f} Sigma\n"
        f"• p-value:                       {stats['p_value']:.4e}\n"
        f"• Required Threshold:            {stats['threshold_sigma']:.1f} Sigma\n\n"
        f"VERDICT:\n{stats['verdict']}"
    )
    ax4.text(
        0.05,
        0.5,
        summary_text,
        fontsize=11,
        family="monospace",
        verticalalignment="center",
        bbox=dict(boxstyle="round,pad=1", facecolor="black", edgecolor="cyan", alpha=0.8),
        color="white"
    )

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=200)
    plt.show()
