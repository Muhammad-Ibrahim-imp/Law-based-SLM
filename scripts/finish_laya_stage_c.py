"""Resume the submitted Stage C run across authorized, credit-capped profiles."""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = "c-20261115-finalist-02"
OUTPUT = ROOT / "results/laya_routing" / RUN
FIRST_PROFILE = "spiritwolf786"
OTHER_PROFILES = ("SolitaryRehman", "muslimonly234-glitch", "muhammad-ibrahim-imp", "spiritwolf999",
                  "throat-choker", "abdulrehmanriaz29")
CREDIT_CAP = 29.50
GUARDED_RATE = 0.00083


def command(profile, module, *args, capture=False):
    env = {**os.environ, "MODAL_PROFILE": profile, "PYTHONUTF8": "1"}
    result = subprocess.run(
        [sys.executable, "-m", module, *map(str, args)], cwd=ROOT, env=env, check=True,
        stdout=subprocess.PIPE if capture else None, text=True, encoding="utf-8",
    )
    return result.stdout if capture else None


def modal_json(profile, *args):
    return json.loads(command(profile, "modal", *args, "--json", capture=True))


def wait_for_app(profile, app_id):
    print(f"Monitoring {app_id} on {profile}", flush=True)
    missing = 0
    while True:
        try:
            apps = modal_json(profile, "app", "list")
        except subprocess.CalledProcessError:
            print(f"Modal list failed for {profile}. Retrying in 60 seconds.", flush=True)
        else:
            app = next((app for app in apps if app["app_id"] == app_id), None)
            missing = missing + 1 if app is None else 0
            if app is not None and (
                app["state"] == "stopped"
                or (app["state"].startswith("ephemeral") and str(app.get("tasks")) == "0")
            ):
                return app
            if missing >= 10:
                raise RuntimeError(f"Could not verify app {app_id} in profile {profile}")
        time.sleep(60)


def timestamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def ensure_handoff_packed(profile):
    remote = f"/laya_routing/rlcd/{RUN}/handoff-chunks/manifest.json"
    try:
        command(profile, "modal", "volume", "ls", "law-slm-training", remote, capture=True)
        return
    except subprocess.CalledProcessError:
        pass
    billing = modal_json(profile, "billing", "summary")
    metered = float(billing["metered_cost"])
    billed = float(billing["billed_cost"])
    if billed > 0 or metered >= CREDIT_CAP - 0.10:
        raise RuntimeError(f"Cannot safely package handoff on {profile}; spending limit reached")
    print(f"Packing checkpoint transfer parts on {profile}", flush=True)
    output = command(profile, "modal", "run", "--quiet", "--detach", "--profile", profile,
                     "scripts/modal_laya_stage_c.py::run_pack", "--run-name", RUN, capture=True)
    match = re.search(r"Stage C packing app: (ap-[a-zA-Z0-9]+)", output)
    if match is None or "Stage C packing call:" not in output:
        raise RuntimeError("Could not verify the checkpoint packing app submission")
    wait_for_app(profile, match.group(1))
    command(profile, "modal", "volume", "ls", "law-slm-training", remote, capture=True)


def snapshot(profile, app_id, created_at, reuse_cache=None, saved_resume_parts=None):
    destination = OUTPUT / "handoffs" / f"{profile}-{app_id}-{timestamp()}"
    args = ["mirror", RUN, destination]
    if reuse_cache is not None:
        args.extend(("--reuse-cache", reuse_cache))
    if saved_resume_parts is not None:
        args.extend(("--saved-resume-parts", saved_resume_parts))
    command(profile, "scripts.laya_stage_c_artifacts", *args)
    phase = sorted(destination.glob("phase-*.json"))[-1]
    if int(phase.stem.split("-")[1]) / 1e9 < datetime.fromisoformat(created_at).timestamp():
        raise RuntimeError(f"The app exited without committing a new phase. Saved mirror at {destination}")
    return destination, json.loads(phase.read_text(encoding="utf-8"))


def available(profile, previous_phase_seconds=0):
    billing = modal_json(profile, "billing", "summary")
    metered = float(billing["metered_cost"])
    billed = float(billing["billed_cost"])
    print(f"{profile}: {metered:.2f} USD metered, {billed:.2f} USD billed", flush=True)
    if billed > 0:
        return 0
    if profile == "muslimonly234-glitch":
        applied = -float(billing["adjustments"]["credits"])
        remaining = 30.00 - applied - 0.60
        return max(0, min(37_500, int(remaining / 0.00079)))
    remaining = CREDIT_CAP - max(metered, previous_phase_seconds * GUARDED_RATE) - 1.5
    return max(0, min(32_000, int(remaining / GUARDED_RATE)))


def bring_manifest(profile):
    path = "/laya_routing/splits/manifest.json"
    try:
        command(profile, "modal", "volume", "ls", "law-slm-data", path, capture=True)
    except subprocess.CalledProcessError:
        command(profile, "modal", "volume", "put", "law-slm-data",
                ROOT / "dataset/laya_routing/splits/manifest.json", path)


def launch(profile, budget, *, test_ready=False):
    confirmed = command(profile, "modal", "profile", "current", capture=True).strip()
    if confirmed != profile:
        raise RuntimeError(f"Expected profile {profile}, found {confirmed}")
    args = ["run", "--quiet", "--detach", "--profile", profile, "scripts/modal_laya_stage_c.py::main",
            "--run-name", RUN, "--budget-seconds", budget, "--submit-only"]
    if test_ready:
        args.append("--test-ready")
    print(f"Submitting {profile} with a {budget:,}-second GPU cap", flush=True)
    output = command(profile, "modal", *args, capture=True)
    print(output, flush=True)
    match = re.search(r"Stage C Modal app: (ap-[a-zA-Z0-9]+)", output)
    if match is None or "Stage C preparation call:" not in output:
        raise RuntimeError("The next Stage C app requires manual confirmation before retrying")
    return match.group(1)


def record_run(profile, app_id, phase, billing):
    record = {"profile": profile, "app_id": app_id, "ended_utc": timestamp(), **phase,
              "billing": billing}
    with (OUTPUT / "phases.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def finish(profile, *, download=True):
    destination = OUTPUT / "final"
    if download:
        command(profile, "scripts.laya_stage_c_artifacts", "final", RUN, destination)
    result = json.loads((destination / "result.json").read_text(encoding="utf-8"))
    test = result["test"]["calibrated"]
    val = result["validation"]["calibrated"]
    relative = destination.relative_to(ROOT).as_posix()
    summary = (
        f"Stage C selected epoch {result['selection']['epoch']} and fitted a temperature "
        f"of `{result['calibration_temperature']:.6g}`. Calibrated validation "
        f"cross-entropy was {val['loss']:.6f}. Calibrated test cross-entropy "
        f"was {test['loss']:.6f} and test accuracy was {test['accuracy']:.2%}."
    )
    readme = ROOT / "README.md"
    report = ROOT / "reports/laya_rlcd_sweep.md"
    readme_text = readme.read_text(encoding="utf-8").replace(
        "The calibrated Stage C checkpoint and final metrics are pending.",
        summary + f" The verified model is saved locally under `{relative}/final-inference`.",
    )
    report_text = report.read_text(encoding="utf-8").replace(
        "Stage C calibration, held-out evaluation, and local checkpoint export\nare pending.",
        summary + "\n\n"
        f"On the held-out test, uncalibrated cross-entropy was {result['test']['uncalibrated']['loss']:.6f}. "
        f"Calibrated test Criminal Law recall was {test['classes']['Criminal Law']['recall']:.2%}, "
        f"Both recall was {test['classes']['Both']['recall']:.2%}, macro F1 {test['macro_f1']:.6f}, "
        f"and ECE {test['ece']:.6f}. Historical stock and supervised-head test accuracy "
        f"were 52.65% and 80.96%, with cross-entropy 1.055487 and 8.512382. "
        f"The final result includes both validation and test confusion matrices. "
        f"Verified inference weights and metrics are saved under `{relative}`.",
    )
    for path, body in ((readme, readme_text), (report, report_text)):
        temporary = path.with_suffix(".stage-c.tmp")
        temporary.write_text(body, encoding="utf-8")
        temporary.replace(path)
    print(summary, flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app_id", help="App ID of the submitted first profile")
    profiles = (FIRST_PROFILE, *OTHER_PROFILES)
    parser.add_argument("--profile", choices=profiles, default=FIRST_PROFILE,
                        help="Already submitted app's profile")
    parser.add_argument("--stopped-created-at", type=datetime.fromisoformat,
                        help="Creation timestamp of an independently verified stopped first app")
    parser.add_argument("--reuse-cache", type=Path, help="Reuse cached files with matching source checksums")
    parser.add_argument("--saved-resume-parts", type=Path, help="Reuse pieces of a partially downloaded checkpoint")
    parser.add_argument("--packing-app-id", help="Wait for this source app to finish packing the handoff")
    args = parser.parse_args()
    profile, app_id = args.profile, args.app_id
    remaining = iter(profiles[profiles.index(profile) + 1:])
    stopped = args.stopped_created_at
    if stopped is not None and stopped.tzinfo is None:
        parser.error("--stopped-created-at requires a timezone offset")
    if args.packing_app_id is not None:
        wait_for_app(profile, args.packing_app_id)
        command(profile, "modal", "volume", "ls", "law-slm-training",
                f"/laya_routing/rlcd/{RUN}/handoff-chunks/manifest.json", capture=True)
    while True:
        if stopped is None:
            created_at = wait_for_app(profile, app_id)["created_at"]
        else:
            created_at = stopped.isoformat()
            stopped = None
        ensure_handoff_packed(profile)
        local, phase = snapshot(profile, app_id, created_at, args.reuse_cache, args.saved_resume_parts)
        args.reuse_cache = local
        args.saved_resume_parts = None
        billing = modal_json(profile, "billing", "summary")
        record_run(profile, app_id, phase, billing)
        print(f"{profile} finished the phase. {phase}", flush=True)
        test_ready = (local / "calibration.json").is_file()
        if phase["status"] == "complete":
            finish(profile)
            return
        if phase["status"] not in ("paused", "calibrated, awaiting staged test"):
            raise RuntimeError(f"Stage C requires inspection. Saved phase at {local}")
        budget = available(profile, phase["seconds"]) if phase["status"].startswith("calibrated") else 0
        if budget < 600:
            for candidate in remaining:
                try:
                    budget = available(candidate)
                except subprocess.CalledProcessError:
                    print(f"Could not verify billing on {candidate}. Skipping this profile.", flush=True)
                    continue
                if budget >= 600:
                    bring_manifest(candidate)
                    command(candidate, "scripts.laya_stage_c_artifacts", "restore", RUN, local)
                    profile = candidate
                    break
            else:
                raise RuntimeError(f"Authorized profiles exhausted. Checkpoint mirror saved at {local}")
        if test_ready and not (local / "encoded/test/ready.json").is_file():
            command(profile, "scripts.stage_laya_data", "test", "--workers", 4)
        app_id = launch(profile, budget, test_ready=test_ready)


if __name__ == "__main__":
    main()
