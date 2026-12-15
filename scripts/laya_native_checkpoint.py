"""Store a native resume checkpoint without retransmitting its verified frozen encoder."""

import argparse
import hashlib
import os
from pathlib import Path

import torch
from safetensors import safe_open

FORMAT = "laya-native-frozen-encoder-resume-v1"
DTYPES = {str(dtype): dtype for dtype in (torch.float16, torch.bfloat16, torch.float32, torch.float64,
                                         torch.int64, torch.int32, torch.int16, torch.int8, torch.uint8, torch.bool)}


def checksum(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def save_new(value, path):
    temporary = path.with_name(path.name + ".building")
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite {path}")
    with temporary.open("xb") as handle:
        torch.save(value, handle)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.rename(path)


def pack(checkpoint, base_weights, output):
    state = torch.load(checkpoint, map_location="cpu", mmap=True, weights_only=False)
    encoder = {name: value for name, value in state["model"].items() if name.startswith("encoder.")}
    with safe_open(str(base_weights), framework="pt", device="cpu") as base:
        if not encoder or {name for name in base.keys() if name.startswith("encoder.")} != set(encoder):
            raise ValueError("Native checkpoint and base expose different frozen encoder keys")
        for name, value in encoder.items():
            if str(value.dtype) not in DTYPES or not torch.equal(base.get_tensor(name).to(dtype=value.dtype), value):
                raise ValueError(f"Frozen encoder tensor differs from the verified base: {name}")
    retained = {**state, "model": {key: value for key, value in state["model"].items() if key not in encoder}}
    packed = {"format": FORMAT, "encoder_file_sha256": checksum(base_weights),
              "encoder_dtypes": {key: str(value.dtype) for key, value in encoder.items()},
              "resume": retained}
    save_new(packed, output)


def restore(packed_file, base_weights, output):
    packed = torch.load(packed_file, map_location="cpu", mmap=True, weights_only=False)
    if packed["format"] != FORMAT or packed["encoder_file_sha256"] != checksum(base_weights):
        raise ValueError("The native handoff requires its exact verified base weights")
    state = packed["resume"]
    with safe_open(str(base_weights), framework="pt", device="cpu") as base:
        if {name for name in base.keys() if name.startswith("encoder.")} != set(packed["encoder_dtypes"]):
            raise ValueError("Frozen encoder keys do not match")
        state["model"].update({name: base.get_tensor(name).to(dtype=DTYPES[dtype])
                               for name, dtype in packed["encoder_dtypes"].items()})
        save_new(state, output)
    print(f"Restored native resume at optimizer step {state['position'][2]:,}: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=Path)
    parser.add_argument("base_weights", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    restore(args.handoff, args.base_weights, args.output)
