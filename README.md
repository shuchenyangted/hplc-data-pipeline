# HPLC Data Analysis Pipeline

Automated processing, calibration, and QC reporting for Agilent HPLC data.  
Built for supplement formulation R&D — processes ChemStation-exported PDF/CSV data into publication-ready calibration curves and QC reports.

## Features

- **Calibration Curve** — Linear regression with LOD/LOQ calculation (3.3σ / 10σ method)
- **QC Statistics** — %RSD, accuracy, precision, system suitability
- **Publication-Ready Figures** — Matplotlib-based calibration plot, residual analysis, QC bar charts
- **Automated PDF Report** — Full report generated via WeasyPrint, ready for review or submission
- **Batch-Safe** — Processes multiple injection PDFs in one run

## Quick Start

```bash
pip install -r requirements.txt
python -m hplc_analysis.run
```

## Project Structure

```
hplc-data-pipeline/
├── hplc_analysis/
│   ├── __init__.py
│   ├── run.py              # Main entry point
│   ├── calibration.py       # Calibration curve fitting & statistics
│   ├── qc_stats.py          # QC metrics (RSD, precision, accuracy)
│   ├── visualization.py     # Matplotlib figures
│   └── report.py            # WeasyPrint PDF generation
├── data/
│   └── sample_data.py       # Example HPLC data
├── requirements.txt
├── setup.py
└── README.md
```

## Example Output

Runs on sample data and produces:

- Calibration curve with regression equation, R², LOD, LOQ
- QC replicate precision analysis
- System suitability summary table
- Complete PDF report

## Dependencies

- Python 3.9+
- NumPy, SciPy, Matplotlib
- WeasyPrint (for PDF generation)

## Use Case

Built for analytical chemists and R&D scientists who need to:
- Go from instrument export → validated calibration → QC report in minutes
- Replace manual Excel workflows with a reproducible Python pipeline
- Produce consistent, audit-ready documentation

## Author

Shuchen (Ted) Yang  
3H Pharmaceuticals R&D
