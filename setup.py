#!/usr/bin/env python3
"""
Setup script for Climaris - Open Source Climate Risk Analysis Platform
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements/dev.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="climaris",
    version="1.0.0",
    author="Climaris Contributors",
    author_email="contributors@climaris.org",
    description="Open Source Climate Risk Analysis Platform",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/Exemplify777/climaris",
    project_urls={
        "Bug Reports": "https://github.com/Exemplify777/climaris/issues",
        "Source": "https://github.com/Exemplify777/climaris",
        "Documentation": "https://github.com/Exemplify777/climaris/tree/main/docs",
    },
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Atmospheric Science",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pandas>=2.2.0",
        "numpy>=1.26.0",
        "scikit-learn>=1.3.0",
        "tensorflow>=2.15.0",
        "torch>=2.1.2",
        "torch-geometric>=2.4.0",
        "fastapi>=0.104.1",
        "uvicorn>=0.24.0",
        "websockets>=11.0.0",
        "sqlalchemy>=2.0.23",
        "psycopg2-binary>=2.9.9",
        "redis>=4.5.0",
        "mlflow>=2.8.1",
        "great-expectations>=0.17.23",
        "apache-airflow>=2.7.1",
        "geopandas>=0.14.1",
        "shapely>=2.0.2",
        "folium>=0.14.0",
        "plotly>=5.15.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.1.0",
        "python-multipart>=0.0.6",
        "jinja2>=3.1.0",
        "python-jose[cryptography]>=3.3.0",
        "passlib[bcrypt]>=1.7.4",
        "prometheus-client>=0.19.0",
        "structlog>=23.2.0",
        "flask>=3.0.0",
        "flask-cors>=4.0.0",
        "pyjwt>=2.8.0",
        "bcrypt>=4.1.2",
        "cryptography>=41.0.7",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-mock>=3.11.0",
            "black>=23.0.0",
            "isort>=5.12.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
            "pre-commit>=3.3.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
            "myst-parser>=2.0.0",
        ],
        "ml": [
            "optuna>=3.3.0",
            "hyperopt>=0.2.7",
            "xgboost>=1.7.0",
            "lightgbm>=4.0.0",
        ],
        "geo": [
            "geopandas>=0.13.0",
            "shapely>=2.0.0",
            "folium>=0.14.0",
            "contextily>=1.4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "climaris=scripts.start_climaris_simple:main",
            "climaris-demo=scripts.demo_climaris:main",
            "climaris-setup=scripts.setup_database:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yml", "*.yaml", "*.json", "*.sql", "*.xml"],
    },
    zip_safe=False,
    keywords="climate, risk, analysis, geospatial, machine learning, open source",
    license="MIT",
)
