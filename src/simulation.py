from __future__ import annotations

import pandas as pd
import pypsa

from src.config import PowerFlowConfig
from src.data_loader import PowerFlowInputs


def apply_load_profile(network: pypsa.Network, inputs: PowerFlowInputs) -> None:
    """Scale every base load by the same hourly normalized profile."""
    profile = inputs.daily_profile

    for load_name in network.loads.index:
        base_p = float(network.loads.at[load_name, "p_set"])
        base_q = float(network.loads.at[load_name, "q_set"])
        network.loads_t.p_set[load_name] = base_p * profile
        network.loads_t.q_set[load_name] = base_q * profile


def run_power_flow(network: pypsa.Network) -> pd.DataFrame:
    """Run power flow for all configured snapshots and return bus voltage magnitudes."""
    network.pf()
    voltage_profiles = network.buses_t.v_mag_pu.copy()
    if voltage_profiles.empty:
        raise RuntimeError("Power flow completed, but no voltage profile results were returned.")
    return voltage_profiles


def build_voltage_summary(voltage_profiles: pd.DataFrame) -> pd.DataFrame:
    """Summarize min/max voltage by snapshot."""
    summary = pd.DataFrame({
        "min_voltage_pu": voltage_profiles.min(axis=1),
        "max_voltage_pu": voltage_profiles.max(axis=1),
        "mean_voltage_pu": voltage_profiles.mean(axis=1),
    })
    summary["min_voltage_bus"] = voltage_profiles.idxmin(axis=1)
    summary["max_voltage_bus"] = voltage_profiles.idxmax(axis=1)
    return summary


def save_results(voltage_profiles: pd.DataFrame, cfg: PowerFlowConfig) -> pd.DataFrame:
    """Save full voltage profiles and a compact voltage summary."""
    cfg.output_dir.mkdir(parents=True, exist_ok=True)
    voltage_profiles.to_csv(cfg.voltage_output_path)
    summary = build_voltage_summary(voltage_profiles)
    summary.to_csv(cfg.summary_output_path)
    return summary
