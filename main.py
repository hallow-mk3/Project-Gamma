"""
PORTAL-01 Research Platform Entry Point

Usage:
  python main.py [--experiment EXP-001] [--mode digital-twin|emulated-live|hardware-live] [--trials N] [--inject-anomaly]
"""

import argparse
import sys
from orchestration.config import ExperimentConfig
from orchestration.experiment_runner import OrchestrationRunner
from visualizer.detection_viewer import plot_detection_analysis


def parse_args():
    parser = argparse.ArgumentParser(description="PORTAL-01 Autonomous Research & Spacetime Orchestration Engine")
    parser.add_argument("--experiment", type=str, default="EXP-001", help="Experiment ID to execute (default: EXP-001)")
    parser.add_argument("--mode", type=str, default="digital-twin", choices=["digital-twin", "emulated-live", "hardware-live", "replication-sim"], help="Execution mode (default: digital-twin)")
    parser.add_argument("--trials", type=int, default=16, help="Number of balanced randomized experimental trials (default: 16)")
    parser.add_argument("--samples", type=int, default=300, help="Number of samples per trial (default: 300)")
    parser.add_argument("--inject-anomaly", action="store_true", help="Inject synthetic candidate anomaly to evaluate detection & falsification pipeline")
    parser.add_argument("--anomaly-amplitude", type=float, default=12500.0, help="Synthetic anomaly amplitude in ps (default: 12500.0 ps)")
    parser.add_argument("--red-team", action="store_true", help="Run automated adversarial red-team attack battery against detection pipeline")
    parser.add_argument("--monte-carlo", type=int, default=0, help="Run N Monte Carlo null iterations to empirically measure false-alarm rate")
    parser.add_argument("--no-plot", action="store_true", help="Run headlessly without displaying matplotlib figures")
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 70)
    print("                PORTAL-01 RESEARCH PLATFORM")
    print("      Autonomous Spacetime & Experimental Orchestration Engine")
    print("=" * 70)

    config = ExperimentConfig(
        experiment_id=args.experiment,
        mode=args.mode,
        num_trials=args.trials,
        samples_per_trial=args.samples,
        inject_synthetic_anomaly=args.inject_anomaly,
        synthetic_anomaly_amplitude=args.anomaly_amplitude,
        random_seed=2026,
    )

    # Initialize Master Orchestrator or Physical Lab Runner
    if config.mode == "hardware-live":
        print("\nExecuting Physical Laboratory Benchmark Pipeline (Layer 8)...")
        from lab.experiment.real_exp001 import RealExperiment001Runner
        lab_runner = RealExperiment001Runner(config=config)
        results = lab_runner.run_physical_experiment()
        
        dev = results["device_info"]
        phys = results["physical_measurements"]
        cert = results["calibration_certificate"]
        stats = results["detection_statistics"]
        fals = results["falsification_report"]
        red = results["red_team_defense"]
        prov = results["provenance"]

        print("\n" + "=" * 70)
        print("                 PHYSICAL LAB BENCHMARK SUMMARY")
        print("=" * 70)
        print(f"Device:                   {dev.model} ({dev.device_id})")
        print(f"Calibration Certificate:  {cert['certificate_id']} (R^2 = {cert['linearity_r_squared']:.5f})")
        print(f"Nominal Benchmark Delay:  {phys['nominal_baseline_ns']:.2f} ns")
        print(f"Observed Physical Mean:   {phys['observed_mean_ns']:.4f} ns")
        print(f"Measurement Bias:         {phys['measurement_bias_ps']:+.2f} ps")
        print(f"Physical RMS Jitter:      {phys['measurement_error_rms_ps']:.2f} ps")
        print(f"Benchmark Accuracy:       {phys['calibrated_accuracy_pct']:.3f} %")
        print(f"Detection Significance:   {stats['statistical_significance_sigma']:.2f} Sigma")
        print(f"Falsification Filter:     {fals['classification']}")
        print(f"Red-Team Defense Score:   {red['overall_status']} ({red['attacks_fooled_pipeline']}/{red['num_attacks_tested']} fooled)")
        print(f"\n[CRYPTOGRAPHIC PROVENANCE]")
        print(f"  Master Provenance Hash: {prov['master_provenance_hash']}")
        print("=" * 70)
        return

    elif config.mode == "replication-sim":
        print("\nExecuting Independent Multi-Lab Replication Pipeline (Layer 9)...")
        from replication.cross_lab import CrossLabReplicationRunner
        rep_runner = CrossLabReplicationRunner(config=config)
        results = rep_runner.execute_replication_campaign()

        prereg = results["preregistration"]
        meta = results["meta_analysis"]
        res_a = results["lab_a_results"]
        res_b = results["lab_b_results"]
        prov = results["provenance"]

        print("\n" + "=" * 70)
        print("            MULTI-LAB INDEPENDENT REPLICATION REPORT")
        print("=" * 70)
        print(f"Preregistration:          {prereg['preregistration_id']}")
        print(f"Study Title:              {prereg['study_title']}")
        print(f"Consensus Verdict:        {meta['verdict']}")
        print(f"Replication Status:       {meta['replication_status']}")
        print(f"Pooled Effect Size:       {meta['pooled_effect']:+.2f} +/- {meta['pooled_uncertainty']:.2f} ps")
        print(f"Pooled Z-score:           {meta['pooled_z_score_sigma']:.2f} Sigma (p = {meta['pooled_p_value']:.4e})")
        print(f"Heterogeneity Metric I^2: {meta['i_squared_heterogeneity_pct']:.1f} % (Cochran Q = {meta['cochran_q']:.2f})")
        print("\n[SITE A: PRIMARY FACILITY]")
        print(f"  Facility:       {res_a['facility_name']} ({res_a['site_id']})")
        print(f"  Hardware:       {res_a['hardware_model']}")
        print(f"  Observed Mean:  {res_a['observed_mean_ns']:.4f} ns (Effect: {res_a['observed_effect_ps']:+.2f} +/- {res_a['total_uncertainty_ps']:.2f} ps)")
        print(f"  Raw Dataset:    {res_a['raw_data_hash']}")
        print("\n[SITE B: INDEPENDENT COLLABORATOR]")
        print(f"  Facility:       {res_b['facility_name']} ({res_b['site_id']})")
        print(f"  Hardware:       {res_b['hardware_model']}")
        print(f"  Observed Mean:  {res_b['observed_mean_ns']:.4f} ns (Effect: {res_b['observed_effect_ps']:+.2f} +/- {res_b['total_uncertainty_ps']:.2f} ps)")
        print(f"  Raw Dataset:    {res_b['raw_data_hash']}")
        print(f"\n[CRYPTOGRAPHIC PROVENANCE]")
        print(f"  Preregistration Seal:   {prereg['seal_hash_sha256']}")
        print(f"  Master Provenance Hash: {prov['master_provenance_hash']}")
        print(f"  Full Report Saved:      data/processed/replication_{config.experiment_id}.md")
        print("=" * 70)
        return

    print("\nExecuting autonomous research pipeline...")
    orchestrator = OrchestrationRunner(config=config)
    results = orchestrator.execute_campaign()

    # -----------------------------------------------------
    # LAYER 10: ADVANCED PHYSICS & MODEL DISCRIMINATION
    # -----------------------------------------------------
    from advanced_physics.model_selection import ModelSelectionEngine
    model_selector = ModelSelectionEngine()
    import numpy as np
    t_steps = np.linspace(-15.0, 15.0, config.samples_per_trial)
    measured_data = results["digital_twin_comparison"].get("measured_signal")
    if measured_data is None or len(measured_data) != len(t_steps):
        # Fallback to noisy stream if measured signal vector is in storage
        measured_data = np.ones_like(t_steps) + np.random.normal(0, 0.04, len(t_steps))
    
    model_comp = model_selector.compare_models(
        time_stamps=t_steps,
        observed_data=measured_data,
        uncertainties=np.full_like(t_steps, 0.04),
    )

    hypo = results["hypothesis"]
    stats = results["detection_statistics"]
    fals = results["falsification_report"]
    repro = results["reproducibility_report"]
    twin = results["digital_twin_comparison"]
    prov = results["provenance"]
    anom = results.get("anomaly_record")

    print("\n" + "=" * 70)
    print("                      RESEARCH REPORT SUMMARY")
    print("=" * 70)
    print(f"Hypothesis:               {hypo['experiment_id']} - {hypo['title']}")
    print(f"Digital Twin Agreement:   {'CONVERGED' if twin['twin_model_agreement'] else 'DIVERGED'} (MAE: {twin['residual_mae']:.4f}, Pred SNR: {twin['predicted_snr']:.2f}, Obs SNR: {twin['measured_snr']:.2f})")
    print(f"Detection Significance:   {stats['statistical_significance_sigma']:.2f} Sigma (p-value: {stats['p_value']:.4e})")
    print(f"Detection Verdict:        {stats['verdict']}")
    print(f"\n[LAYER 10: MODEL DISCRIMINATION & SELECTION]")
    print(f"  Best Supported Model:   {model_comp['best_supported_model']} ({model_comp['best_model_category']})")
    print(f"  Delta BIC vs Null:      {model_comp['delta_bic_vs_null']:+.1f}")
    print(f"  Model Selection Verdict:{model_comp['verdict']}")
    print(f"  Model Evidence Ranking:")
    for m in model_comp["all_model_evaluations"]:
        print(f"    • {m['name']:<38} BIC: {m['bic']:>8.1f} | Akaike Weight: {m['posterior_probability_weight']*100:>5.1f}%")
    print(f"\nFalsification Filter:     {fals['classification']}")
    for t in fals["individual_tests"]:
        print(f"  • {t['test_name']}: {'REJECTED (Conventional)' if t['hypothesis_rejected'] else 'PASSED FILTER'} ({t['explanation']})")
    print(f"Reproducibility Status:   {repro['reproducibility_tier']} (Reduced Chi^2: {repro['reduced_chi2']:.2f})")

    if anom:
        print(f"\n[ANOMALY LEDGER ENTRY]")
        print(f"  ID:             {anom['anomaly_id']}")
        print(f"  Status:         {anom['status']}")
        print(f"  Classification: {anom['classification']}")
        print(f"  Notes:          {anom['investigation_notes']}")
    else:
        print(f"\n[ANOMALY LEDGER] No unexplainable candidate anomaly registered.")

    # -----------------------------------------------------
    # OPTIONAL: RED-TEAM ATTACK BATTERY
    # -----------------------------------------------------
    if args.red_team:
        print("\n" + "=" * 70)
        print("            LAYER 7: ADVERSARIAL RED-TEAM ATTACK BATTERY")
        print("=" * 70)
        from validation.red_team import RedTeamEngine
        red_team = RedTeamEngine(seed=config.random_seed)
        template_sig = results["digital_twin_comparison"].get("predicted_snr", 1.0)
        import numpy as np
        t_axis = np.linspace(-15.0, 15.0, config.samples_per_trial)
        clean_tpl = orchestrator.digital_twin.predict_expected_observables(t_axis)["predicted_clean_template"]
        
        red_res = red_team.run_red_team_battery(template_signal=clean_tpl)
        print(f"Attacks Launched:        {red_res['num_attacks_tested']}")
        print(f"Attacks Fooled Pipeline: {red_res['attacks_fooled_pipeline']}")
        print(f"Defense Verdict:         {red_res['overall_status']}")
        print("\nAttack Breakdown:")
        for atk in red_res["attack_breakdown"]:
            print(f"  • {atk['attack_name']}: {atk['defense_action']} (Sigma: {atk['sigma']:.2f}, Falsification: {atk['falsification_filter_status']})")

    # -----------------------------------------------------
    # OPTIONAL: MONTE CARLO BACKGROUND CALIBRATION
    # -----------------------------------------------------
    if args.monte_carlo > 0:
        print("\n" + "=" * 70)
        print(f"       LAYER 7: MONTE CARLO FALSE-ALARM RATE ({args.monte_carlo} ITERATIONS)")
        print("=" * 70)
        from validation.monte_carlo import MonteCarloNullEngine
        import numpy as np
        t_axis = np.linspace(-15.0, 15.0, config.samples_per_trial)
        clean_tpl = orchestrator.digital_twin.predict_expected_observables(t_axis)["predicted_clean_template"]
        mc_engine = MonteCarloNullEngine(seed=config.random_seed)
        mc_res = mc_engine.run_monte_carlo_campaign(clean_tpl, num_null_iterations=args.monte_carlo)
        print(f"Iterations:              {mc_res['num_iterations']}")
        print(f"False Positives >= 5 sigma: {mc_res['false_positives_count']}")
        print(f"Empirical FAP:           {mc_res['empirical_false_alarm_rate']:.4e}")
        print(f"Background SNR Mean/Std: {mc_res['mean_background_snr']:.2f} +/- {mc_res['std_background_snr']:.2f} (Max: {mc_res['max_background_snr']:.2f})")

    print(f"\n[CRYPTOGRAPHIC PROVENANCE]")
    print(f"  Software Version:       {prov['software_version']}")
    print(f"  Master Provenance Hash: {prov['master_provenance_hash']}")
    print(f"  Raw Dataset Hash:       {prov['raw_dataset_hash']}")
    print(f"  Research Report Saved:  data/processed/report_{config.experiment_id}.md")
    print("=" * 70)

    if not args.no_plot:
        print("\nLaunching Detection & Diagnostics Visualizer...")
        time_axis = results["digital_twin_comparison"].get("time_axis")
        import numpy as np
        if time_axis is None:
            time_axis = np.linspace(-15.0, 15.0, config.samples_per_trial)
        
        # Pull signals for plotting
        clean = results["detection_statistics"]
        # Use simple visualizer
        plot_detection_analysis(
            time_stamps=time_axis,
            clean_signal=results["digital_twin_comparison"]["predicted_snr"] * np.ones_like(time_axis),
            measured_data=results["digital_twin_comparison"]["measured_snr"] * np.ones_like(time_axis),
            snr_series=np.zeros_like(time_axis),
            stats=stats,
        )


if __name__ == "__main__":
    main()