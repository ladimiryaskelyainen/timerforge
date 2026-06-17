import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from render import RenderError, render_service, render_timer, render_units, write_units
from spec import JobSpec


def make_spec(**overrides):
    values = {
        "name": "dns-refresh",
        "description": "Refresh DNS zone records",
        "command": "/usr/local/bin/dns-refresh --zone internal",
        "schedule": "*-*-* 03:30:00",
        "user": "dns",
        "working_directory": "/var/lib/dns",
        "timeout": "600",
        "persistent": True,
    }
    values.update(overrides)
    return JobSpec(**values)


class RenderServiceTest(unittest.TestCase):
    def test_service_header_and_exec(self):
        text = render_service(make_spec())
        self.assertIn("[Service]\n", text)
        self.assertIn("Type=oneshot", text)
        self.assertIn("ExecStart=/usr/local/bin/dns-refresh --zone internal", text)
        self.assertIn("User=dns", text)
        self.assertIn("WorkingDirectory=/var/lib/dns", text)

    def test_optional_keys_are_skipped(self):
        text = render_service(make_spec(user="", working_directory=""))
        self.assertNotIn("User=", text)
        self.assertNotIn("WorkingDirectory=", text)

    def test_multiline_value_is_rejected(self):
        with self.assertRaises(RenderError):
            render_service(make_spec(description="line one\nline two"))


class RenderTimerTest(unittest.TestCase):
    def test_timer_points_at_service(self):
        text = render_timer(make_spec())
        self.assertIn("OnCalendar=*-*-* 03:30:00", text)
        self.assertIn("Unit=dns-refresh.service", text)
        self.assertIn("Persistent=true", text)
        self.assertIn("WantedBy=timers.target", text)

    def test_persistent_off(self):
        text = render_timer(make_spec(persistent=False))
        self.assertIn("Persistent=false", text)


class WriteUnitsTest(unittest.TestCase):
    def test_files_are_written(self):
        spec = make_spec()
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_units(spec, Path(tmp) / "units")
            names = sorted(path.name for path in paths)
            self.assertEqual(names, ["dns-refresh.service", "dns-refresh.timer"])
            self.assertTrue(all(path.exists() for path in paths))

    def test_units_mapping_has_two_entries(self):
        self.assertEqual(len(render_units(make_spec())), 2)


if __name__ == "__main__":
    unittest.main()
