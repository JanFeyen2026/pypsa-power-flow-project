from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.config import PowerFlowConfig


@dataclass
class PowerFlowInputs:
    """Validated input tables used to build and run the feeder model."""

    line_data: pd.DataFrame
    load_data: pd.DataFrame
    load_profile: pd.DataFrame
    snapshots: pd.DatetimeIndex
    daily_profile: pd.Series


def _require_columns(df: pd.DataFrame, required_columns: list[str], table_name: str) -> None:
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"{table_name} is missing required columns: {missing}")


def load_line_data(cfg: PowerFlowConfig) -> pd.DataFrame:
    df = pd.read_csv(cfg.line_data_path)
    _require_columns(df, ["Branch", "Sending", "Receiving", "R", "X"], "line_data.csv")
    if df.empty:
        raise ValueError("line_data.csv is empty.")
    if (df[["R", "X"]] < 0).any().any():
        raise ValueError("Line resistance/reactance values must be nonnegative.")
    return df


def load_bus_load_data(cfg: PowerFlowConfig) -> pd.DataFrame:
    df = pd.read_csv(cfg.load_data_path)
    _require_columns(df, ["Node", "PL", "QL"], "load_data.csv")
    if df.empty:
        raise ValueError("load_data.csv is empty.")
    if (df[["PL", "QL"]] < 0).any().any():
        raise ValueError("Load values must be nonnegative.")
    return df


def load_profile_data(cfg: PowerFlowConfig) -> pd.DataFrame:
    df = pd.read_csv(cfg.load_profile_path)
    _require_columns(df, ["Timestamp", "norm_load"], "load_profile.csv")
    if len(df) < cfg.hours_to_run:
        raise ValueError(
            f"load_profile.csv has {len(df)} rows, but {cfg.hours_to_run} hours are required."
        )
    if (df["norm_load"] < 0).any():
        raise ValueError("Normalized load profile values must be nonnegative.")
    return df


def load_inputs(cfg: PowerFlowConfig) -> PowerFlowInputs:
    """Load and validate all CSV inputs for the simulation."""
    line_data = load_line_data(cfg)
    load_data = load_bus_load_data(cfg)
    load_profile = load_profile_data(cfg)

    selected_profile = load_profile.iloc[: cfg.hours_to_run].copy()
    snapshots = pd.to_datetime(selected_profile["Timestamp"])
    daily_profile = pd.Series(
        selected_profile["norm_load"].to_numpy(dtype=float),
        index=snapshots,
        name="norm_load",
    )

    return PowerFlowInputs(
        line_data=line_data,
        load_data=load_data,
        load_profile=load_profile,
        snapshots=pd.DatetimeIndex(snapshots),
        daily_profile=daily_profile,
    )
