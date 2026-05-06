# Quickstart

## 1. Open a terminal in the project folder

```powershell
cd path\to\pypsa_project
```

You should see:

```text
run_profile_pf.py
pypsa_power_flow_notebook.ipynb
data/
src/
```

## 2. Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Install requirements

```powershell
pip install -r requirements.txt
```

## 4. Run the script

```powershell
python run_profile_pf.py
```

Expected outputs:

```text
outputs/voltage_profiles.csv
outputs/voltage_summary.csv
outputs/voltage_profiles_vs_bus_all_hours.png
outputs/hourly_voltage_profiles/voltage_profile_hour_00.png
...
outputs/hourly_voltage_profiles/voltage_profile_hour_23.png
```

## 5. Run the notebook

Open:

```text
pypsa_power_flow_notebook.ipynb
```

Run all cells top to bottom.

The notebook shows the same analysis in a more readable form, including all hourly graphs.

## 6. Change configuration

In the notebook, edit the configuration cell:

```python
cfg = PowerFlowConfig(
    hours_to_run=24,
    feeder_kv=11.0,
    sbase_mva=1.0,
    show_plot=False,
)
```

Examples:

```python
cfg = PowerFlowConfig(hours_to_run=12)
cfg = PowerFlowConfig(voltage_lower_reference=0.97, voltage_upper_reference=1.03)
```

## 7. Clean generated outputs

To clear generated outputs while keeping the folder:

```powershell
Remove-Item outputs\*.csv -Force -ErrorAction SilentlyContinue
Remove-Item outputs\*.png -Force -ErrorAction SilentlyContinue
Remove-Item outputs\hourly_voltage_profiles -Recurse -Force -ErrorAction SilentlyContinue
```
