import os
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


class DashboardTest(unittest.TestCase):
    def test_sample_dashboard_displays_measured_counts(self):
        dashboard = AppTest.from_file(str(ROOT / "app.py")).run()
        self.assertFalse(dashboard.exception)
        self.assertEqual({item.label: item.value for item in dashboard.metric}, {
            "Toplam Log": "3",
            "Tespit Edilen Anomali": "2",
            "Kritik Alarmlar (Brute Force)": "1",
            "Filtrelenen kayıt": "2",
        })

    def test_missing_data_is_explained(self):
        missing = ROOT / "examples" / "absent.csv"
        with patch.dict(os.environ, {"SENTINEL_LOGS_PATH": str(missing)}):
            dashboard = AppTest.from_file(str(ROOT / "app.py")).run()
        self.assertFalse(dashboard.exception)
        self.assertIn("Log dosyası okunamadı", dashboard.error[0].value)
