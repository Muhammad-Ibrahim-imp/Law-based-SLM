"""Compose additive PEFT deltas without materializing duplicate 2B models."""
import json, hashlib, re
from pathlib import Path
import numpy as np
import gguf
from safetensors.numpy import load_file

deploy = Path("android/out/models")
spec = json.loads(Path(".scratch/criminal-dpo-pilot/experiments/rft/sweep.json").read_bytes())
names = {"family":"DPO-C-750","criminal":"DPO-A-250"}
mapping = dict(in_proj_qkv="attn_qkv", in_proj_z="attn_gate", in_proj_a="ssm_alpha",
               in_proj_b="ssm_beta", out_proj="ssm_out", q_proj="attn_q", k_proj="attn_k",
               v_proj="attn_v", o_proj="attn_output", down_proj="ffn_down",
               up_proj="ffn_up", gate_proj="ffn_gate")
record = {}
for domain, parent in names.items():
    source = Path(".scratch/android-rft")/domain
    marker = json.loads((source/"verified.json").read_bytes())
    assert marker["samples"] == 500
    dpo = next(m for m in spec["models"][domain] if m["name"] == parent)
    stages = []
    record[domain] = {"checkpoint":parent+"-RFT-4-500"}
    for stage, meta in zip(("sft","dpo","rft"), (spec["sft_parents"][domain],dpo,marker)):
        folder = source/stage
        for file in ["adapter_config.json","adapter_model.safetensors"]:
            assert hashlib.sha256((folder/file).read_bytes()).hexdigest() == meta["sha256"][file]
        record[domain][stage] = meta["sha256"]["adapter_model.safetensors"]
        cfg = json.loads((folder/"adapter_config.json").read_bytes())
        assert not cfg["use_rslora"] and not cfg["use_dora"] and not cfg["rank_pattern"]
        stages.append((load_file(str(folder/"adapter_model.safetensors")),cfg["lora_alpha"]/cfg["r"]))
    writer = gguf.GGUFWriter(deploy/(domain+".gguf"), "qwen35")
    writer.add_type("adapter")
    writer.add_string("adapter.type","lora")
    writer.add_float32("adapter.lora.alpha",72.0)
    writer.add_name(record[domain]["checkpoint"])
    assert all(len(s)==372 and s.keys()==stages[0][0].keys() for s,_ in stages)
    for k in stages[0][0]:
        layer, proj, ab = re.search(r"layers\.(\d+)\.\w+\.(\w+)\.lora_([AB])\.weight$",k).groups()
        data = np.concatenate([s[k] * (scale if ab=="B" else 1) for s,scale in stages],axis=int(ab=="B"))
        assert data.shape[int(ab=="B")]==72 and np.isfinite(data).all()
        writer.add_tensor(f"blk.{layer}.{mapping[proj]}.weight.lora_{ab.lower()}", data.astype(np.float16))
    writer.write_header_to_file()
    writer.write_kv_data_to_file()
    writer.write_tensors_to_file()
    writer.close()
Path("android/assets/checkpoints.json").write_text(json.dumps(record,indent=2))
