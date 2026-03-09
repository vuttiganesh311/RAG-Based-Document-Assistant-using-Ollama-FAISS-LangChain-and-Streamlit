#!/usr/bin/env python
import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run([sys.executable, "-m", "streamlit", "run", "app/app.py", "--logger.level=error", "--client.toolbarMode=minimal"])
