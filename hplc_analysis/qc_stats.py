"""
QC statistics for HPLC replicate analysis and system suitability.
"""

import numpy as np


def replicate_precision(values):
    """Compute mean, std, and %RSD for replicate measurements."""
    vals = np.asarray(values, dtype=float)
    mean = np.mean(vals)
    std = np.std(vals, ddof=1)
    rsd = (std / mean) * 100 if mean != 0 else 0.0
    return {
        'mean': mean,
        'std': std,
        'rsd': rsd,
        'n': len(vals),
    }


def retention_time_shift(rt_replicates):
    """Compute max shift and drift metrics."""
    rts = np.asarray(rt_replicates, dtype=float)
    return {
        'min': np.min(rts),
        'max': np.max(rts),
        'range': np.max(rts) - np.min(rts),
        'mean': np.mean(rts),
        'rsd': np.std(rts, ddof=1) / np.mean(rts) * 100,
    }


def qc_check(value, test_name, criteria=None):
    """
    Simple pass/fail check against acceptance criteria.

    Returns dict with value, criteria, and pass/fail status.
    """
    result = {'test': test_name, 'value': value, 'criteria': criteria, 'pass': None}
    if criteria is not None:
        if 'rsd' in test_name.lower() and isinstance(criteria, (int, float)):
            result['pass'] = value < criteria
        elif 'r2' in test_name.lower() or 'r_squared' in test_name.lower():
            result['pass'] = value >= criteria
    return result
