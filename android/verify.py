"""Verify that both distribution formats carry the same private offline runtime."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import subprocess
import os

here = Path(__file__).resolve().parent
tools = Path(os.getenv("LAYA_TOOLS", here.parent / ".scratch/android-tools"))
apk = Path(os.getenv("LAYA_APK", here / "out/Laya.apk"))
aab = Path(os.getenv("LAYA_AAB", here / "out/Laya.aab"))

def digest(package, path):
    with package.open(path) as entry:
        return hashlib.file_digest(entry, "sha256").hexdigest()

with ZipFile(apk) as direct, ZipFile(aab) as play:
    for path, module in [
        ("assets/base.gguf","model/"),
        ("assets/family.gguf","specialists/"),
        ("assets/criminal.gguf","specialists/"),
        ("assets/laya.onnx","specialists/"),
        ("assets/law.db","specialists/"),
        ("lib/arm64-v8a/libonnxruntime.so","base/"),
        ("lib/arm64-v8a/libonnxruntime4j_jni.so","base/"),
        ("lib/arm64-v8a/liblaya.so","base/"),
        ("classes.dex","base/dex/"),
    ]:
        sha = digest(direct, path)
        assert sha == digest(play, module + path), path
        if path=="classes.dex":
            assert sha==hashlib.sha256((here/"out/classes.dex").read_bytes()).hexdigest()
        if path.startswith("assets/"):
            with (here/"out/models"/Path(path).name).open("rb") as f:
                assert hashlib.file_digest(f,"sha256").hexdigest()==sha
        print(path, sha)
    assert "assets/default.gguf" not in direct.namelist()
    with direct.open("assets/base.gguf") as model:
        assert model.read(4) == b"GGUF"
    assert "model/manifest/AndroidManifest.xml" in play.namelist()
    for name in ("Qwen-LICENSE.txt","llama-LICENSE.txt"):
        assert "assets/"+name in direct.namelist()
        assert "base/assets/"+name in play.namelist()

permissions = subprocess.check_output([tools/"build/android-15/aapt2.exe", "dump", "permissions", apk], text=True)
assert "android.permission.INTERNET" not in permissions
print(permissions)
