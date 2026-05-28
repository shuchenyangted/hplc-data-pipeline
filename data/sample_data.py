"""
Sample HPLC dataset — calibration standards and QC injections.
Replace with your own data from instrument exports.
"""

calibration_data = [
    {'std': 'Std 1', 'nominal_conc': 10,   'area': 157.5, 'rt': 2.623},
    {'std': 'Std 2', 'nominal_conc': 25,   'area': 393.8, 'rt': 2.624},
    {'std': 'Std 3', 'nominal_conc': 50,   'area': 787.5, 'rt': 2.625},
    {'std': 'Std 4', 'nominal_conc': 100,  'area': 1575.0, 'rt': 2.627},
    {'std': 'Std 5', 'nominal_conc': 250,  'area': 3937.5, 'rt': 2.629},
    {'std': 'Std 6', 'nominal_conc': 500,  'area': 7875.0, 'rt': 2.630},
]

samples = [
    {
        'name': 'QD Caffeine Test (Run 1)',
        'method': 'Calibration 1',
        'rt': 2.625,
        'area': 3206.51,
        'amount': 203.22,
    },
    {
        'name': 'QD Caffeine Test (Run 2)',
        'method': 'Calibration 2',
        'rt': 2.633,
        'area': 3206.58,
        'amount': 203.23,
    },
    {
        'name': '1mg/mL VB3',
        'method': 'Calibration 2',
        'rt': 2.644,
        'area': 10876.70,
        'amount': 691.50,
    },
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
