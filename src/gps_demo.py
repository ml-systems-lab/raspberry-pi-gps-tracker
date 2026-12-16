"""Independent GPS sentence parsing demo using synthetic NMEA GGA data.

No hardware or original academic project source is required.
"""
import argparse
import csv
from dataclasses import dataclass, asdict
from pathlib import Path
import sys


@dataclass
class Fix:
    utc: str
    latitude: float
    longitude: float
    quality: int
    satellites: int
    altitude_m: float | None


def checksum(payload):
    result = 0
    for char in payload:
        result ^= ord(char)
    return f"{result:02X}"


def coordinate(value, direction, degree_digits):
    valid_directions = ("N", "S") if degree_digits == 2 else ("E", "W")
    if direction not in valid_directions:
        raise ValueError("invalid hemisphere")
    if len(value.partition(".")[0]) != degree_digits + 2:
        raise ValueError("invalid coordinate length")
    degrees, minutes = int(value[:degree_digits]), float(value[degree_digits:])
    limit = 90 if degree_digits == 2 else 180
    if not 0 <= minutes < 60 or not 0 <= degrees <= limit or (degrees == limit and minutes):
        raise ValueError("coordinate outside valid range")
    coord = degrees + minutes / 60
    return round(-coord if direction in ("S", "W") else coord, 6)


def parse_gga(line):
    line = line.strip()
    if not line.startswith("$") or "*" not in line:
        raise ValueError("missing sentence framing")
    body, _, given = line[1:].rpartition("*")
    if checksum(body) != given.upper():
        raise ValueError("checksum mismatch")
    parts = body.split(",")
    if not parts[0].endswith("GGA"):
        return None
    if len(parts) < 11:
        raise ValueError("incomplete GGA sentence")
    quality = int(parts[6])
    if quality <= 0:
        return None
    if parts[9] and parts[10] != "M":
        raise ValueError("altitude is not in meters")
    return Fix(parts[1], coordinate(parts[2], parts[3], 2),
               coordinate(parts[4], parts[5], 3), quality, int(parts[7]),
               float(parts[9]) if parts[9] else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--csv", type=Path, help="optional CSV output; use only synthetic or sanitized data")
    args = parser.parse_args()
    fixes, rejected, skipped = [], 0, 0
    with args.input.open() as source:
        for number, line in enumerate(source, 1):
            if not line.strip():
                continue
            try:
                fix = parse_gga(line)
                if fix is not None:
                    fixes.append(fix)
                else:
                    skipped += 1
            except ValueError as exc:
                rejected += 1
                print(f"Line {number}: rejected ({exc})", file=sys.stderr)
    if args.csv:
        with args.csv.open("w", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(Fix.__annotations__))
            writer.writeheader()
            writer.writerows(asdict(fix) for fix in fixes)
    print(f"Accepted fixes: {len(fixes)} | skipped/no-fix: {skipped} | invalid: {rejected}")
    return 0 if fixes else 1


if __name__ == "__main__":
    sys.exit(main())
