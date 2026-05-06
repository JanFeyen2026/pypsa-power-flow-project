# PyPSA 24-Hour Feeder Power Flow

This project runs a 24-hour power-flow study on a small radial distribution feeder using PyPSA.

The project builds a feeder network from CSV input files, applies an hourly normalized load profile, runs power flow, and produces voltage-profile results across all buses and hours.

## Project goal

The main goal is to understand how bus voltage changes across a feeder as load varies over a 24-hour period.

The project preserves the original detailed graph output:

```text
24 individual hourly voltage-profile graphs
+ 1 aggregate all-hours voltage-profile graph
= 25 main voltage graph outputs
```

## Main modeling correction

The important correction is in:

```text
src/network_builder.py
```

The input file `line_data.csv` already provides line resistance and reactance values as physical ohm values:

```text
R, X
```

For this direct PyPSA `Line` setup, the line `r` and `x` values should be passed to PyPSA in ohms.

Correct logic:

```python
r=float(row["R"])
x=float(row["X"])
```

The earlier per-unit conversion made the line impedance too small, which caused the voltage-profile plot to look artificially flat near 1.0 p.u.

## Project structure

```text
pypsa_project/
│
├── run_profile_pf.py
├── pypsa_power_flow_notebook.ipynb
├── requirements.txt
├── README.md
├── QUICKSTART.md
├── .gitignore
│
├── data/
│   ├── line_data.csv
│   ├── load_data.csv
│   └── load_profile.csv
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── network_builder.py
│   ├── simulation.py
│   └── plotting.py
│
└── outputs/
    └── .gitkeep
```

## Input files

### `data/line_data.csv`

Defines the feeder branches:

```text
Branch
Sending bus
Receiving bus
Resistance R
Reactance X
```

### `data/load_data.csv`

Defines each bus load:

```text
Node
PL = active power load in kW
QL = reactive power load in kVAr
```

### `data/load_profile.csv`

Defines the normalized 24-hour load pattern:

```text
Timestamp
norm_load
```

## Main outputs

After running the script or notebook, the project produces:

```text
outputs/voltage_profiles.csv
outputs/voltage_summary.csv
outputs/voltage_profiles_vs_bus_all_hours.png
outputs/hourly_voltage_profiles/voltage_profile_hour_00.png
...
outputs/hourly_voltage_profiles/voltage_profile_hour_23.png
```

The notebook also creates:

```text
outputs/load_profile_vs_min_voltage.png
```

## Notebook

The notebook version is:

```text
pypsa_power_flow_notebook.ipynb
```

It gives a readable step-by-step walkthrough:

```text
1. load and inspect input data
2. review configuration
3. explain the line-impedance issue
4. build the network
5. run the 24-hour power flow
6. show the aggregate graph
7. show all 24 hourly graphs
8. save all graph outputs
9. compare load profile against minimum bus voltage
```

## Future work

Possible extensions:

```text
- Compare multiple feeder loading scenarios.
- Add solar generation or distributed energy resources.
- Add voltage-regulation devices such as capacitor banks or tap changers.
- Run sensitivity studies by increasing or decreasing load levels.
- Extend from 24 hours to a full-year load profile.
- Add voltage-violation detection and automated reporting.
- Compare radial vs meshed feeder structures.
- Add line-loading and loss analysis, not only voltage analysis.
```

## Notes

This is an educational project, not a utility-grade feeder study. The model is useful for learning power-flow behavior, data-driven load scaling, and voltage-drop interpretation.
