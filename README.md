# Raspberry Pi GPS Tracking System

An academic hardware integration project based on a Raspberry Pi running Ubuntu Linux and GPS tracking hardware. The repository includes a conceptual description of the original college project and a separate, reproducible software reconstruction demo using synthetic GPS sentences.

## Original academic project

| Component | Confirmed technology |
|---|---|
| Computing platform | Raspberry Pi |
| Operating system | Ubuntu Linux |
| Application | GPS location tracking |

![Conceptual architecture](docs/concept.png)

The original hardware model, connection method, software stack and source files were not recovered. The diagram is conceptual and is not an original project photograph.

## Independent reconstruction — NMEA sentence parser

A standalone Python demonstration illustrates one method of processing GPS receiver data. This is new portfolio demonstration code, not recovered academic source or evidence that the original device used NMEA GGA.

The parser validates sentence checksums, decodes GGA location fixes, converts degrees/minutes into decimal coordinates, handles southern/western hemispheres, skips sentences without a fix, and optionally exports a CSV.

### Demonstration results

| Test | Observed result |
|---|---|
| Known NMEA checksum | Pass |
| Synthetic north/east coordinate | Pass |
| South/west coordinate sign | Pass |
| No-fix sentence | Pass |
| Invalid checksum | Pass |
| Invalid coordinate bounds and hemisphere | Pass |

**6/6 automated tests passed.** Processing the included four synthetic sentences accepted two fixes, skipped one no-fix entry, and rejected one invalid checksum.

- [Test output](evidence/demo-test-results.txt)
- [Synthetic example output](evidence/synthetic-fixes.csv)
- [Original project documentation notes](docs/reconstruction.md)

No hardware receiver was connected during this demo. The sample coordinates and timestamps are synthetic and do not represent anyone's real location.

## Running the demonstration

Python 3.10+; no third-party packages or GPS receiver required.

```bash
python tests/test_gps_demo.py
python src/gps_demo.py data/synthetic-gga.txt --csv demo-fixes.csv
```

The demo runs on Python-capable systems including Ubuntu. Original hardware-level verification remains separate.
