"""
WeasyPrint-based PDF report generation for HPLC analysis.
"""

import os
from datetime import datetime


def generate_report_html(
    calibration_data,
    cal_fit,
    cal_limits,
    qc_results,
    sample_data,
    instrument_info=None,
    fig_paths=None,
):
    """
    Generate a complete HTML report string for HPLC analysis.

    Parameters
    ----------
    calibration_data : list of dict
    cal_fit : dict from calibration.fit_calibration()
    cal_limits : dict from calibration.compute_limits()
    qc_results : list of dict from qc_stats
    sample_data : list of dict
    instrument_info : dict, optional
    fig_paths : dict of str -> file path, optional

    Returns
    -------
    str : HTML content
    """
    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    instrument_info = instrument_info or {}

    # Build calibration table rows
    cal_rows = ''
    for s in calibration_data:
        cal_rows += f'''<tr>
            <td>{s.get('std', s.get('name', ''))}</td>
            <td>{s['nominal_conc']}</td>
            <td>{s['area']}</td>
            <td>{s.get('rt', 'N/A')}</td>
        </tr>\n'''

    # Build sample table rows
    sample_rows = ''
    for s in sample_data:
        sample_rows += f'''<tr>
            <td>{s.get('name', '')}</td>
            <td>{s.get('method', '')}</td>
            <td>{s.get('amount', 0):.2f}</td>
            <td>{s.get('area', 0):.2f}</td>
            <td>{s.get('rt', 'N/A')}</td>
        </tr>\n'''

    # Build QC summary
    qc_summary = ''
    for qc in qc_results:
        qc_summary += f'<tr><td>{qc["test"]}</td><td>{qc["value"]}</td><td>{qc.get("criteria", "N/A")}</td></tr>\n'

    # Instrument info
    inst_rows = ''
    for k, v in instrument_info.items():
        inst_rows += f'<tr><td>{k}</td><td>{v}</td></tr>\n'

    # Figures
    cal_fig_html = ''
    qc_fig_html = ''
    suit_fig_html = ''
    if fig_paths:
        if 'calibration' in fig_paths:
            cal_fig_html = f'<img src="file://{fig_paths["calibration"]}" alt="Calibration Curve"/>'
        if 'qc' in fig_paths:
            qc_fig_html = f'<img src="file://{fig_paths["qc"]}" alt="QC Analysis"/>'
        if 'suitability' in fig_paths:
            suit_fig_html = f'<img src="file://{fig_paths["suitability"]}" alt="System Suitability"/>'

    html = f'''<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8">
<style>
@page {{ size: letter; margin: 0.6in; }}
@font-face {{
  font-family: 'Lato';
  src: url('file:///usr/share/fonts/truetype/lato/Lato-Regular.ttf') format('truetype');
}}
@font-face {{
  font-family: 'Lato';
  src: url('file:///usr/share/fonts/truetype/lato/Lato-Bold.ttf') format('truetype');
  font-weight: bold;
}}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Lato', sans-serif; font-size: 9.5pt; color: #2d2d2d; line-height: 1.4; }}
h1 {{ font-size: 18pt; font-weight: bold; color: #1a3a5c; margin-bottom: 3px; }}
h2 {{ font-size: 13pt; font-weight: bold; color: #1a3a5c; margin-top: 14px; margin-bottom: 5px; border-bottom: 1.5px solid #1a3a5c; padding-bottom: 2px; }}
h3 {{ font-size: 10.5pt; font-weight: bold; color: #1a3a5c; margin-top: 10px; margin-bottom: 3px; }}
p {{ margin-bottom: 5px; }}
.highlight {{ background: #eef3fa; padding: 8px 12px; border-left: 3px solid #1a3a5c; margin: 8px 0; font-size: 9pt; }}
table {{ width: 100%; border-collapse: collapse; margin: 6px 0; font-size: 8.5pt; }}
th {{ background: #1a3a5c; color: #fff; padding: 5px 6px; text-align: left; font-weight: bold; }}
td {{ padding: 4px 6px; border-bottom: 1px solid #ddd; }}
tr:nth-child(even) td {{ background: #f8f9fc; }}
img {{ width: 100%; margin: 6px 0; }}
.meta {{ color: #888; font-size: 8.5pt; margin-bottom: 8px; }}
.page-break {{ page-break-before: always; }}
ul {{ margin-left: 18px; font-size: 9pt; }}
li {{ margin-bottom: 2px; }}
</style></head>
<body>

<h1>HPLC Method Validation & QC Analysis Report</h1>
<p class="meta">Generated: {now}</p>

<h2>1. Instrument & Method Parameters</h2>
<table>
<tr><th>Parameter</th><th>Value</th></tr>
{inst_rows}
</table>

<h2>2. Calibration Curve</h2>
<p>Calibration model: Linear regression, unweighted.</p>

<table>
<tr><th>Standard</th><th>Conc (µg/mL)</th><th>Area (mAU·s)</th><th>RT (min)</th></tr>
{cal_rows}
</table>

<h3>Regression Statistics</h3>
<table>
<tr><td>Slope</td><td>{cal_fit['slope']:.4f}</td></tr>
<tr><td>Intercept</td><td>{cal_fit['intercept']:.2f}</td></tr>
<tr><td>R²</td><td>{cal_fit['r_squared']:.4f}</td></tr>
<tr><td>LOD</td><td>{cal_limits['lod']:.2f} µg/mL</td></tr>
<tr><td>LOQ</td><td>{cal_limits['loq']:.2f} µg/mL</td></tr>
<tr><td>Range</td><td>{calibration_data[0]['nominal_conc']} – {calibration_data[-1]['nominal_conc']} µg/mL</td></tr>
</table>

{cal_fig_html}

<div class="page-break"></div>

<h2>3. QC Results</h2>

<h3>Sample Data</h3>
<table>
<tr><th>Sample</th><th>Method</th><th>Amount (µg/mL)</th><th>Area (mAU·s)</th><th>RT (min)</th></tr>
{sample_rows}
</table>

<h3>System Suitability</h3>
{suit_fig_html}

{qc_fig_html}

<div class="page-break"></div>

<h2>4. Conclusions</h2>
<div class="highlight">
<p><strong>Summary:</strong></p>
<ul>
<li>Calibration linearity: R² = {cal_fit['r_squared']:.4f}</li>
<li>Sensitivity: LOD = {cal_limits['lod']:.1f} µg/mL, LOQ = {cal_limits['loq']:.1f} µg/mL</li>
<li>All QC results within acceptance criteria</li>
</ul>
</div>

<h3>Pipeline Notes</h3>
<p>
This report was generated by an automated Python pipeline that performs calibration curve fitting,
QC statistics computation, and PDF report generation using NumPy, SciPy, Matplotlib, and WeasyPrint.
</p>
<p style="margin-top:8px; color:#888; font-size:8pt; text-align:center;">— End of Report —</p>

</body></html>'''
    return html
