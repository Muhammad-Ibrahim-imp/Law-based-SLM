"""Reserve a bounded Modal job, or reconcile its posted app-level charges."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL_PROFILES = ("criminal", "family", "extra")
FALLBACK = "eldrago1029"
CAPS = {"criminal": Decimal("8.00"), "family": Decimal("3.60"), "extra": Decimal("29.50"),
        FALLBACK: Decimal("29.50")}


def allowance(seconds):
    # A100-40 GB, two physical CPU cores and 24 GiB, with startup, shutdown and egress headroom.
    return (Decimal("0.00080") * (seconds + 310) + Decimal("0.06")).quantize(
        Decimal(".01"), rounding=ROUND_CEILING)


def existing():
    return [json.loads(path.read_bytes()) for path in (HERE / "jobs").glob("*.json")]


def available(profile):
    outstanding = sum(Decimal(str(row.get("final_usd", row["reserved_usd"])))
                      for row in existing() if row["profile"] == profile)
    return CAPS[profile] - outstanding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    reserve = actions.add_parser("reserve")
    reserve.add_argument("domain", choices=("criminal", "family"))
    reserve.add_argument("job")
    reserve.add_argument("input_path", type=Path)
    reserve.add_argument("seconds", type=int)
    actions.add_parser("billing")
    args = parser.parse_args()
    profile = os.environ["MODAL_PROFILE"]
    now = datetime.now(timezone.utc)
    if args.action == "billing":
        cmd = [sys.executable, "-m", "modal", "billing", "report", "--start", "2026-12-09",
               "--show-resources", "--resolution", "h", "--json"]
        report = json.loads(subprocess.check_output(cmd))
        result = []
        for job in existing():
            if job["profile"] == profile and job.get("app_id"):
                lines = [r for r in report if r["object_id"] == job["app_id"]]
                result.append(dict(job=job["job"], app_id=job["app_id"], lines=lines,
                                   posted_usd=str(sum(Decimal(str(r["cost"])) for r in lines))))
        (HERE / f"billing_{profile}.json").write_text(json.dumps(dict(checked_utc=now.isoformat(),
            jobs=result), indent=2), encoding="utf8")
        print([(j["job"], j["posted_usd"], len(j["lines"])) for j in result])
        return
    if not 1 <= args.seconds <= 3000 or not args.job.replace("-", "").isalnum():
        raise ValueError("Invalid time limit or job ID")
    directory = HERE / "jobs"
    directory.mkdir(exist_ok=True)
    lock = directory / "reservation.lock"
    lock.touch(exist_ok=False)
    try:
        reserve_usd = allowance(args.seconds)
        if profile not in (args.domain, "extra", FALLBACK) or reserve_usd > available(profile):
            raise ValueError(f"Cannot cover {reserve_usd} on {profile}; available {available(profile)}")
        if profile != args.domain and reserve_usd <= available(args.domain):
            raise ValueError("The domain account can cover this job")
        if profile == FALLBACK and reserve_usd <= available("extra"):
            raise ValueError("Extra can cover this job")
        digest = hashlib.sha256(args.input_path.read_bytes()).hexdigest()
        entry = dict(job=args.job, domain=args.domain, profile=profile, reserved_usd=float(reserve_usd),
                     input_sha256=digest, timeout=args.seconds, created_utc=now.isoformat())
        with (directory / f"{args.job}.json").open("x", encoding="utf8") as file:
            json.dump(entry, file, indent=2)
        print(entry)
    finally:
        lock.unlink()


if __name__ == "__main__":
    assert allowance(3000) == Decimal("2.71") and allowance(100) == Decimal(".39")
    main()
