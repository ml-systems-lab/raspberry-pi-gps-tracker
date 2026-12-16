import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gps_demo import checksum, coordinate, parse_gga


def sentence(payload):
    return f"${payload}*{checksum(payload)}"


class TestGpsDemo(unittest.TestCase):
    def test_known_checksum(self):
        self.assertEqual(checksum("GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,"), "47")

    def test_synthetic_north_east(self):
        fix = parse_gga(sentence("GPGGA,000000,0000.600,N,00000.600,E,1,05,1.2,0.0,M,0.0,M,,"))
        self.assertEqual((fix.latitude, fix.longitude), (0.01, 0.01))
        self.assertEqual(fix.satellites, 5)

    def test_south_west(self):
        self.assertEqual(coordinate("0000.600", "S", 2), -0.01)
        self.assertEqual(coordinate("00000.600", "W", 3), -0.01)

    def test_no_fix(self):
        self.assertIsNone(parse_gga(sentence("GPGGA,000000,,,,,0,00,99.9,,M,,M,,")))

    def test_bad_checksum(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            parse_gga("$GPGGA,000000*00")

    def test_bad_coordinates(self):
        for text, direction, digits in [("0060.000", "N", 2), ("9000.100", "N", 2), ("18000.100", "W", 3), ("0000.600", "W", 2)]:
            with self.subTest(text=text, direction=direction):
                with self.assertRaises(ValueError):
                    coordinate(text, direction, digits)


if __name__ == "__main__":
    unittest.main(verbosity=2)
