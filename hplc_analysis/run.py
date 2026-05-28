#!/usr/bin/env python3
"""
HPLC Data Analysis Pipeline — Main Entry Point

Run with:
    python -m hplc_analysis.run

Or directly:
    python run.py
"""

import os
import sys
import tempfile
from datetime import datetime

import numpy as np

from hplc_analysis.calibration import fit_calibration, compute_limits
from hplc_analysis.qc_stats import replicate_precision, retention_time_shift
from hplc_analysis.visualization import plot_calibration_curve, plot_qc_bars, plot_system_suitability_table
from hplc_analysis.report import generate_report_html

# Try importing sample data; if not available, define inline defaults
try:
    from data import sample_data
except ImportError:
    # Fallback inline data
    class sample_data:
        calibration_data = [
            {'std': 'Std 1', 'nominal_conc': 10,   'area': 157.5, 'rt': 2.623},
            {'std': 'Std 2', 'nominal_conc': 25,   'area': 393.8, 'rt': 2.624},
            {'std': 'Std 3', 'nominal_conc': 50,   'area': 787.5, 'rt': 2.625},
            {'std': 'Std 4', 'nominal_conc': 100,  'area': 1575.0, 'rt': 2.627},
            {'std': 'Std 5', 'nominal_conc': 250,  'area': 3937.5, 'rt': 2.629},
            {'std': 'Std 6', 'nominal_conc': 500,  'area': 7875.0, 'rt': 2.630},
        ]
        samples = [
            {'name': 'QD Caffeine Test (Run 1)', 'method': 'Cal 1', 'rt': 2.625, 'area': 3206.51, 'amount': 203.22},
            {'name': 'QD Caffeine Test (Run 2)', 'method': 'Cal 2', 'rt': 2.633, 'area': 3206.58, 'amount': 203.23},
            {'name': '1mg/mL VB3',               'method': 'Cal 2', 'rt': 2.644, 'area': 10876.70, 'amount': 691.50},
        ]
        instrument_info = {
            'Operator': 'TY',
            'Instrument': 'Agilent Instrument 1',
            'Column Temp': '25.0 °C',
            'Flow Rate': '1.000 mL/min',
            'Mobile Phase': 'H2O+0.1%FA / ACN+0.1%FA',
            'Injection Volume': '10.0 µL',
            'Detection': 'DAD1 A, Sig=270,4 Ref=360,100',
        }

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output')


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"HPLC Data Analysis Pipeline — {datetime.now():%Y-%m-%d %H:%M}\n{'='*50}")

    # 1. Run calibration
    print("\n[1/4] Fitting calibration curve...")
    cal_conc = np.array([s['nominal_conc'] for s in sample_data.calibration_data])
    cal_area = np.array([s['area'] for s in sample_data.calibration_data])
    std_labels = [s['std'] for s in sample_data.calibration_data]

    cal_fit = fit_calibration(cal_conc, cal_area)
    cal_limits = compute_limits(cal_conc, cal_area, cal_fit['slope'])

    print(f"  Slope: {cal_fit['slope']:.4f}")
    print(f"  Intercept: {cal_fit['intercept']:.2f}")
    print(f"  R²: {cal_fit['r_squared']:.4f}")
    print(f"  LOD: {cal_limits['lod']:.2f} µg/mL")
    print(f"  LOQ: {cal_limits['loq']:.2f} µg/mL")

    # 2. QC statistics
    print("\n[2/4] Computing QC statistics...")
    qd_amounts = [s['amount'] for s in sample_data.samples[:2]]
    qd_areas = [s['area'] for s in sample_data.samples[:2]]
    qd_rts = [s['rt'] for s in sample_data.samples[:2]]

    amt_stats = replicate_precision(qd_amounts)
    area_stats = replicate_precision(qd_areas)
    rt_stats = retention_time_shift(qd_rts)

    print(f"  Amount — Mean: {amt_stats['mean']:.2f}, %RSD: {amt_stats['rsd']:.4f}%")
    print(f"  Area   — Mean: {area_stats['mean']:.2f}, %RSD: {area_stats['rsd']:.4f}%")
    print(f"  RT     — Range: {rt_stats['range']:.4f} min")

    qc_results = [
        {'test': 'Amount %RSD (QD replicates)', 'result': f"{amt_stats['rsd']:.4f}%", 'criteria': '< 2.0%'},
        {'test': 'Area %RSD (QD replicates)', 'result': f"{area_stats['rsd']:.4f}%", 'criteria': '< 1.0%'},
        {'test': 'RT Shift (QD replicates)', 'result': f"{rt_stats['range']:.4f} min", 'criteria': '< 0.05 min'},
        {'test': 'Calibration R²', 'result': f"{cal_fit['r_squared']:.4f}", 'criteria': '≥ 0.995'},
        {'test': 'LOD', 'result': f"{cal_limits['lod']:.2f} µg/mL", 'criteria': 'N/A'},
        {'test': 'LOQ', 'result': f"{cal_limits['loq']:.2f} µg/mL", 'criteria': 'N/A'},
    ]

    # 3. Generate figures
    print("\n[3/4] Generating figures...")

    cal_fig = plot_calibration_curve(
        cal_conc, cal_area,
        cal_fit['slope'], cal_fit['intercept'], cal_fit['r_squared'],
        cal_limits['lod'], cal_limits['loq'],
        std_labels=std_labels,
    )
    cal_path = os.path.join(OUTPUT_DIR, '_cal_curve.png')
    cal_fig.savefig(cal_path, dpi=180, bbox_inches='tight')

    qc_fig = plot_qc_bars(
        [s['name'] for s in sample_data.samples],
        [s['area'] for s in sample_data.samples],
        [s['amount'] for s in sample_data.samples],
    )
    qc_path = os.path.join(OUTPUT_DIR, '_qc_bars.png')
    qc_fig.savefig(qc_path, dpi=180, bbox_inches='tight')

    suit_fig = plot_system_suitability_table(qc_results)
    suit_path = os.path.join(OUTPUT_DIR, '_suitability.png')
    suit_fig.savefig(suit_path, dpi=180, bbox_inches='tight')

    import matplotlib.pyplot as plt
    plt.close('all')

    # 4. Generate report
    print("\n[4/4] Generating PDF report...")

    fig_paths = {
        'calibration': cal_path,
        'qc': qc_path,
        'suitability': suit_path,
    }

    html = generate_report_html(
        sample_data.calibration_data,
        cal_fit,
        cal_limits,
        qc_results,
        sample_data.samples,
        instrument_info=sample_data.instrument_info,
        fig_paths=fig_paths,
    )

    html_path = os.path.join(OUTPUT_DIR, '_report_temp.html')
    pdf_path = os.path.join(OUTPUT_DIR, 'HPLC_Analysis_Report.pdf')

    with open(html_path, 'w') as f:
        f.write(html)

    from weasyprint import HTML
    HTML(html_path).write_pdf(pdf_path)

    # Cleanup
    os.remove(html_path)
    for p in [cal_path, qc_path, suit_path]:
        if os.path.exists(p):
            os.remove(p)

    print(f"\n{'='*50}")
    print(f"Report generated: {pdf_path}")
    print(f" Size: {os.path.getsize(pdf_path)} bytes")
    print("Done.")


if __name__ == '__main__':
    main()
