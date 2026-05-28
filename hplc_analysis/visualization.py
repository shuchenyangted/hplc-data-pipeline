"""
Matplotlib-based visualization for HPLC calibration and QC.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Global style
plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 9,
    'axes.titlesize': 12,
    'axes.labelsize': 10,
    'figure.dpi': 150,
})


def plot_calibration_curve(cal_conc, cal_area, slope, intercept, r_squared, lod, loq, std_labels=None):
    """
    Two-panel figure: calibration curve (left) + residual plot (right).

    Parameters
    ----------
    cal_conc : array-like
    cal_area : array-like
    slope, intercept, r_squared : float
    lod, loq : float
    std_labels : list of str, optional

    Returns
    -------
    matplotlib.figure.Figure
    """
    cal_conc = np.asarray(cal_conc)
    cal_area = np.asarray(cal_area)
    predicted = (cal_area - intercept) / slope
    pct_error = ((cal_conc - predicted) / cal_conc) * 100

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    # --- Left: Calibration curve ---
    ax = axes[0]
    x_range = np.linspace(0, max(cal_conc) * 1.05, 100)
    ax.plot(x_range, slope * x_range + intercept, '--', color='#1a3a5c', lw=1.2,
            label=f'Linear fit (R²={r_squared:.4f})')
    ax.scatter(cal_conc, cal_area, s=50, c='#1a3a5c', zorder=5, edgecolors='white', lw=0.5)

    if std_labels:
        for i, label in enumerate(std_labels):
            ax.annotate(label, (cal_conc[i], cal_area[i]),
                        textcoords="offset points", xytext=(5, 6), fontsize=7, color='#333')

    ax.set_xlabel('Concentration (µg/mL)')
    ax.set_ylabel('Peak Area (mAU·s)')
    ax.set_title('Calibration Curve', fontweight='bold')
    ax.legend(fontsize=8)
    ax.set_xlim(0, max(cal_conc) * 1.08)
    ax.set_ylim(0, max(cal_area) * 1.08)
    ax.grid(True, alpha=0.3)

    eq_text = (f'y = {slope:.2f}x + {intercept:.1f}\n'
               f'R² = {r_squared:.4f}\n'
               f'LOD = {lod:.1f} µg/mL\n'
               f'LOQ = {loq:.1f} µg/mL')
    ax.text(0.95, 0.05, eq_text, transform=ax.transAxes, fontsize=7.5,
            va='bottom', ha='right',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#f0f4f8', alpha=0.8))

    # --- Right: Residuals ---
    ax = axes[1]
    ax.bar(range(len(cal_conc)), pct_error, color='#1a3a5c', width=0.5, edgecolor='white')
    ax.axhline(y=0, color='gray', lw=0.8)
    ax.axhline(y=5, color='red', ls='--', lw=0.6, alpha=0.5)
    ax.axhline(y=-5, color='red', ls='--', lw=0.6, alpha=0.5)
    ax.set_xticks(range(len(cal_conc)))
    ax.set_xticklabels(std_labels if std_labels else [f'Std {i+1}' for i in range(len(cal_conc))], fontsize=8)
    ax.set_ylabel('Prediction Error (%)')
    ax.set_title('Calibration Residuals', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    return fig


def plot_qc_bars(sample_names, areas, amounts, title='QC Sample Analysis'):
    """
    Three-panel QC figure: area comparison, amount comparison, and overview.

    Parameters
    ----------
    sample_names : list of str
    areas : list of float
    amounts : list of float

    Returns
    -------
    matplotlib.figure.Figure
    """
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.5))
    n = len(sample_names)
    x = range(n)
    colors = plt.cm.Blues(np.linspace(0.4, 0.8, n))

    # Panel 1: Areas
    ax = axes[0]
    ax.bar(x, areas, color=colors, width=0.4, edgecolor='white')
    ax.set_xticks(list(x))
    ax.set_xticklabels(sample_names, fontsize=7.5, rotation=15)
    ax.set_ylabel('Peak Area (mAU·s)')
    ax.set_title('Peak Area Comparison', fontweight='bold')
    for i, v in enumerate(areas):
        ax.text(i, v + max(areas)*0.01, f'{v:.0f}', ha='center', fontsize=7, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    # Panel 2: Amounts
    ax = axes[1]
    ax.bar(x, amounts, color=colors, width=0.4, edgecolor='white')
    ax.set_xticks(list(x))
    ax.set_xticklabels(sample_names, fontsize=7.5, rotation=15)
    ax.set_ylabel('Amount (µg/mL)')
    ax.set_title('Calculated Concentration', fontweight='bold')
    for i, v in enumerate(amounts):
        ax.text(i, v + max(amounts)*0.01, f'{v:.1f}', ha='center', fontsize=7, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    # Panel 3: Normalized comparison
    ax = axes[2]
    max_am = max(amounts)
    norm_amounts = [a / max_am * 100 for a in amounts]
    ax.bar(x, norm_amounts, color=colors, width=0.4, edgecolor='white')
    ax.set_xticks(list(x))
    ax.set_xticklabels(sample_names, fontsize=7.5, rotation=15)
    ax.set_ylabel('Normalized to Max (%)')
    ax.set_title('Relative Comparison', fontweight='bold')
    for i, v in enumerate(norm_amounts):
        ax.text(i, v + 1, f'{v:.1f}%', ha='center', fontsize=7, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    return fig


def plot_system_suitability_table(params, header='Parameter', criteria_col=True):
    """
    Create a figure with a system suitability summary table.

    Parameters
    ----------
    params : list of dict, each with keys 'test', 'result', 'criteria'

    Returns
    -------
    matplotlib.figure.Figure
    """
    n_rows = len(params) + 1
    n_cols = 3 if criteria_col else 2

    fig, ax = plt.subplots(figsize=(8, 2.5))
    ax.axis('off')

    col_labels = [header, 'Result', 'Acceptance'] if criteria_col else [header, 'Result']
    cell_data = []
    for p in params:
        row = [p['test'], str(p['result'])]
        if criteria_col:
            row.append(str(p.get('criteria', 'N/A')))
        cell_data.append(row)

    table_data = [col_labels] + cell_data
    table = ax.table(cellText=table_data[1:], colLabels=table_data[0],
                     cellLoc='left', loc='center',
                     colWidths=[0.30, 0.35, 0.30] if criteria_col else [0.35, 0.55])
    table.auto_set_font_size(False)
    table.set_fontsize(8)

    for j in range(n_cols):
        cell = table[0, j]
        cell.set_facecolor('#1a3a5c')
        cell.set_text_props(color='white', fontweight='bold', fontsize=8)
        cell.set_height(0.08)

    for i in range(1, n_rows):
        for j in range(n_cols):
            cell = table[i, j]
            cell.set_facecolor('#f8f9fc' if i % 2 == 0 else 'white')
            cell.set_height(0.065)

    ax.set_title('System Suitability Summary', fontweight='bold', fontsize=11, pad=12)
    return fig
