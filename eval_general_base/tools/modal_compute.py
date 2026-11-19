"""Modal wrapper for the COMPUTE account (profile eldrago1029).

Usage: python eval_general_base/tools/modal_compute.py <modal args...>
"""
import os
import subprocess
import sys

PROFILE = "eldrago1029"

env = dict(os.environ, MODAL_PROFILE=PROFILE)
sys.exit(subprocess.call([sys.executable, "-m", "modal", *sys.argv[1:]], env=env))
