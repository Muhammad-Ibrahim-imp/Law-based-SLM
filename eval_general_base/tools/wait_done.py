"""Poll the eval volume until every given job's DONE marker exists (or a deadline passes).

Usage: python eval_general_base/tools/wait_done.py step1/DONE ... [--minutes 25]
Job names are paths under /results (the function writes /results/<dir>/DONE, where dir = first part).
"""
import subprocess
import sys
import time
from pathlib import Path

WRAP = str(Path(__file__).with_name("modal_compute.py"))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
minutes = float(sys.argv[sys.argv.index("--minutes") + 1]) if "--minutes" in sys.argv else 25
if "--minutes" in sys.argv:
    args.remove(sys.argv[sys.argv.index("--minutes") + 1])
deadline = time.time() + minutes * 60
pending = set(args)
while pending and time.time() < deadline:
    for p in sorted(pending):
        d = str(Path(p).parent).replace("\\", "/")
        r = subprocess.run([sys.executable, WRAP, "volume", "ls", "eval-general-base", f"/results/{d}"],
                           capture_output=True, text=True)
        if f"results/{p}" in r.stdout:
            print("done:", p, flush=True)
            pending.discard(p)
    if pending:
        time.sleep(60)
print("still pending:" if pending else "all done", sorted(pending), flush=True)
