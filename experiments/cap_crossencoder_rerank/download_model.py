"""Fetch and verify a pinned public MS MARCO cross-encoder ONNX export."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download


REPO = "cross-encoder/ms-marco-MiniLM-L6-v2"
REVISION = "bab1d768960f343dc81780b948130b6d5f253594"
LICENSE = "Apache-2.0"
EXPECTED = {"onnx/model_quint8_avx2.onnx": "c80a8b34256ea453093d612e3ac48d3d965a0c0a48c7906709af8b8e28461bf9"}
FILES = ("onnx/model_quint8_avx2.onnx", "tokenizer.json", "config.json", "tokenizer_config.json")
DESTINATION = Path(__file__).resolve().parent / "model"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for relative in FILES:
        source = Path(hf_hub_download(repo_id=REPO, filename=relative, revision=REVISION,
                                      cache_dir=str(Path(".scratch/huggingface-cache").resolve())))
        target = DESTINATION / Path(relative).name
        if not target.exists() or sha256(target) != sha256(source):
            shutil.copy2(source, target)
        digest = sha256(target)
        expected = EXPECTED.get(relative)
        if expected and digest != expected:
            raise ValueError(f"Unexpected hash for {relative}: {digest}")
        outputs[relative] = {"path": target.relative_to(Path(__file__).resolve().parents[2]).as_posix(),
                             "bytes": target.stat().st_size, "sha256": digest}
    manifest = {
        "model": REPO, "revision": REVISION, "license": LICENSE,
        "license_url": f"https://huggingface.co/{REPO}/blob/{REVISION}/README.md",
        "model_url": f"https://huggingface.co/{REPO}/tree/{REVISION}/onnx",
        "onnx_file": "model_quint8_avx2.onnx", "onnx_expected_sha256": EXPECTED["onnx/model_quint8_avx2.onnx"],
        "files": outputs,
    }
    path = DESTINATION.parent / "model_manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
