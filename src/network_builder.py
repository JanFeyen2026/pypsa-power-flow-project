from __future__ import annotations

import pypsa

from src.config import PowerFlowConfig
from src.data_loader import PowerFlowInputs


def add_buses(network: pypsa.Network, n_buses: int, cfg: PowerFlowConfig) -> None:
    for bus_number in range(1, n_buses + 1):
        network.add("Bus", f"Bus{bus_number}", v_nom=cfg.feeder_kv)


def add_lines(network: pypsa.Network, inputs: PowerFlowInputs, cfg: PowerFlowConfig) -> None:
    """
    Add feeder line segments using physical ohm values from line_data.csv.

    This is the file that needed correction.

    The line data already contains R and X in ohms. PyPSA Line r/x values
    should be supplied in ohms in this direct Line setup. Dividing by Zbase
    makes the feeder impedance artificially tiny and flattens the voltage plot.
    """
    for _, row in inputs.line_data.iterrows():
        branch_id = int(row["Branch"])
        network.add(
            "Line",
            f"line{branch_id}",
            bus0=f"Bus{int(row['Sending'])}",
            bus1=f"Bus{int(row['Receiving'])}",
            r=float(row["R"]),
            x=float(row["X"]),
        )


def add_loads(network: pypsa.Network, inputs: PowerFlowInputs) -> float:
    load_data = inputs.load_data.copy()
    load_data["P_MW"] = load_data["PL"] * 1e-3
    load_data["Q_MVAr"] = load_data["QL"] * 1e-3

    for _, row in load_data.iterrows():
        node = int(row["Node"])
        network.add(
            "Load",
            f"L{node}",
            bus=f"Bus{node}",
            p_set=float(row["P_MW"]),
            q_set=float(row["Q_MVAr"]),
        )

    return float(load_data["P_MW"].sum())


def add_slack_generator(network: pypsa.Network, total_load_mw: float, cfg: PowerFlowConfig) -> None:
    network.add(
        "Generator",
        cfg.slack_generator_name,
        bus=cfg.slack_bus,
        p_set=total_load_mw,
        control="Slack",
        v_set_pu=1.0,
    )


def build_network(inputs: PowerFlowInputs, cfg: PowerFlowConfig) -> pypsa.Network:
    """Build the PyPSA network from validated feeder inputs."""
    network = pypsa.Network()
    network.sn_mva = cfg.sbase_mva
    network.set_snapshots(inputs.snapshots)

    n_buses_from_loads = int(inputs.load_data["Node"].max())
    n_buses_from_lines = int(inputs.line_data[["Sending", "Receiving"]].to_numpy().max())
    n_buses = max(n_buses_from_loads, n_buses_from_lines)

    add_buses(network, n_buses, cfg)
    add_lines(network, inputs, cfg)
    total_load_mw = add_loads(network, inputs)
    add_slack_generator(network, total_load_mw, cfg)

    return network
