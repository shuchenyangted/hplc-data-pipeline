from setuptools import setup, find_packages

setup(
    name="hplc-data-pipeline",
    version="0.1.0",
    description="Automated HPLC calibration curve fitting, QC statistics, and PDF report generation",
    author="Shuchen (Ted) Yang",
    author_email="yangshuchen01@gmail.com",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.21.0",
        "scipy>=1.7.0",
        "matplotlib>=3.5.0",
        "weasyprint>=60.0",
    ],
    python_requires=">=3.9",
)
