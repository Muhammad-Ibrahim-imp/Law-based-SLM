"""Step 1 summary (local): loss reproduction + KV-cache checks. Writes results/step1.json.
Usage: python eval_general_base/step1_summary.py [--res DIR]"""
import argparse
import json
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--res", default=str(BASE / "results"))
res = Path(ap.parse_args().res)
out = {}
loss = json.loads((res / "step1/loss.json").read_text())
w = np.array(loss.pop("window_means"))
out["loss"] = {**loss, "target": 2.924314, "abs_diff_vs_summary": abs(loss["official"]["validation_loss"] - 2.9243141773371413),
               "window_mean_min_max": [float(w.min()), float(w.max())]}
for name in ("kv_fp32", "kv_bf16"):
    p = res / f"step1/{name}.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text())
    out[name] = {"all_identical": d["all_identical"], "max_logit_diff_teacher_forced": d["max_logit_diff"],
                 "rows": [{k: v for k, v in r.items() if not k.startswith("tokens")} for r in d["rows"]]}
(res / "step1.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=1))
