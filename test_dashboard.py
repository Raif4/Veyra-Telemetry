import shutil
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_views_and_preferences(tmp_path):
    """Exercise the inherited views using an isolated simulated history."""
    shutil.copy(Path(__file__).with_name("dashboard.py"), tmp_path / "dashboard.py")
    (tmp_path / "sensor_readings.csv").write_text(
        "Timestamp,Temperature_C,Vibration_mm_s,Current_A,Status\n"
        "2026-01-01 10:00:00,50,2,5,WITHIN DEMO LIMITS\n"
        "2026-01-01 10:01:00,75,6,8,HIGH TEMPERATURE | HIGH VIBRATION\n",
        encoding="utf-8",
    )
    app = AppTest.from_file(str(tmp_path / "dashboard.py"), default_timeout=30).run()
    assert not app.exception
    for theme in ("Light", "Dark", "Midnight"):
        next(widget for widget in app.selectbox if widget.label == "Appearance").select(theme)
        app.run()
        assert not app.exception
    next(widget for widget in app.selectbox if widget.label == "Refresh interval").select("Off")
    app.run()
    for view in ("Sensor analytics", "Alert center", "Data explorer", "Overview"):
        next(widget for widget in app.radio if widget.label == "Navigate").set_value(view)
        app.run()
        assert not app.exception
