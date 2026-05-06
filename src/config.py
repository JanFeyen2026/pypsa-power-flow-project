from dataclasses import dataclass
from pathlib import Path


@dataclass
class PowerFlowConfig:
    """
    Central settings for the 24-hour PyPSA feeder simulation.

    You can change these in the notebook by creating a custom config, for example:

        cfg = PowerFlowConfig(hours_to_run=12, show_plot=True)

    The line data uses R and X in ohms. PyPSA's direct Line model expects ohms
    for r and x, so the network builder does not convert them to per-unit.
    """

    # ----------------------------
    # Electrical base values
    # ----------------------------
    feeder_kv: float = 11.0
    sbase_mva: float = 1.0

    # ----------------------------
    # Simulation controls
    # ----------------------------
    hours_to_run: int = 24
    slack_bus: str = "Bus1"
    slack_generator_name: str = "slack_gen"

    # ----------------------------
    # Project paths
    # ----------------------------
    project_root: Path = Path(__file__).resolve().parents[1]
    data_dir: Path = project_root / "data"
    output_dir: Path = project_root / "outputs"

    line_data_file: str = "line_data.csv"
    load_data_file: str = "load_data.csv"
    load_profile_file: str = "load_profile.csv"

    voltage_output_file: str = "voltage_profiles.csv"
    summary_output_file: str = "voltage_summary.csv"
    aggregate_plot_file: str = "voltage_profiles_vs_bus_all_hours.png"

    hourly_plot_dirname: str = "hourly_voltage_profiles"
    hourly_plot_prefix: str = "voltage_profile_hour"

    # ----------------------------
    # Plot settings
    # ----------------------------
    show_plot: bool = True
    save_plots: bool = True
    plot_dpi: int = 200

    aggregate_figure_width: float = 12.0
    aggregate_figure_height: float = 7.0
    hourly_figure_width: float = 8.0
    hourly_figure_height: float = 5.0

    voltage_lower_reference: float = 0.95
    voltage_upper_reference: float = 1.05

    @property
    def zbase_ohm(self) -> float:
        """Base impedance in ohms using kV and MVA base quantities."""
        return (self.feeder_kv ** 2) / self.sbase_mva

    @property
    def line_data_path(self) -> Path:
        return self.data_dir / self.line_data_file

    @property
    def load_data_path(self) -> Path:
        return self.data_dir / self.load_data_file

    @property
    def load_profile_path(self) -> Path:
        return self.data_dir / self.load_profile_file

    @property
    def voltage_output_path(self) -> Path:
        return self.output_dir / self.voltage_output_file

    @property
    def summary_output_path(self) -> Path:
        return self.output_dir / self.summary_output_file

    @property
    def aggregate_plot_path(self) -> Path:
        return self.output_dir / self.aggregate_plot_file

    @property
    def hourly_plot_dir(self) -> Path:
        return self.output_dir / self.hourly_plot_dirname
