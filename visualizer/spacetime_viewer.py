"""
PORTAL-01
Module 2: Spacetime Engine Visualization

Visualizes Morris-Thorne wormhole spacetime geometry:
1. Shape function b(r) vs. r and the flare-out condition
2. Metric components g_rr(r) and proper radial distance integrand
3. Embedded throat profile z(r) (Flamm-like paraboloid embedding for wormhole)
4. Energy condition profile (NEC scalar rho*c^2 + p_r)
"""

import numpy as np
import matplotlib.pyplot as plt
from spacetime.metric import MorrisThorneMetric
from spacetime.energy_conditions import EnergyConditionEvaluator


def plot_spacetime_analysis(
    metric: MorrisThorneMetric,
    r_max: float = 20.0,
    num_points: int = 500,
    save_path: str = None,
) -> None:
    """
    Renders a multi-panel spacetime analysis plot for the Morris-Thorne metric.
    """
    r0 = metric.r0
    r_vals = np.linspace(r0 + 1e-3, max(r0 * 5, r_max), num_points)
    
    # 1. Shape function & Flare out
    b_vals = metric.shape.b(r_vals)
    bp_vals = metric.shape.b_prime(r_vals)
    flare_out = metric.shape.flare_out_value(r_vals)

    # 2. Metric component g_rr & proper distance integrand
    g_rr_vals = metric.g_rr(r_vals)
    proper_integrand = metric.proper_radial_distance_integrand(r_vals)

    # 3. Embedding profile z(r) = int_{r0}^r sqrt(dr^2 / (r/b(r) - 1))
    dz_dr = np.sqrt(np.maximum(0.0, 1.0 / np.maximum(1e-6, (r_vals / b_vals) - 1.0)))
    z_upper = np.zeros_like(r_vals)
    for i in range(1, len(r_vals)):
        z_upper[i] = np.trapezoid(dz_dr[:i+1], r_vals[:i+1])

    # 4. Energy conditions
    evaluator = EnergyConditionEvaluator(metric)
    nec_vals = evaluator.null_energy_condition_scalar(r_vals)
    rho_vals = evaluator.energy_density(r_vals)
    pr_vals = evaluator.radial_pressure(r_vals)

    fig, axs = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle(f"PORTAL-01: Morris-Thorne Wormhole Spacetime Engine (r0 = {r0})", fontsize=14, fontweight="bold")

    # Panel 1: Embedding Diagram Cross-Section z(r)
    ax1 = axs[0, 0]
    ax1.plot(r_vals, z_upper, color="cyan", linewidth=2.5, label="Upper Universe (+z)")
    ax1.plot(r_vals, -z_upper, color="blue", linewidth=2.5, linestyle="--", label="Lower Universe (-z)")
    ax1.plot(-r_vals, z_upper, color="cyan", linewidth=2.5)
    ax1.plot(-r_vals, -z_upper, color="blue", linewidth=2.5, linestyle="--")
    ax1.axvline(x=r0, color="orange", linestyle=":", label=f"Throat Radius r0 = {r0}")
    ax1.axvline(x=-r0, color="orange", linestyle=":")
    ax1.set_title("1. Spacetime 2D Embedding Profile z(r)")
    ax1.set_xlabel("Radial coordinate r")
    ax1.set_ylabel("Embedding height z(r)")
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="upper left")

    # Panel 2: Shape function & Flare-out
    ax2 = axs[0, 1]
    ax2.plot(r_vals, b_vals, color="magenta", linewidth=2, label="Shape function b(r)")
    ax2.plot(r_vals, r_vals, color="gray", linestyle=":", label="r (diagonal boundary)")
    ax2.plot(r_vals, bp_vals, color="orange", linewidth=1.8, label="b'(r) (slope)")
    ax2.axhline(y=1.0, color="red", linestyle="--", alpha=0.7, label="b' <= 1 flare threshold")
    ax2.set_title("2. Shape Function b(r) & Flare-out Condition")
    ax2.set_xlabel("Radial coordinate r")
    ax2.set_ylabel("b(r), b'(r)")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    # Panel 3: Proper Distance Integrand & Metric Distortion
    ax3 = axs[1, 0]
    ax3.plot(r_vals, proper_integrand, color="lime", linewidth=2, label="dl/dr = (1 - b(r)/r)^(-1/2)")
    ax3.set_title("3. Proper Radial Distance Integrand dl/dr")
    ax3.set_xlabel("Radial coordinate r")
    ax3.set_ylabel("dl / dr")
    ax3.set_ylim(0, max(5, float(proper_integrand[10]) * 1.5))
    ax3.grid(True, alpha=0.3)
    ax3.legend()

    # Panel 4: Energy Condition & Exotic Matter Analysis
    ax4 = axs[1, 1]
    ax4.plot(r_vals, nec_vals, color="red", linewidth=2, label=r"NEC Scalar $(\rho c^2 + p_r)$")
    ax4.plot(r_vals, rho_vals, color="green", linestyle="--", label=r"Energy Density $\rho c^2$")
    ax4.plot(r_vals, pr_vals, color="purple", linestyle="--", label=r"Radial Pressure $p_r$")
    ax4.axhline(y=0.0, color="black", linestyle="-", linewidth=1.2)
    ax4.set_title(r"4. Stress-Energy & NEC Violation ($\rho c^2 + p_r < 0$)")
    ax4.set_xlabel("Radial coordinate r")
    ax4.set_ylabel("Stress-Energy Components")
    ax4.grid(True, alpha=0.3)
    ax4.legend()

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=200)
    plt.show()
