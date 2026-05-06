from src.config import PowerFlowConfig
from src.data_loader import load_inputs
from src.network_builder import build_network
from src.plotting import save_hourly_voltage_plots, save_voltage_plot
from src.simulation import apply_load_profile, run_power_flow, save_results


def main() -> None:
    cfg = PowerFlowConfig()

    print("Loading inputs...")
    inputs = load_inputs(cfg)

    print("Building network...")
    network = build_network(inputs, cfg)

    print("Applying 24-hour load profile...")
    apply_load_profile(network, inputs)

    print("Running PyPSA power flow...")
    voltage_profiles = run_power_flow(network)

    print("Saving CSV outputs...")
    voltage_summary = save_results(voltage_profiles, cfg)

    print("Saving aggregate voltage plot...")
    plot_path = save_voltage_plot(voltage_profiles, cfg)

    print("Saving individual hourly voltage plots...")
    hourly_plot_paths = save_hourly_voltage_plots(voltage_profiles, cfg)

    print()
    print("Power-flow simulation complete.")
    print(f"Voltage profiles saved to:       {cfg.voltage_output_path}")
    print(f"Voltage summary saved to:        {cfg.summary_output_path}")
    print(f"Aggregate voltage plot saved to: {plot_path}")
    print(f"Hourly voltage plots saved to:   {cfg.hourly_plot_dir}")
    print(f"Hourly plot count:               {len(hourly_plot_paths)}")
    print()
    print("Lowest voltage by snapshot:")
    print(voltage_summary[["min_voltage_pu", "min_voltage_bus"]].head(cfg.hours_to_run).to_string())


if __name__ == "__main__":
    main()
