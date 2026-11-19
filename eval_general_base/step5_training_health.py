"""Step 5: training health from metrics.jsonl (local; numpy + matplotlib).

Usage: python eval_general_base/step5_training_health.py [--metrics PATH] [--out DIR]
Writes plots/*.png and results/step5.json.
"""
import argparse
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent
PEAK, MIN_RATIO, TOK_PER_STEP = 2e-4, 0.1, 524_288


def cosine(step, total, warmup):
    if step < warmup:
        return PEAK * step / max(1, warmup)
    p = (step - warmup) / (total - warmup)
    return PEAK * (MIN_RATIO + (1 - MIN_RATIO) * 0.5 * (1 + math.cos(math.pi * p)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", default=str(BASE / "logs/metrics.jsonl"))
    ap.add_argument("--out", default=str(BASE))
    ap.add_argument("--phase-switch", type=int, default=1907, help="last step of the first (1B) phase")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "plots").mkdir(parents=True, exist_ok=True)
    (out / "results").mkdir(parents=True, exist_ok=True)
    ev = [json.loads(l) for l in Path(args.metrics).read_text().splitlines()]
    tr = [e for e in ev if e["event"] == "train"]
    va = [e for e in ev if e["event"] == "validation"]
    s = np.array([e["optimizer_step"] for e in tr])
    tok = np.array([e["tokens_seen"] for e in tr]) / 1e9
    loss = np.array([e["loss"] for e in tr])
    lr = np.array([e["learning_rate"] for e in tr])
    gn = np.array([e["grad_norm"] for e in tr])
    sw = args.phase_switch

    # Intended schedules: phase 1 = 1,907-step config (warmup round(0.02*1907)=38),
    # phase 2 = the 200M config (9,490 steps, warmup 190).
    intended = np.array([cosine(x, sw, round(0.02 * sw)) if x <= sw else cosine(x, 9490, 190) for x in s])
    rel_err = np.abs(lr - intended) / intended
    # LambdaLR resumed in phase 2: check alternative "one step behind" convention too.
    intended_prev = np.array([cosine(x - 1, 9490, 190) if x > sw else np.nan for x in s])

    # Spikes: train loss more than 2% above the median of the previous 10 logged points.
    spikes = []
    for i in range(10, len(loss)):
        ref = np.median(loss[i - 10:i])
        if loss[i] > ref * 1.02:
            j = next((k for k in range(i + 1, len(loss)) if loss[k] <= ref), None)
            spikes.append({"step": int(s[i]), "loss": float(loss[i]), "ref_median": float(ref),
                           "jump": float(loss[i] - ref), "grad_norm": float(gn[i]),
                           "recovered_at_step": None if j is None else int(s[j])})
    # Merge consecutive flagged points into events.
    events = []
    for sp in spikes:
        if events and sp["step"] - events[-1]["last_step"] <= 20:
            events[-1]["last_step"] = sp["step"]
            events[-1]["max_jump"] = max(events[-1]["max_jump"], sp["jump"])
            events[-1]["max_grad_norm"] = max(events[-1]["max_grad_norm"], sp["grad_norm"])
            events[-1]["recovered_at_step"] = sp["recovered_at_step"]
        else:
            events.append({"first_step": sp["step"], "last_step": sp["step"], "max_jump": sp["jump"],
                           "max_grad_norm": sp["grad_norm"], "recovered_at_step": sp["recovered_at_step"]})

    v_old = [(e["optimizer_step"], e["validation_loss"]) for e in va if e["validation_tokens"] < 10_000_000]
    v_new = [(e["optimizer_step"], e["validation_loss"]) for e in va if e["validation_tokens"] >= 10_000_000]
    vn = np.array(v_new)
    def drop(a, b):
        la = dict(v_new)[a]; lb = dict(v_new)[b]
        return la - lb
    # Power-law fit L = c + a * step^-b on the 5B-split points after the re-warm recovery (>= 2,400).
    fit = None
    m = vn[:, 0] >= 2400
    xs, ys = vn[m, 0], vn[m, 1]
    best = None
    for c in np.linspace(2.0, ys.min() - 1e-3, 400):
        bb, la = np.polyfit(np.log(xs), np.log(ys - c), 1)
        resid = ys - (c + np.exp(la) * xs ** bb)
        sse = float((resid ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, c, float(np.exp(la)), float(bb))
    if best:
        sse, c, a, b = best
        fit = {"c_asymptote": c, "a": a, "b": b, "rmse": math.sqrt(sse / len(xs)),
               "note": "fit across a decaying LR; extrapolation is not meaningful, shown only for shape"}

    last = tr[-10:]
    gap = {"train_loss_mean_last_10_logs": float(np.mean([e["loss"] for e in last])),
           "steps": [last[0]["optimizer_step"], last[-1]["optimizer_step"]],
           "final_validation_loss": v_new[-1][1]}
    gap["train_minus_val"] = gap["train_loss_mean_last_10_logs"] - gap["final_validation_loss"]

    res = {
        "n_train_logs": len(tr), "n_val_events": len(va),
        "lr_phase1": {"warmup_steps": round(0.02 * sw), "peak": float(lr[s <= sw].max()),
                      "lr_at_switch": float(lr[s <= sw][-1]),
                      "max_rel_error_vs_intended": float(rel_err[s <= sw].max())},
        "lr_phase2": {"lr_first_log": float(lr[s > sw][0]), "first_log_step": int(s[s > sw][0]),
                      "intended_at_that_step": float(intended[s > sw][0]),
                      "lr_final": float(lr[-1]), "intended_final": cosine(9490, 9490, 190),
                      "max_rel_error_vs_intended": float(rel_err[s > sw].max()),
                      "max_rel_error_one_step_behind": float(np.nanmax(np.abs(lr[s > sw] - intended_prev[s > sw]) / intended_prev[s > sw]))},
        "val_old_split": v_old, "val_5b_split_first_last": [v_new[0], v_new[-1]],
        "val_drop_last_1000_steps": drop(8400, 9400) if 8400 in dict(v_new) else None,
        "val_drop_last_490_steps": drop(9000, 9490), "val_drop_8000_9000": drop(8000, 9000),
        "val_drop_7000_8000": drop(7000, 8000), "val_drop_6000_7000": drop(6000, 7000),
        "spike_events": events, "power_law_fit": fit, "train_val_gap": gap,
    }
    (out / "results/step5.json").write_text(json.dumps(res, indent=2))

    fig, ax = plt.subplots(3, 1, figsize=(9, 10), sharex=True)
    ax[0].plot(tok, loss, lw=0.8, label="train loss (avg of 10-step window)")
    ax[0].plot(np.array([a for a, _ in v_old]) * TOK_PER_STEP / 1e9, [b for _, b in v_old], "o-", ms=3,
               label="validation (old 5M split, phase 1)")
    ax[0].plot(vn[:, 0] * TOK_PER_STEP / 1e9, vn[:, 1], "s-", ms=3, label="validation (5B split, 25M tokens)")
    ax[0].axvline(sw * TOK_PER_STEP / 1e9, color="grey", ls="--", lw=0.8)
    ax[0].set_ylim(2.8, 4.5); ax[0].set_ylabel("loss (nats/token)"); ax[0].legend(); ax[0].grid(alpha=.3)
    ax[1].plot(tok, lr, label="logged LR"); ax[1].plot(tok, intended, ls=":", label="intended (config)")
    ax[1].axvline(sw * TOK_PER_STEP / 1e9, color="grey", ls="--", lw=0.8)
    ax[1].set_ylabel("learning rate"); ax[1].legend(); ax[1].grid(alpha=.3)
    ax[2].plot(tok, gn, lw=0.8); ax[2].set_yscale("log"); ax[2].set_ylabel("grad norm (pre-clip)")
    ax[2].axvline(sw * TOK_PER_STEP / 1e9, color="grey", ls="--", lw=0.8)
    ax[2].set_xlabel("tokens trained (B)"); ax[2].grid(alpha=.3)
    fig.suptitle("Gemma 3 200M general pretraining (dashed line: resume at step 1,907)")
    fig.tight_layout(); fig.savefig(out / "plots/step5_training_curves.png", dpi=130)

    fig, ax = plt.subplots(figsize=(8, 4))
    late = vn[vn[:, 0] >= 5000]
    ax.plot(late[:, 0] * TOK_PER_STEP / 1e9, late[:, 1], "s-", ms=3)
    ax.set_xlabel("tokens trained (B)"); ax.set_ylabel("validation loss (5B split)")
    ax.set_title("Validation loss, last half of training"); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(out / "plots/step5_val_tail.png", dpi=130)
    print(json.dumps({k: v for k, v in res.items() if k not in ("val_old_split",)}, indent=2))


if __name__ == "__main__":
    main()
