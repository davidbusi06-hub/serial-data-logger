# Serial Data Logger

A small Python project that loads sensor-style data, applies a basic calibration offset, exports cleaned CSV output, and plots raw vs. calibrated values.

## Why this project matters
This is a lightweight stand-in for a real sensor logging workflow. It demonstrates data capture, calibration, validation, and troubleshooting skills that map well to hardware/test roles.

## Files
- `logger.py` - main script.
- `sample_data.csv` - example CSV input.
- `serial_sample.txt` - example serial-style input.
- `logged_output.csv` - generated output file.
- `calibration_plot.png` - generated plot.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install matplotlib
python3 logger.py
```

## Try serial-style input
```bash
python3 logger.py serial_sample.txt
```

## What it does
- Loads values from CSV or a plain text data stream.
- Computes a simple calibration baseline.
- Writes calibrated output to a new CSV.
- Saves a plot comparing raw and calibrated values.