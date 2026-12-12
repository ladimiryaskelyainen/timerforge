import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spec import SpecError, parse_spec

SPEC = """[job]
name = dns-refresh
description = Refresh DNS zone records
command = /usr/local/bin/dns-refresh --zone internal
schedule = *-*-* 03:30:00
user = dns
working_directory = /var/lib/dns
timeout = 600
"""


class ParseSpecTest(unittest.TestCase):
    def test_fields_are_read(self):
        spec = parse_spec(SPEC)
        self.assertEqual(spec.name, "dns-refresh")
        self.assertEqual(spec.command, "/usr/local/bin/dns-refresh --zone internal")
        self.assertEqual(spec.schedule, "*-*-* 03:30:00")
        self.assertEqual(spec.user, "dns")
        self.assertEqual(spec.timeout, "600")

    def test_unit_names_follow_job_name(self):
        spec = parse_spec(SPEC)
        self.assertEqual(spec.service_name, "dns-refresh.service")
        self.assertEqual(spec.timer_name, "dns-refresh.timer")

    def test_defaults(self):
        spec = parse_spec("[job]\nname = zone-pull\ncommand = /bin/true\nschedule = daily\n")
        self.assertEqual(spec.description, "zone-pull job")
        self.assertEqual(spec.timeout, "300")
        self.assertTrue(spec.persistent)
        self.assertEqual(spec.user, "")

    def test_persistent_can_be_turned_off(self):
        spec = parse_spec(
            "[job]\nname = zone-pull\ncommand = /bin/true\nschedule = daily\npersistent = no\n"
        )
        self.assertFalse(spec.persistent)

    def test_invalid_name_is_rejected(self):
        with self.assertRaises(SpecError):
            parse_spec("[job]\nname = DNS_Refresh\ncommand = /bin/true\nschedule = daily\n")

    def test_missing_command_is_rejected(self):
        with self.assertRaises(SpecError):
            parse_spec("[job]\nname = zone-pull\nschedule = daily\n")

    def test_missing_section_is_rejected(self):
        with self.assertRaises(SpecError):
            parse_spec("name = zone-pull\n")

    def test_bad_persistent_value_is_rejected(self):
        with self.assertRaises(SpecError):
            parse_spec(
                "[job]\nname = zone-pull\ncommand = /bin/true\nschedule = daily\npersistent = sometimes\n"
            )


if __name__ == "__main__":
    unittest.main()
