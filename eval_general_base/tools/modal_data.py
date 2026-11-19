"""Read-only Modal wrapper for the DATA account (profile mibrahimsh2006).

Usage: python eval_general_base/tools/modal_data.py <modal args...>
Only listing and downloads are allowed; everything else is refused.
"""
import os
import subprocess
import sys

PROFILE = "mibrahimsh2006"
ALLOWED = {("profile", "current"), ("profile", "list"), ("volume", "list"),
           ("volume", "ls"), ("volume", "get")}

args = sys.argv[1:]
if tuple(args[:2]) not in ALLOWED:
    sys.exit(f"modal_data.py: refused {args[:2]!r}; allowed: {sorted(ALLOWED)}")

env = dict(os.environ, MODAL_PROFILE=PROFILE)
sys.exit(subprocess.call([sys.executable, "-m", "modal", *args], env=env))
