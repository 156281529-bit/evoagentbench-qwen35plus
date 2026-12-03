"""Recompute Week 5 follow-up scores. Optionally rejudge one frozen new-task submission."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from official_judge import IMAGE_ID, REVISION, judge_frozen, preflight


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
CANDIDATES = HERE / "candidates"
ARMS = ("initial", "plain", "diagnosed")


def read(name):
    return json.loads((EVIDENCE / (name + ".json")).read_bytes())


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def accepted(receipt, candidate=None):
    require(receipt["judge_revision"] == REVISION and receipt["judge_image_id"] == IMAGE_ID, "Judge mismatch")
    require(receipt["status"] in ("accepted", "failed"), "Incomplete verdict")
    if candidate is not None:
        require(fingerprint(candidate) == receipt["candidate_sha256"], f"Candidate changed: {candidate}")
    passed = receipt["status"] == "accepted"
    require(not passed or receipt["passed"] == receipt["groups_available"] > 0, "Invalid accepted receipt")
    return passed


def check_fixed():
    first = {r["id"]: r["revision"] for r in read("first19-official-results")["cases"]}
    rest = {r["id"]: r.get("revision") or r["baseline"] for r in read("remaining-67-official-results")["cases"]}
    require(len(first) == 19 and len(rest) == 67 and first.keys().isdisjoint(rest), "Invalid cohort")
    original = {**first, **rest}
    total = sum(accepted(v) for v in original.values())
    upgraded = set()
    for file, field in (("counterexample-formal-repairs", "after"), ("gated-reference-results", "after_official")):
        for row in read(file)["cases"]:
            rec = row.get(field)
            if rec is None:
                continue
            task = row["id"]
            require(original[task]["dataset_sha256"] == rec["dataset_sha256"], f"Data mismatch: {task}")
            if accepted(rec, CANDIDATES / "reference" / (task + ".py")):
                require(not accepted(original[task]) and task not in upgraded, f"Not a new repair: {task}")
                upgraded.add(task)
    print(f"Fixed cohort: {total}/86 -> {total + len(upgraded)}/86 ({', '.join(sorted(upgraded))})")


def check_selection():
    paired = read("confirmation-pairs-results")
    selective = read("selective-repair-results")
    cohort_sha = fingerprint(EVIDENCE / "confirmation-pairs-fixtures.json")
    require(paired["cohort_sha256"] == selective["cohort_sha256"] == cohort_sha, "Selection cohort changed")
    scores = [0, 0, 0]
    actions = 0
    for pair, auto in zip(paired["cases"], selective["cases"], strict=True):
        require(pair["id"] == auto["id"], "Different selection cases")
        for i, (row, choice) in enumerate(((pair, 1), (pair, pair["action"]["evidence_key"]),
                                           (auto, auto["action"]["evidence_key"]))):
            rec = row["trials"][str(choice)]["official"]
            scores[i] += accepted(rec)
        actions += auto["action"]["human_actions"]
    print(f"Selection (auto, human, selective): {scores} / {len(paired['cases'])}; "
          f"confirmations {len(paired['cases'])} -> {actions}")


def check_new(task, arm, data_dir):
    results = read("second-revision-results")
    manifest = read("second-revision-cohort")
    require(results["cohort_sha256"] == fingerprint(EVIDENCE / "second-revision-cohort.json"), "New cohort changed")
    scores = {a: set() for a in ARMS}
    count = 0
    rerun = None
    for item, row in zip(manifest["tasks"], results["cases"], strict=True):
        identifier = item["id"]
        require(row["id"] == identifier, "New task mismatch")
        for a in ARMS:
            trial = row[a]
            if trial["state"] in ("generation_failure", "no_initial"):
                continue
            directory = CANDIDATES / "second-revision" / a
            receipt = trial["official"]
            require(receipt["dataset_sha256"] == item["sha256"], "New task data mismatch")
            if accepted(receipt, directory / f"{identifier}-revision.py"):
                scores[a].add(identifier)
            count += 1
            if (identifier, a) == (task, arm):
                rerun = (item, directory, receipt)
    print(f"New cohort of {len(manifest['tasks'])}, {count} frozen programs: "
          + ", ".join(f"{a}={len(scores[a])}" for a in ARMS))
    for a in ARMS[1:]:
        print(f"{a}: gained {sorted(scores[a] - scores['initial'])}, lost {sorted(scores['initial'] - scores[a])}")
    if task:
        require(rerun is not None, "No generated candidate for this selection")
        item, directory, receipt = rerun
        preflight()
        with TemporaryDirectory() as tmp:
            frozen = {**item, "program_sha256": {"revision": receipt["candidate_sha256"]}}
            result = judge_frozen(task, "revision", frozen, data_dir, directory, Path(tmp))
        print(json.dumps(result))
        require(result["status"] == receipt["status"], "Fresh verdict differs from the archive")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task")
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--data-dir", type=Path)
    args = parser.parse_args()
    if any((args.task, args.arm, args.data_dir)) and not all((args.task, args.arm, args.data_dir)):
        parser.error("--task, --arm and --data-dir are required together")
    check_fixed()
    check_selection()
    check_new(args.task, args.arm, args.data_dir)
