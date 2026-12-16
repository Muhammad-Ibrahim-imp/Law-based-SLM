# Laya Android 2.0

Install **out/release/Laya-RFT.apk** on an ARM64 Android 9+ device.
**out/release/Laya-RFT.aab** is
the signed Play distribution bundle. Both include all required models and the
legal snapshot at install time. The app requests no network permission.
Allow at least 5 GB of free space for installation and private working copies.
The first query extracts the router, index, shared base and selected specialist.
A low-memory device may terminate the app while loading models. No minimum RAM
or response-time guarantee has been established on hardware.

## Answer flow

1. LayaRouter tokenizes each new question with the saved byte-level BPE and
   runs the final Laya ModernBERT choice model using ONNX Runtime. It can
   select family, criminal, both, or neither. Use Model to override routing.
   A mixed custody and assault prompt was routed to criminal alone in testing.
2. LegalIndex queries a local SQLite inverted index with BM25-style weights,
   domain filters and selected topic boosts. It covers 4,207 non-repealed
   records in the project's NY and federal snapshot. This mobile index does
   not run the server's Qdrant or embedding stack. It can miss relevant
   material. A topic match does not establish applicability to a situation.
3. LocalEngine loads one specialist at a time. Both use a shared Qwen3.5-2B
   CPU GGUF with independently composed SFT, DPO and RFT LoRA deltas.
   The selected model is asked to quote a relevant sentence from the results.
   A missing match stops generation. There is no general-model fallback.
4. CitationVerifier checks the stored text hash, source number and exact
   quoted substring. It builds citations, links and dates from the index.
   Failed output is discarded and the original excerpts are shown instead.
   This verifies provenance only. It cannot determine current law, whether
   a passage answers the question, or whether a legal conclusion follows.
   4,100 records have unknown status. Check the official text before relying
   on a result. This app is a source lookup tool, not legal advice.

Chats remain in memory. Each question is standalone. The Android app has no
account sync, cloud inference, telemetry or remote model fallback.

## Change specialists

Open Model, choose Manage family adapter or Manage criminal adapter, then
Import. Select a trusted **GGUF LoRA adapter** for Qwen3.5-2B containing the
complete training chain. A standalone model or raw PEFT file will not work.
An import replaces only its chosen role. Restore bundled removes that custom
copy. Import checks native loading compatibility, not model quality or origin.
The base model, router, tokenizer and source snapshot can be replaced at
build time. Update the private asset cache version in LocalEngine when
changing packaged data and increase the manifest version code.

## Model provenance and rebuild

The rft worktree at fffa5fa identifies family DPO-C-750-RFT-4-500 and
criminal DPO-A-250-RFT-4-500 in experiments/rft/benchmark_results/COMPARISON.md.
Source checkpoint SHA-256 values are in assets/checkpoints.json. The conversion
checks each of the six adapter weight files and configurations against the
sweep and final verified markers. It concatenates the three ranks (32+32+8)
and folds each alpha/rank multiplier into the B matrix. The resulting rank-72
adapters use FP16. The shared local Qwen3.5-2B Q8_0 GGUF from Ollama
(e8bf47d40c5ba68baf8f3e503ee36710da6e8641cb0a670a508cff5b3f0cfbf7)
was requantized with llama-quantize --allow-requantize to Q4_K_M. This is
a mobile conversion. Quantization and additive composition may change outputs
from the original BF16 training and sequential merge pipeline. The local base
has not been independently matched to the exact Hugging Face training revision.

Run the commands from the repository root with Python 3.12 on Windows.
The build expects .scratch/android-tools (override LAYA_TOOLS) with the JDK
under jdk/jdk-17*/bin, build/android-15 (35.0.0), platform/android-35,
ndk/android-ndk-r28c, native/llama.cpp-b13373, utils/cmake/data/bin,
ninja/ninja.exe, bundle.jar (1.18.3) and ort (extracted onnxruntime-android
1.22.0 AAR). Python export dependencies are under the tools directory in py.

1. Place the converted base in android/out/models/base.gguf. Keep the current
   export inputs under .scratch/android-rft/{family,criminal}/{sft,dpo,rft}
   and verified.json in each domain directory. The conversion reads sweep.json
   from the existing .scratch/criminal-dpo-pilot worktree.
2. Run the following PowerShell commands.

~~~powershell
$env:PYTHONPATH="$PWD/.scratch/android-tools/native/llama.cpp-b13373/gguf-py;$PWD/.scratch/android-tools/py"
python android/export/specialists.py
python android/export/router.py
python android/export/corpus.py
python android/tests/check_router.py
python android/tests/check_index.py
python android/build.py
python android/verify.py
~~~

A normal rebuild writes out/Laya.apk and out/Laya.aab. The verified 2.0
release files and checksums are kept separately under out/release.

The router export uses the saved c-20261115-finalist-02/final/final-inference
weights, INT8 linear weights with floating-point activations and FP16 token
embeddings. The tokenizer and choice prefix are exported together. Retest routing
if either changes. Compile tests/VerifyCitations.java with src/CitationVerifier.java
and run app.laya.offline.VerifyCitations to exercise the citation guard.

Keep signing/laya.p12 and signing/laya.password private and backed up
separately. They are excluded from Git. The existing local signing key is reused.
No store release has been submitted. Test a direct installation and a Play
internal-track installation in airplane mode before shipping. Confirm first
launch, mixed routes, cancellation, no matches, import and restore on real
hardware. Desktop model probes and bundle validation do not test the Android UI.
