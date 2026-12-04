"""Verify final experiments offline, or rejudge any published candidate against its pinned data."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

from official_judge import IMAGE_ID, REVISION, judge_frozen, preflight


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
EXPERIMENTS = ("diagnostic-pair", "replay-gate", "human-diagnosis", "diagnosis-ablation", "tournament-trace")


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def verdicts(value):
    if isinstance(value, list):
        for child in value:
            yield from verdicts(child)
    if isinstance(value, dict):
        if "judge_image_id" in value and "candidate_sha256" in value:
            yield value
        else:
            for child in value.values():
                yield from verdicts(child)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", help="Full candidate SHA-256 from a receipt")
    parser.add_argument("--data", type=Path, help="Matching task JSON; use course data for full judging")
    args = parser.parse_args()
    if bool(args.candidate) != bool(args.data):
        parser.error("Use --candidate and --data together")
    files = {fingerprint(p): p for p in (HERE / "candidates").rglob("*.py")}
    matched = None
    for experiment in EXPERIMENTS:
        report = json.loads((EVIDENCE / (experiment + "-results.json")).read_bytes())
        if experiment != "tournament-trace":
            cohort = EVIDENCE / (experiment + "-cohort.json")
            if fingerprint(cohort) != (report.get("plan_sha") or report.get("cohort_sha256")):
                raise ValueError(f"{experiment}: cohort fingerprint mismatch")
        n = 0
        for v in verdicts(report):
            assert v["judge_revision"] == REVISION and v["judge_image_id"] == IMAGE_ID
            assert v["candidate_sha256"] in files
            assert (v["status"] == "accepted") == (v["passed"] == v["groups_available"] > 0)
            n += 1
            if v["candidate_sha256"] == args.candidate and fingerprint(args.data) == v["dataset_sha256"]:
                matched = v
        if not n:
            raise ValueError(f"{experiment}: missing receipts")
        print(f"{experiment}: {n} verified receipt entries")
    if args.candidate:
        if matched is None:
            raise ValueError("No receipt matches both hashes")
        preflight()
        task, stage = matched["task_id"], matched["stage"]
        with TemporaryDirectory() as tmp:
            trial = Path(tmp)
            shutil.copyfile(files[args.candidate], trial / f"{task}-{stage}.py")
            shutil.copyfile(args.data, trial / f"{task}.json")
            result = judge_frozen(task, stage, {"id": task, "sha256": matched["dataset_sha256"],
                "program_sha256": {stage: args.candidate}}, trial, trial, trial)
            for k in ("status", "passed", "groups_available"):
                if result.get(k) != matched[k]:
                    raise ValueError(f"Fresh verdict differs on {k}")
            print(json.dumps(result))


if __name__ == "__main__":
    main()
