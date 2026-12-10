"""Regression checks against dist/plate-8.ics; run after npm run generate."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "2026-10-01": False,  # National Day
    "2026-12-24": True,   # Last ordinary Thursday in the old rotation
    "2026-12-31": False,  # New rotation uses Fridays
    "2027-01-01": False,  # New Year's Day (also the recurrence's DTSTART)
    "2027-01-08": True,   # First ordinary Friday in the new rotation
    "2027-02-05": False,  # Spring Festival
    "2027-02-12": False,  # Spring Festival
    "2027-02-14": False,  # Weekend make-up workday
    "2027-02-19": True,
    "2027-03-26": True,
}


class HolidayRegression(unittest.TestCase):
    def test_alert_entry_points(self):
        # Pin both entry points to the local candidate feed; never send an alert.
        with tempfile.TemporaryDirectory() as temp:
            Path(temp, "sitecustomize.py").write_text(
                "import os, urllib.request\n"
                "urllib.request.urlopen = lambda *a, **kw: open(os.environ['TEST_ICS'], 'rb')\n",
                encoding="utf-8",
            )
            env = dict(os.environ, TEST_ICS=str(ROOT / "dist/plate-8.ics"), PYTHONPATH=temp)
            for date, restricted in CASES.items():
                with self.subTest(date=date):
                    mac = subprocess.run(
                        [sys.executable, "scripts/check_limit_today.py", "--dry-run", "--test", date],
                        cwd=ROOT, env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(mac.returncode, 0 if restricted else 1, mac.stderr)
                    self.assertIn(date, mac.stdout)
                    self.assertIn("是限行日" if restricted else "不是限行日", mac.stdout)
                    shortcut = subprocess.run(
                        ["bash", "scripts/limit_check_for_shortcuts.sh", "--test", date],
                        cwd=ROOT, env=env, capture_output=True, text=True, check=True,
                    )
                    self.assertEqual(shortcut.stdout.strip(), "YES" if restricted else "NO")


if __name__ == "__main__":
    unittest.main()
