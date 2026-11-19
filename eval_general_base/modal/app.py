"""Modal app for the general-base evaluation (COMPUTE account only).

Run through the wrapper, detached, e.g.:
  python eval_general_base/tools/modal_compute.py run --detach eval_general_base/modal/app.py::launch --job step1
Every job writes results under /vol/results/<job>/ plus a DONE marker, then returns.
Model arguments: --ckpt (path on the volume) and --config (repo config path), so the
same jobs can evaluate the legal / SFT checkpoints later.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[2] if modal.is_local() else Path("/")  # app.py sits at /root in the container
PROJ = "/root/project"
VOL = "/vol"
DEFAULT_CKPT = f"{VOL}/checkpoints/gemma3_200m_step9490.pt"
DEFAULT_CONFIG = f"{PROJ}/configs/training/200m/gemma3_200m.json"
DATASET = f"{VOL}/dataset_5b"
GPU = "L40S"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.14.0", "transformers==5.17.0", "numpy", "huggingface_hub",
                 "lm_eval", "datasets", "accelerate")
    .env({"PYTHONPATH": f"{PROJ}:{PROJ}/eval_general_base", "HF_HOME": f"{VOL}/hf_cache",
          "TOKENIZERS_PARALLELISM": "false"})
)
for pkg in ("architectures", "common", "experiments", "generation", "training", "evaluation",
            "configs", "tokenizer", "model"):
    image = image.add_local_dir(ROOT / pkg, f"{PROJ}/{pkg}", ignore=["**/__pycache__/**"])
image = image.add_local_file(ROOT / "data/__init__.py", f"{PROJ}/data/__init__.py")
image = image.add_local_file(ROOT / "data/shard_dataset.py", f"{PROJ}/data/shard_dataset.py")
image = image.add_local_dir(ROOT / "eval_general_base", f"{PROJ}/eval_general_base",
                            ignore=["checkpoints/**", "data/**", "logs/**", "results/**",
                                    "plots/**", "**/__pycache__/**"])

app = modal.App("eval-general-base", image=image)
vol = modal.Volume.from_name("eval-general-base", create_if_missing=True)


def _out(job: str) -> Path:
    p = Path(VOL, "results", job)
    p.mkdir(parents=True, exist_ok=True)
    return p


def _done(job: str, info: dict) -> None:
    (_out(job) / "DONE").write_text(json.dumps(info, indent=2))
    vol.commit()


# ---------------------------------------------------------------- verify
@app.function(cpu=4, memory=16384, timeout=1800, volumes={VOL: vol})
def verify_volume(expected: dict) -> dict:
    import hashlib

    result = {}
    for rel, want in expected.items():
        p = Path(VOL, rel)
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 24), b""):
                h.update(chunk)
        result[rel] = {"sha256": h.hexdigest(), "match": h.hexdigest() == want, "size": p.stat().st_size}
    (_out("verify") / "volume_sha256.json").write_text(json.dumps(result, indent=2))
    _done("verify", {"all_match": all(r["match"] for r in result.values())})
    return result


# ---------------------------------------------------------------- sources
@app.function(cpu=8, memory=16384, timeout=3600, volumes={VOL: vol})
def label_sources() -> dict:
    """Recover each validation doc's source from the split rule sha256(seed\\0source\\0text)."""
    import hashlib
    import numpy as np
    from transformers import AutoTokenizer
    from evalcore import split_documents

    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    docs = split_documents(np.fromfile(f"{DATASET}/general_validation/shard_00000.bin", dtype=np.uint16))
    threshold = int(0.005 * (1 << 64))
    labels, roundtrip_ok = [], 0
    for d in docs:
        ids = d.tolist()
        text = tok.decode(ids, clean_up_tokenization_spaces=False)
        roundtrip_ok += tok.encode(text, add_special_tokens=False) == ids
        hits = [s for s in ("fineweb-edu-dedup", "cosmopedia-v2")
                if int.from_bytes(hashlib.sha256(f"42\0{s}\0{text}".encode()).digest()[:8], "big") < threshold]
        labels.append(hits[0] if len(hits) == 1 else ("ambiguous" if hits else "none"))
    counts = {k: labels.count(k) for k in set(labels)}
    out = {"labels": labels, "counts": counts, "roundtrip_ok": roundtrip_ok, "n_docs": len(docs),
           "eos_token_id": tok.eos_token_id, "bos_token_id": tok.bos_token_id,
           "encode_adds_specials": tok.encode("hello") != tok.encode("hello", add_special_tokens=False)}
    (_out("sources") / "sources.json").write_text(json.dumps(out))
    _done("sources", {k: v for k, v in out.items() if k != "labels"})
    return {k: v for k, v in out.items() if k != "labels"}


# ---------------------------------------------------------------- step 1
@app.function(gpu=GPU, cpu=4, memory=32768, timeout=3600, volumes={VOL: vol})
def step1_loss(ckpt: str = DEFAULT_CKPT, config: str = DEFAULT_CONFIG) -> dict:
    import torch
    import torch.nn.functional as F
    from torch.utils.data import DataLoader
    from data.shard_dataset import ShardedTokenDataset
    from evaluation.validation import evaluate_validation
    from evalcore import OurLM

    dev = torch.device("cuda")
    lm = OurLM(config, ckpt, dev)
    vol.commit()  # keep the weights sidecar written by the repo loader
    ds = ShardedTokenDataset(DATASET, "general_validation", 8192)
    loader = DataLoader(ds, batch_size=2, shuffle=False, num_workers=0, drop_last=False)
    t0 = time.time()
    official = evaluate_validation(lm.model, loader, dev)  # the repo's own function
    t_official = time.time() - t0
    # Second pass: same batches, keep per-batch / per-window sums (for alternative averages).
    batch_sums, batch_n, window_means = [], [], []
    with torch.no_grad():
        for b in loader:
            x, y = b["input_ids"].to(dev), b["labels"].to(dev)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                logits = lm.model(x)
                nll = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1), reduction="none")
            nll = nll.float().view(y.shape)
            batch_sums.append(float(nll.sum()))
            batch_n.append(y.numel())
            window_means += nll.mean(1).tolist()
    out = {"official": official, "seconds_official_pass": t_official,
           "per_token_mean": sum(batch_sums) / sum(batch_n),
           "mean_of_batch_means": sum(s / n for s, n in zip(batch_sums, batch_n)) / len(batch_n),
           "n_windows": len(window_means), "n_batches": len(batch_n), "window_means": window_means,
           "torch": torch.__version__}
    (_out("step1") / "loss.json").write_text(json.dumps(out))
    _done("step1_loss", {k: v for k, v in out.items() if k != "window_means"})
    return official


def _kv_prompts(tok):
    import numpy as np
    from evalcore import EOS_ID, split_documents

    short = ["The history of the Roman Empire begins", "Water boils at a temperature of",
             "Once upon a time there was a little", "The theory of evolution by natural selection",
             "To install the software, first open"]
    prompts = [[EOS_ID] + tok.encode(s, add_special_tokens=False) for s in short]
    docs = split_documents(np.fromfile(f"{DATASET}/general_validation/shard_00000.bin", dtype=np.uint16))
    long_docs = [d for d in docs if len(d) >= 1000][:5]
    prompts += [[EOS_ID] + d[:600].tolist() for d in long_docs]  # 601 tokens: crosses the 512 window
    return prompts


def _kv_compare(model, prompts, dev, autocast: bool):
    import torch
    from common.interfaces import GenerationConfig
    from generation.generate import generate

    class Rec(torch.nn.Module):
        def __init__(self, m, cached):
            super().__init__()
            self.m, self.config, self.logs = m, m.config, []
            if cached:
                self.build_cache = m.build_cache

        def forward(self, ids, cache=None):
            with torch.autocast(dev.type, dtype=torch.bfloat16, enabled=autocast):
                out = self.m(ids, cache=cache) if cache is not None else self.m(ids)
            self.logs.append(out[:, -1].float().cpu())
            return out

    cfg = GenerationConfig(max_new_tokens=100, temperature=0.0)
    rows = []
    for p in prompts:
        ids = torch.tensor([p], device=dev)
        on, off = Rec(model, True), Rec(model, False)
        t0 = time.time()
        a = generate(on, ids, cfg, eos_id=None)[0, len(p):].tolist()
        t_on = time.time() - t0
        t0 = time.time()
        b = generate(off, ids, cfg, eos_id=None)[0, len(p):].tolist()
        t_off = time.time() - t0
        la, lb = torch.cat(on.logs), torch.cat(off.logs)
        first_div = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
        upto = len(a) if first_div is None else first_div + 1  # logits at the diverging step are comparable
        diff = (la[:upto] - lb[:upto]).abs().amax(-1)
        # Teacher-forced: no-cache logits along the cached run's own tokens (one full forward).
        with torch.no_grad(), torch.autocast(dev.type, dtype=torch.bfloat16, enabled=autocast):
            full = model(torch.tensor([p + a[:-1]], device=dev))[0, len(p) - 1:].float().cpu()
        tf = (la - full).abs().amax(-1)
        rows.append({"prompt_len": len(p), "identical": a == b, "first_divergence": first_div,
                     "max_logit_diff_until_divergence": float(diff.max()),
                     "max_logit_diff_teacher_forced": float(tf.max()),
                     "mean_logit_diff_teacher_forced": float(tf.mean()),
                     "top2_gap_at_divergence": (None if first_div is None else
                                                float((lambda v: v[0] - v[1])(lb[first_div].topk(2).values))),
                     "seconds_cache_on": t_on, "seconds_cache_off": t_off,
                     "tokens_on": a, "tokens_off": b})
    return rows


@app.function(cpu=16, memory=32768, timeout=7200, volumes={VOL: vol})
def step1_kv_fp32(ckpt: str = DEFAULT_CKPT, config: str = DEFAULT_CONFIG) -> dict:
    """fp32 on CPU: the repo forces FLASH attention on CUDA, which has no fp32 kernel."""
    import torch
    from transformers import AutoTokenizer
    from evalcore import OurLM

    torch.manual_seed(0)
    torch.set_num_threads(16)
    dev = torch.device("cpu")
    lm = OurLM(config, ckpt, dev, torch.float32)
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    rows = _kv_compare(lm.model, _kv_prompts(tok), dev, autocast=False)
    out = {"dtype": "float32", "device": "cpu", "rows": rows,
           "all_identical": all(r["identical"] for r in rows),
           "max_logit_diff": max(r["max_logit_diff_teacher_forced"] for r in rows)}
    (_out("step1") / "kv_fp32.json").write_text(json.dumps(out))
    _done("step1_kv_fp32", {k: out[k] for k in ("all_identical", "max_logit_diff")})
    return {k: out[k] for k in ("all_identical", "max_logit_diff")}


@app.function(gpu=GPU, cpu=4, memory=32768, timeout=3600, volumes={VOL: vol})
def step1_kv_bf16(ckpt: str = DEFAULT_CKPT, config: str = DEFAULT_CONFIG) -> dict:
    """bf16 weights on CUDA, as generation/load.py runs the model for generation."""
    import torch
    from transformers import AutoTokenizer
    from evalcore import OurLM

    dev = torch.device("cuda")
    lm = OurLM(config, ckpt, dev, torch.bfloat16)
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    rows = _kv_compare(lm.model, _kv_prompts(tok), dev, autocast=False)
    out = {"dtype": "bfloat16 weights", "device": "cuda", "rows": rows,
           "all_identical": all(r["identical"] for r in rows),
           "max_logit_diff": max(r["max_logit_diff_teacher_forced"] for r in rows)}
    (_out("step1") / "kv_bf16.json").write_text(json.dumps(out))
    _done("step1_kv_bf16", {k: out[k] for k in ("all_identical", "max_logit_diff")})
    return {k: out[k] for k in ("all_identical", "max_logit_diff")}


# ---------------------------------------------------------------- step 2
@app.function(gpu=GPU, cpu=4, memory=65536, timeout=4 * 3600, volumes={VOL: vol})
def step2_scores(specs: list[str], config: str = DEFAULT_CONFIG, max_tokens: int = 8192,
                 limit_docs: int | None = None, part: str = "val") -> dict:
    """Per-token NLL of every validation doc (part='val') or fresh-text article (part='fresh'),
    each scored from its own start. Output: results/step2/{part}_<model>.npz (offsets, nll)."""
    import numpy as np
    import torch
    from transformers import AutoTokenizer
    from evalcore import load_model, score_documents, split_documents

    dev = torch.device("cuda")
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    if part == "val":
        docs = split_documents(np.fromfile(f"{DATASET}/general_validation/shard_00000.bin", dtype=np.uint16))
        docs = docs[:limit_docs] if limit_docs else docs
    else:
        fresh = [json.loads(l) for l in
                 Path(VOL, "fresh_text/articles.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        docs = [np.array(tok.encode(a["text"], add_special_tokens=False), dtype=np.int64) for a in fresh]
    timings = {}
    for spec in specs:
        lm = load_model(spec, dev, config)
        name = "ours" if spec.startswith("ours:") else lm.name
        mt = min(max_tokens, lm.max_len)
        t0 = time.time()
        off, nll = score_documents(lm, docs, mt)
        timings[name] = {"seconds": time.time() - t0, "max_tokens": mt, "model_max_len": lm.max_len,
                         "n_docs": len(docs), "n_targets": int(off[-1])}
        np.savez_compressed(_out("step2") / f"{part}_{name}.npz", offsets=off, nll=nll)
        print(name, timings[name], "mean", float(nll.mean()), flush=True)
        vol.commit()
        del lm
        torch.cuda.empty_cache()
    _done(f"step2_{part}", timings)
    return timings


# ---------------------------------------------------------------- step 3
TASKS = ["hellaswag", "arc_easy", "arc_challenge", "piqa", "winogrande", "lambada_openai"]


def _run_harness(model, tasks, limit, tag, batch_size=32):
    import lm_eval

    res = lm_eval.simple_evaluate(model=model, tasks=tasks, num_fewshot=0, limit=limit,
                                  batch_size=batch_size, log_samples=True, random_seed=0,
                                  numpy_random_seed=1234, torch_random_seed=1234,
                                  fewshot_random_seed=1234)
    keep = {}
    for task, samples in res["samples"].items():
        keep[task] = [{"doc_id": s["doc_id"],
                       **{m: s[m] for m in ("acc", "acc_norm", "perplexity") if m in s},
                       "lls": [float(r[0]) if isinstance(r, (list, tuple)) else float(r)
                               for r in s.get("filtered_resps", [])]}
                      for s in samples]
    out = {"results": res["results"], "versions": res.get("versions"),
           "n_samples": {t: len(v) for t, v in keep.items()}, "samples": keep,
           "lm_eval_version": lm_eval.__version__ if hasattr(lm_eval, "__version__") else None}
    (_out("step3") / f"{tag}.json").write_text(json.dumps(out, default=str))
    vol.commit()
    return res["results"]


@app.function(gpu=GPU, cpu=8, memory=65536, timeout=3 * 3600, volumes={VOL: vol})
def step3_validate(limit: int = 300) -> dict:
    """SmolLM2-135M through our wrapper (hf_default format, fp32, no autocast) vs native hf backend."""
    import torch
    from transformers import AutoTokenizer
    from evalcore import HFLM
    from lm_wrapper import WrappedLM

    dev = torch.device("cuda")
    from lm_eval.models.huggingface import HFLM as NativeHF

    t0 = time.time()

    nat = NativeHF(pretrained="HuggingFaceTB/SmolLM2-135M", dtype="float32", batch_size=16, device="cuda")
    native = _run_harness(nat, TASKS, limit, "validate_native")
    del nat
    torch.cuda.empty_cache()
    t_native = time.time() - t0
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    ours = WrappedLM(HFLM("HuggingFaceTB/SmolLM2-135M", dev), tok, fmt="hf_default", autocast=False)
    t0 = time.time()
    mine = _run_harness(ours, TASKS, limit, "validate_wrapper")
    info = {"seconds_native": t_native, "seconds_wrapper": time.time() - t0,
            "native": native, "wrapper": mine}
    _done("step3_validate", info)
    return info


@app.function(gpu=GPU, cpu=8, memory=65536, timeout=4 * 3600, volumes={VOL: vol})
def step3_bench(specs: list[str], config: str = DEFAULT_CONFIG, limit: int | None = None) -> dict:
    """Zero-shot benchmarks. 'ours:'/SmolLM2 via the wrapper (doc_start, bf16 autocast);
    'native:<hf id>[@rev]' via the harness hf backend (default format, fp32)."""
    import torch
    from transformers import AutoTokenizer
    from evalcore import load_model
    from lm_wrapper import WrappedLM
    from lm_eval.models.huggingface import HFLM as NativeHF

    dev = torch.device("cuda")
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    timings = {}
    for spec in specs:
        t0 = time.time()
        if spec.startswith("native:"):
            name, _, rev = spec[7:].partition("@")
            model = NativeHF(pretrained=name, revision=rev or "main", dtype="float32", batch_size=32,
                             device="cuda")
            tag = name.split("/")[-1] + (f"@{rev}" if rev else "")
        else:
            lm = load_model(spec, dev, config)
            model = WrappedLM(lm, tok, fmt="doc_start", autocast=True)
            tag = "ours" if spec.startswith("ours:") else lm.name
        _run_harness(model, TASKS, limit, f"bench_{tag}")
        timings[tag] = time.time() - t0
        print(tag, "seconds", timings[tag], flush=True)
        del model
        torch.cuda.empty_cache()
    _done("step3_bench_" + str(abs(hash(tuple(specs))) % 10**6), timings)
    return timings


# ---------------------------------------------------------------- step 4
@app.function(gpu=GPU, cpu=4, memory=32768, timeout=2 * 3600, volumes={VOL: vol})
def step4_generate(ckpt: str = DEFAULT_CKPT, config: str = DEFAULT_CONFIG, use_cache: bool = True,
                   compare: str = "HuggingFaceTB/SmolLM2-135M", max_new_tokens: int = 256) -> dict:
    """Repo generate()/sample_token for both models; bf16 weights as generation/load.py uses on CUDA."""
    from types import SimpleNamespace

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from common.interfaces import GenerationConfig
    from generation.generate import generate
    from evalcore import EOS_ID, OurLM

    dev = torch.device("cuda")
    tok = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M")
    prompts = json.loads(Path(PROJ, "eval_general_base/prompts.json").read_text(encoding="utf-8"))

    class NoCache(torch.nn.Module):
        def __init__(self, fwd, max_len):
            super().__init__()
            self.fwd, self.config = fwd, SimpleNamespace(max_seq_len=max_len)

        def forward(self, ids):
            return self.fwd(ids)

    ours = OurLM(config, ckpt, dev, torch.bfloat16).model
    hf = AutoModelForCausalLM.from_pretrained(compare, dtype=torch.bfloat16).to(dev).eval()
    models = {"ours": ours if use_cache else NoCache(lambda x: ours(x), ours.config.max_seq_len),
              compare.split("/")[-1]: NoCache(lambda x: hf(input_ids=x).logits, 8192)}
    settings = [("greedy", GenerationConfig(max_new_tokens, 0.0), [0]),
                ("t0.7_p0.9", GenerationConfig(max_new_tokens, 0.7, None, 0.9), [1, 2, 3])]
    rows = []
    for mname, m in models.items():
        for p in prompts:
            ids = [EOS_ID] + tok.encode(p["text"], add_special_tokens=False)
            for sname, gcfg, seeds in settings:
                for seed in seeds:
                    torch.manual_seed(seed)
                    gen = torch.Generator().manual_seed(seed)
                    out = generate(m, torch.tensor([ids], device=dev), gcfg, eos_id=EOS_ID, generator=gen)
                    new = out[0, len(ids):].tolist()
                    ended = bool(new) and new[-1] == EOS_ID
                    text_ids = new[:-1] if ended else new
                    rows.append({"model": mname, "prompt_id": p["id"], "kind": p["kind"], "prompt": p["text"],
                                 "setting": sname, "seed": seed, "temperature": gcfg.temperature,
                                 "top_p": gcfg.top_p, "max_new_tokens": max_new_tokens,
                                 "use_cache": use_cache if mname == "ours" else False,
                                 "output": tok.decode(text_ids, clean_up_tokenization_spaces=False),
                                 "token_ids": new, "ended_with_eos": ended,
                                 "eos_position": len(new) - 1 if ended else None,
                                 "hit_length_limit": not ended, "n_new_tokens": len(new)})
    path = _out("step4") / "generations.jsonl"
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    _done("step4", {"n": len(rows)})
    return {"n": len(rows)}


# ---------------------------------------------------------------- launcher
@app.local_entrypoint()
def launch(job: str, ckpt: str = DEFAULT_CKPT, config: str = DEFAULT_CONFIG, specs: str = "",
           limit: int = 0, expected: str = "", use_cache: bool = True, limit_docs: int = 0,
           part: str = "val"):
    """Spawn one job and return immediately (use with `modal run --detach`)."""
    spec_list = [s for s in specs.split(",") if s]
    lim = limit or None
    if job == "verify":
        call = verify_volume.spawn(json.loads(Path(expected).read_text()))
    elif job == "sources":
        call = label_sources.spawn()
    elif job == "step1_loss":
        call = step1_loss.spawn(ckpt, config)
    elif job == "step1_kv_fp32":
        call = step1_kv_fp32.spawn(ckpt, config)
    elif job == "step1_kv_bf16":
        call = step1_kv_bf16.spawn(ckpt, config)
    elif job == "step2":
        call = step2_scores.spawn(spec_list, config, 8192, limit_docs or None, part)
    elif job == "step3_validate":
        call = step3_validate.spawn(limit or 300)
    elif job == "step3_bench":
        call = step3_bench.spawn(spec_list, config, lim)
    elif job == "step4":
        call = step4_generate.spawn(ckpt, config, use_cache)
    else:
        raise SystemExit(f"unknown job {job}")
    print("spawned", job, call.object_id)
