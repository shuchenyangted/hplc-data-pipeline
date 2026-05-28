"""
Calibration curve fitting and validation for HPLC data.
"""

import numpy as np
from scipy import stats


def fit_calibration(concentrations, responses):
    """
    Fit a linear calibration curve: response = slope * concentration + intercept.

    Parameters
    ----------
    concentrations : array-like
        Nominal standard concentrations (µg/mL).
    responses : array-like
        Measured peak areas (mAU·s).

    Returns
    -------
    dict with keys: slope, intercept, r_squared, p_value, std_err, residuals, pct_error
    """
    conc = np.asarray(concentrations, dtype=float)
    resp = np.asarray(responses, dtype=float)

    slope, intercept, r_value, p_value, std_err = stats.linregress(conc, resp)
    r_squared = r_value ** 2

    predicted = (resp - intercept) / slope
    residuals = conc - predicted
    pct_error = (residuals / conc) * 100

    return {
        'slope': slope,
        'intercept': intercept,
        'r_squared': r_squared,
        'p_value': p_value,
        'std_err': std_err,
        'predicted_conc': predicted,
        'residuals': residuals,
        'pct_error': pct_error,
    }


def compute_limits(concentrations, responses, slope):
    """
    Compute LOD and LOQ using the residual standard deviation method.

    LOD = 3.3 * sigma / slope
    LOQ = 10.0 * sigma / slope

    where sigma = residual standard deviation of the regression.
    """
    conc = np.asarray(concentrations, dtype=float)
    resp = np.asarray(responses, dtype=float)

    _, intercept, _, _, _ = stats.linregress(conc, resp)
    predicted_resp = slope * conc + intercept
    residuals = resp - predicted_resp
    # Standard error of the estimate (residual std dev, df = n-2)
    sigma = np.sqrt(np.sum(residuals ** 2) / (len(conc) - 2))

    lod = 3.3 * sigma / slope
    loq = 10.0 * sigma / slope

    return {
        'sigma': sigma,
        'lod': lod,
        'loq': loq,
    }
