#!/usr/bin/env python
"""
Entry point for running the Streamlit application.
"""
import subprocess
import sys
import os

# Get the directory containing this script (GCP_RAG)
script_dir = os.path.dirname(os.path.abspath(__file__))

# Change working directory to GCP_RAG so imports work correctly
os.chdir(script_dir)

# Set PYTHONPATH to current directory
env = os.environ.copy()
env['PYTHONPATH'] = '.'

# Run streamlit
subprocess.run([
    sys.executable, "-m", "streamlit", 
    "run", "app/app.py"
], env=env)
