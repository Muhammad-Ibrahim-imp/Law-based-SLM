"""Export the final Laya ModernBERT encoder and two-layer choice head to weight-only INT8 ONNX."""
from pathlib import Path
import json, numpy as np, onnx
from onnx import helper as H, numpy_helper as N, TensorProto as T
from safetensors import safe_open

root=Path("results/laya_routing/c-20261115-finalist-02/final/final-inference")
out=Path("android/out/models")
cfg=json.loads((root/"encoder/config.json").read_bytes())
import re
bpe=json.loads((root/"tokenizer/tokenizer.json").read_bytes())["model"]
ranks={tuple(m):i for i,m in enumerate(bpe["merges"])}
def ids(s):
    result=[]
    for piece in re.findall(r"'s| ?[A-Za-z]+| ?[0-9]+| ?[^a-zA-Z0-9\s]+|\s+",s):
        parts=list(piece.replace(" ",chr(288)))
        while len(parts)>1:
            rank,i=min((ranks.get(pair,10**9),i) for i,pair in enumerate(zip(parts,parts[1:])))
            if rank==10**9:break
            parts[i:i+2]=["".join(parts[i:i+2])]
        result.extend(bpe["vocab"][p] for p in parts)
    return result
prefix=[50281]+ids("choice question: Which legal specialist should handle the user's request?")+[50282]
markers=[]
for option in ["Criminal Law: Only the criminal law specialist is needed.",
               "Family Law: Only the family law specialist is needed.",
               "Both: Both the criminal law and family law specialists are needed.",
               "None: Neither specialist is needed."]:
    markers.append(len(prefix))
    prefix += [50284]+ids(" "+option)
prefix.append(50282)
bpe=json.loads((root/"tokenizer/tokenizer.json").read_bytes())["model"]
Path("android/assets/bpe.json").write_text(json.dumps(dict(prefix=prefix,vocab=bpe["vocab"],merges=bpe["merges"]),ensure_ascii=False),encoding="utf8")
nodes=[]; init=[]
def val(data):
    name="w"+str(len(init))
    init.append(N.from_array(np.asarray(data),name))
    return name
def op(kind,*args,num=1,**kw):
    names=["v%d_%d"%(len(nodes),i) for i in range(num)]
    nodes.append(H.make_node(kind,args,names,**kw))
    return names[0] if num==1 else names
def weight(k):return weights.get_tensor(k).astype(np.float32)
def norm(x,k):
    args=[x,val(weight(k+".weight"))]
    if k+".bias" in keys:args.append(val(weight(k+".bias")))
    return op("LayerNormalization",*args,epsilon=1e-5)
def linear(x,k):
    sep="_" if k.endswith("in_proj") else "."
    w=weight(k+sep+"weight")
    scale=np.maximum(np.max(abs(w),axis=1)/127,1e-10).astype('f')
    qw=np.rint(w/scale[:,None]).astype('int8').T.copy()
    y=op("MatMul",x,op("DequantizeLinear",val(qw),val(scale),val(np.zeros(scale.shape,dtype=np.int8)),axis=1))
    if k+sep+"bias" in keys:y=op("Add",y,val(weight(k+sep+"bias")))
    return y
def gelu(x):return op("Gelu",x)
def split(x):return op("Split",x,num=2,axis=-1,num_outputs=2)
def rope(x,cs):
    a,b=split(x)
    rot=op("Concat",op("Neg",b),a,axis=-1)
    return op("Add",op("Mul",x,cs[0]),op("Mul",rot,cs[1]))
def attention(x,k,kind=None):
    qkv=linear(x,k+(".Wqkv" if kind else ".in_proj"))
    q,k1,v=op("Split",qkv,num=3,axis=-1,num_outputs=3)
    q,k1,v=[op("Transpose",op("Reshape",i,val([-1,16,64])),perm=[1,0,2]) for i in [q,k1,v]]
    if kind:
        q,k1=rope(q,rotary[kind]),rope(k1,rotary[kind])
    a=op("Mul",op("MatMul",q,op("Transpose",k1,perm=[0,2,1])),val(np.float32(.125)))
    if kind=="sliding_attention":a=op("Add",a,mask)
    y=op("MatMul",op("Softmax",a,axis=-1),v)
    y=op("Reshape",op("Transpose",y,perm=[1,0,2]),val([-1,1024]))
    return linear(y,k+(".Wo" if kind else ".out_proj"))
with safe_open(str(root/"model.safetensors"),framework="numpy") as weights:
    keys=set(weights.keys())
    emb=val(weights.get_tensor("encoder.embeddings.tok_embeddings.weight"))
    x=norm(op("Cast",op("Gather",emb,"ids"),to=T.FLOAT),"encoder.embeddings.norm")
    length=op("Gather",op("Shape","ids"),val(0))
    positions=op("Range",val(0),length,val(1))
    rotary={}
    for kind,params in cfg["rope_parameters"].items():
        angles=np.outer(np.arange(512),params["rope_theta"]**(-np.arange(32)/32))
        angles=np.tile(angles,(1,2)).astype('f')
        rotary[kind]=[op("Gather",val(fn(angles)),positions) for fn in [np.cos,np.sin]]
    window=np.abs(np.subtract.outer(np.arange(512),np.arange(512)))>cfg["local_attention"]//2
    mask=op("Gather",op("Gather",val(window.astype('f')*-10000),positions),positions,axis=1)
    for i,kind in enumerate(cfg["layer_types"]):
        k=f"encoder.layers.{i}"
        x=op("Add",x,attention(norm(x,k+".attn_norm") if i else x,k+".attn",kind))
        a,b=split(linear(norm(x,k+".mlp_norm"),k+".mlp.Wi"))
        x=op("Add",x,linear(op("Mul",gelu(a),b),k+".mlp.Wo"))
    x=op("Add",norm(x,"encoder.final_norm"),val(weight("type_emb.weight")[0]))
    for i in range(2):
        k=f"head.layers.{i}"
        x=op("Add",x,attention(norm(x,k+".norm1"),k+".self_attn"))
        x=op("Add",x,linear(op("Relu",linear(norm(x,k+".norm2"),k+".linear1")),k+".linear2"))
    x=norm(op("Gather",x,val(markers)),"scorer.0")
    x=linear(gelu(linear(x,"scorer.1")),"scorer.3")
    x=op("Div",x,val(np.float32(4.354228496551514)))
graph=H.make_graph(nodes,"Laya",[H.make_tensor_value_info("ids",T.INT64,["tokens"])],
                   [H.make_tensor_value_info(x,T.FLOAT,[4,1])],init)
model=H.make_model(graph,opset_imports=[H.make_opsetid("",20)],ir_version=10)
onnx.save(model,str(out/"laya.onnx"))
onnx.checker.check_model(str(out/"laya.onnx"))


