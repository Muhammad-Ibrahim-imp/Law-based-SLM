"""Run with ONNX Runtime using the same settings as LayaRouter.java."""
from pathlib import Path
import json, numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
root=Path(__file__).resolve().parents[1]
prefix=json.loads((root/"assets/bpe.json").read_bytes())["prefix"]
tok=Tokenizer.from_file(str(root.parent/"results/laya_routing/c-20261115-finalist-02/final/final-inference/tokenizer/tokenizer.json"))
if hasattr(tok,"compile"):tok=tok.compile()
opt=ort.SessionOptions()
opt.intra_op_num_threads=3
opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
opt.add_session_config_entry("session.disable_prepacking","1")
session=ort.InferenceSession(str(root/"out/models/laya.onnx"),opt,providers=["CPUExecutionProvider"])
for q,expected in [("How does child custody work?","family"),("What are the penalties for burglary?","criminal"),("How do I bake bread?","none"),("What are the grounds for divorce in New York?","family"),("Can I get bail after a robbery arrest?","criminal")]:
    x=np.array(prefix+tok.encode("user: "+q,add_special_tokens=False).ids+[50282],np.int64)
    y=session.run(None,{"ids":x})[0].flatten()
    result=["criminal","family","both","none"][y.argmax()]
    print(q,result,flush=True)
    assert result==expected
