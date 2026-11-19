"""Print generations for reading. Usage: python show_generations.py MODEL [START END] [--chars N]"""
import json
import sys
from pathlib import Path

rows = [json.loads(l) for l in (Path(__file__).resolve().parents[1] / "generations.jsonl")
        .read_text(encoding="utf-8").splitlines() if l.strip()]
model = sys.argv[1]
pos = [a for a in sys.argv[2:] if not a.startswith("--")]
chars = int(sys.argv[sys.argv.index("--chars") + 1]) if "--chars" in sys.argv else 900
if "--chars" in sys.argv:
    pos.remove(str(chars))
sel = [r for r in rows if r["model"] == model]
lo, hi = (int(pos[0]), int(pos[1])) if len(pos) == 2 else (0, len(sel))
for i, r in enumerate(sel[lo:hi], lo):
    out = r["output"][:chars].replace("\n", " / ")
    print(f"[{i}] {r['prompt_id']} {r['setting']} s{r['seed']} eos={r['ended_with_eos']}\n  >> {out}\n")
