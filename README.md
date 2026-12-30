# VEYRA SYSTEMS

**Intelligence in every signal.**

VEYRA SYSTEMS is a branded industrial telemetry workspace built on the existing SmartSense Python simulator. It presents simulated machine readings, historical trends and demo alerts through a Streamlit dashboard.

## Features

- Command Center with latest readings, a compact single-device status overview and a demo health gauge
- Sensor analytics with interactive Plotly charts and summary statistics
- Alert center and searchable data explorer with filtered CSV export
- Midnight, Dark and Light appearances
- Configurable dashboard refresh (off, 5, 15, 30 or 60 seconds) and session preferences for time window and recent events
- CSV-based simulation and automated alert logic tests

## Installation

Use Python 3.12 or later. From the repository directory, create and activate a virtual environment, then install the existing dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate with `source .venv/bin/activate`.

## Usage

Generate ten simulated readings and launch the dashboard.

```bash
python main.py
python -m streamlit run dashboard.py
```

Open the local address printed by Streamlit. Use the sidebar to navigate, filter readings and change appearance or refresh settings. Refresh reads the CSV again. Run `python main.py` again to append more simulated readings. The simulator does not run continuously.

For the original command-line analysis and plots, run `python analyze.py`. Run tests with `python -m pytest -v`.

## Technology stack

Python, Streamlit, Pandas, Plotly, Matplotlib, CSV and pytest. The simulator, data processing, alert rules and core views originate from SmartSense.

## Screenshots

![VEYRA SYSTEMS Command Center](dashboard.png)

The original interface is retained in [upstream-dashboard.png](upstream-dashboard.png) for reference.

## Roadmap

- Explore configurable demo thresholds.
- Evaluate validated datasets before adding predictive maintenance.

## Credits and licence

Based on the supplied SmartSense project. Its original README describes a learning project for Python and industrial IoT. VEYRA SYSTEMS adds the visual identity, appearance controls, refresh settings and compact status overview while retaining the upstream simulator and monitoring workflows.

The supplied archive contained no standalone licence file or explicit licence grant. Confirm the upstream licence and required attribution with the original project before redistribution. Retain any applicable upstream notices when adding the licence.

**Simulation notice:** Thresholds and the health index are illustrative and are not certified industrial safety limits or validated health assessments.
