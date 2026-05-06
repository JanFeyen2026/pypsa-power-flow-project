from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.config import PowerFlowConfig


def _bus_numbers_from_columns(columns) -> list[int]:
    """Convert bus labels such as Bus1, Bus2, ... into numeric bus positions."""
    return [int(str(bus).replace("Bus", "")) for bus in columns]


def plot_voltage_profiles(voltage_profiles: pd.DataFrame, cfg: PowerFlowConfig):
    """
    Plot one voltage curve per snapshot across all feeder buses.

    This is the aggregate view: all selected hours appear on one figure.
    """
    if voltage_profiles is None or voltage_profiles.empty:
        raise ValueError("voltage_profiles is empty.")

    bus_numbers = _bus_numbers_from_columns(voltage_profiles.columns)

    fig, ax = plt.subplots(
        figsize=(cfg.aggregate_figure_width, cfg.aggregate_figure_height)
    )

    for timestamp in voltage_profiles.index:
        hour_label = str(pd.to_datetime(timestamp).hour)
        ax.plot(
            bus_numbers,
            voltage_profiles.loc[timestamp, :].to_numpy(dtype=float),
            marker="o",
            linewidth=1.5,
            label=hour_label,
        )

    ax.axhline(
        cfg.voltage_lower_reference,
        linestyle="--",
        linewidth=1.3,
        label=f"{cfg.voltage_lower_reference:.2f} p.u.",
    )
    ax.axhline(
        cfg.voltage_upper_reference,
        linestyle="--",
        linewidth=1.3,
        label=f"{cfg.voltage_upper_reference:.2f} p.u.",
    )

    ax.set_xlabel("Bus number")
    ax.set_ylabel("Voltage magnitude [p.u.]")
    ax.set_title("Bus voltage profile for each snapshot")
    ax.grid(True)
    ax.legend(title="Hour", ncol=2, fontsize=8)
    fig.tight_layout()

    return fig, ax


def plot_voltage_profile_for_snapshot(
    voltage_profiles: pd.DataFrame,
    snapshot,
    cfg: PowerFlowConfig,
):
    """
    Plot one hour/snapshot as its own voltage-profile figure.
    """
    if voltage_profiles is None or voltage_profiles.empty:
        raise ValueError("voltage_profiles is empty.")
    if snapshot not in voltage_profiles.index:
        raise ValueError(f"Snapshot {snapshot!r} is not in voltage_profiles.")

    bus_numbers = _bus_numbers_from_columns(voltage_profiles.columns)
    values = voltage_profiles.loc[snapshot, :].to_numpy(dtype=float)
    timestamp = pd.to_datetime(snapshot)
    hour_label = timestamp.strftime("%Y-%m-%d %H:%M")

    fig, ax = plt.subplots(
        figsize=(cfg.hourly_figure_width, cfg.hourly_figure_height)
    )

    ax.plot(
        bus_numbers,
        values,
        marker="o",
        linewidth=2,
        label=f"Hour {timestamp.hour}",
    )

    ax.axhline(
        cfg.voltage_lower_reference,
        linestyle="--",
        linewidth=1.3,
        label=f"{cfg.voltage_lower_reference:.2f} p.u.",
    )
    ax.axhline(
        cfg.voltage_upper_reference,
        linestyle="--",
        linewidth=1.3,
        label=f"{cfg.voltage_upper_reference:.2f} p.u.",
    )

    min_bus = voltage_profiles.loc[snapshot].idxmin()
    min_voltage = float(voltage_profiles.loc[snapshot].min())

    ax.set_xlabel("Bus number")
    ax.set_ylabel("Voltage magnitude [p.u.]")
    ax.set_title(
        f"Bus voltage profile — {hour_label} | Min: {min_bus} = {min_voltage:.4f} p.u."
    )
    ax.grid(True)
    ax.legend()
    fig.tight_layout()

    return fig, ax


def save_figure(fig, path: Path, cfg: PowerFlowConfig) -> Path:
    """Save a matplotlib figure to disk."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=cfg.plot_dpi, bbox_inches="tight")
    return path


def save_voltage_plot(voltage_profiles: pd.DataFrame, cfg: PowerFlowConfig) -> Path:
    """
    Create and save the aggregate all-hours voltage profile figure.
    """
    cfg.output_dir.mkdir(parents=True, exist_ok=True)
    fig, _ = plot_voltage_profiles(voltage_profiles, cfg)

    saved_path = save_figure(fig, cfg.aggregate_plot_path, cfg)

    if cfg.show_plot:
        plt.show()
    else:
        plt.close(fig)

    return saved_path


def save_hourly_voltage_plots(voltage_profiles: pd.DataFrame, cfg: PowerFlowConfig) -> list[Path]:
    """
    Save one voltage-profile PNG per hour/snapshot.
    """
    cfg.hourly_plot_dir.mkdir(parents=True, exist_ok=True)
    saved_paths = []

    for hour_index, snapshot in enumerate(voltage_profiles.index):
        fig, _ = plot_voltage_profile_for_snapshot(voltage_profiles, snapshot, cfg)
        file_path = cfg.hourly_plot_dir / f"{cfg.hourly_plot_prefix}_{hour_index:02d}.png"
        save_figure(fig, file_path, cfg)
        plt.close(fig)
        saved_paths.append(file_path)

    return saved_paths
