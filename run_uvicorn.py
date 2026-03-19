#!/usr/bin/env python3
"""
Wrapper script to run uvicorn with correct PYTHONPATH.
"""

import os
import sys
from pathlib import Path

# Set PYTHONPATH to include backend directory
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))
os.environ['PYTHONPATH'] = str(backend_dir) + os.pathsep + os.environ.get('PYTHONPATH', '')

# Run uvicorn
os.system("uvicorn app.main:app --reload --port 8000")