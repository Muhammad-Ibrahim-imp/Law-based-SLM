"""Build an arm64 APK and an install-time model asset pack for Google Play."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import os, subprocess, secrets, shutil, hashlib, sys

root = Path(__file__).resolve().parent
os.chdir(root)
tools = Path(os.environ.get("LAYA_TOOLS", root.parent / ".scratch/android-tools")).resolve()
out = root / "out"
out.mkdir(exist_ok=True)
sdk = tools / "build/android-15"
platform = tools / "platform/android-35/android.jar"
jdk = next((p.parent for p in tools.glob("jdk*/jdk-*/bin/javac.exe")), tools/"jdk/bin")
java = jdk / "java.exe"
bundle = tools / "bundle.jar"
models = out/"models"
packs = {"model": ["base.gguf"], "specialists": ["family.gguf","criminal.gguf","laya.onnx","law.db"]}
ort = tools/"ort"
key = root / "signing/laya.p12"
password = key.with_suffix(".password")
apk, aab = out / "Laya.apk", out / "Laya.aab"

def run(*cmd):
    subprocess.run(list(map(str, cmd)), check=True)

def native():
    ndk = next(tools.glob("ndk*/android-ndk-r28c"))
    cmake = next(tools.glob("utils/cmake/data/bin/cmake.exe"))
    llama = tools / "native/llama.cpp-b13373"
    shutil.copyfile(llama / "LICENSE", root / "assets/llama-LICENSE.txt")
    run(cmake, "-S", root, "-B", out/"rft-native", "-G", "Ninja",
        "-DCMAKE_MAKE_PROGRAM=" + (tools/"ninja/ninja.exe").as_posix(),
        "-DLLAMA_DIR=" + llama.as_posix(),
        "-DCMAKE_TOOLCHAIN_FILE=" + (ndk/"build/cmake/android.toolchain.cmake").as_posix(),
        "-DANDROID_ABI=arm64-v8a", "-DANDROID_PLATFORM=android-28",
        "-DANDROID_STL=c++_static", "-DCMAKE_BUILD_TYPE=Release")
    run(cmake, "--build", out/"rft-native", "--target", "laya", "-j", "4")
    run(ndk/"toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe",
        "-o", out/"liblaya.so", out/"rft-native/liblaya.so")

def link(name, proto=False, pack=False):
    f = out / name
    args = ["--proto-format"] if proto else []
    if not pack:
        args += ["--java", out/"gen", "-A", "assets", out/"res.zip"]
    run(sdk/"aapt2.exe", "link", "-o", f, "-I", platform,
        "--manifest", out/(pack+".xml") if pack else "AndroidManifest.xml", *args)
    return f

def compile_app():
    run(sdk/"aapt2.exe", "compile", "--dir", "res", "-o", out/"res.zip")
    link("compiled.apk")
    classes = out/"classes"
    classes.mkdir(exist_ok=True)
    run(jdk/"javac.exe", "-encoding", "UTF-8", "--release", "8", "-classpath", str(platform)+os.pathsep+str(ort/"classes.jar"),
        "-d", classes, *Path("src").glob("*.java"), *(out/"gen").rglob("*.java"))
    run(java, "-cp", sdk/"lib/d8.jar", "com.android.tools.r8.D8", "--min-api", "28",
        "--lib", platform, "--output", out, ort/"classes.jar", *classes.rglob("*.class"))

def sign_setup():
    key.parent.mkdir(exist_ok=True)
    if not key.exists():
        if password.exists():
            raise RuntimeError("Restore the matching signing key first")
        password.write_text(secrets.token_hex(32), encoding="ascii")
        run(jdk/"keytool.exe", "-genkeypair", "-keystore", key, "-storepass:file", password,
            "-alias", "laya", "-keyalg", "RSA", "-keysize", "3072", "-validity", "10000",
            "-dname", "CN=Laya Android Local Build", "-storetype", "PKCS12")

def package():
    sign_setup()
    libraries = [out/"liblaya.so", *sorted((ort/"jni/arm64-v8a").glob("*.so"))]
    assert len(libraries)==3
    for files in packs.values():
        for name in files:
            assert (models/name).stat().st_size>0
    shutil.copyfile(out/"compiled.apk", out/"unsigned.apk")
    with ZipFile(out/"unsigned.apk", "a", ZIP_DEFLATED) as z:
        z.write(out/"classes.dex", "classes.dex")
        for lib in libraries:
            z.write(lib, "lib/arm64-v8a/"+lib.name)
        for files in packs.values():
            for name in files:
                z.write(models/name,"assets/"+name,ZIP_STORED)
    run(sdk/"zipalign.exe", "-f", "4", out/"unsigned.apk", out/"aligned.apk")
    signer = [java, "-jar", sdk/"lib/apksigner.jar"]
    run(*signer, "sign", "--ks", key, "--ks-pass", "file:"+str(password),
        "--out", apk, out/"aligned.apk")
    run(*signer, "verify", "--verbose", apk)
    for pack in ["", *packs]:
        if pack:
            (out/(pack+".xml")).write_text(Path("pack.xml").read_text().replace('split="model"',f'split="{pack}"'))
        with ZipFile(link("proto.apk", True, pack)) as src, ZipFile(out/(pack+".zip" if pack else "base.zip"), "w", ZIP_DEFLATED) as dst:
            for name in src.namelist():
                if pack and name != "AndroidManifest.xml": continue
                dst.writestr("manifest/"+name if name=="AndroidManifest.xml" else name, src.read(name))
            if pack:
                for name in packs[pack]:dst.write(models/name,"assets/"+name,ZIP_STORED)
            else:
                dst.write(out/"classes.dex", "dex/classes.dex")
                for lib in libraries:dst.write(lib,"lib/arm64-v8a/"+lib.name)
    run(java, "-jar", bundle, "build-bundle", "--modules=out/base.zip,out/model.zip,out/specialists.zip",
        "--output=out/unsigned.aab", "--overwrite")
    run(jdk/"jarsigner.exe", "-keystore", key, "-storepass:file", password, "-signedjar", aab, out/"unsigned.aab", "laya")
    validate()

def validate():
    run(jdk/"jarsigner.exe", "-verify", aab)
    run(java, "-jar", bundle, "validate", "--bundle=out/Laya.aab")
    with (out/"SHA256SUMS.txt").open("w") as sums:
        for file in [apk,aab]:
            with file.open("rb") as f:
                print(hashlib.file_digest(f,"sha256").hexdigest(), file.name, file=sums)

if __name__ == "__main__":
    for task in sys.argv[1:] or ["native","compile","package"]:
        {"native": native, "compile": compile_app, "package": package, "validate": validate}[task]()


