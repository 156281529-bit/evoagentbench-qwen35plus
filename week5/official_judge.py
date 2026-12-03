"""Run a frozen LiveCodeBench row through the pinned, network-isolated Linux judge."""
import argparse
import base64
import io
import json
import os
from hashlib import sha256
from pathlib import Path
import pickle
import re
import shutil
import subprocess
import tempfile
import uuid
import zlib

JOB = Path(os.environ.get("WEEK5_FULL_JOB_DIR", "week5-full-test")).resolve()
DATA, PROGRAMS, MANIFEST = JOB / "data", JOB / "programs", JOB / "manifest.json"
REPO = Path(os.environ.get("WEEK5_LCB_CHECKOUT", "LiveCodeBench")).resolve()
VERIFY = Path(__file__).with_name("official_verify.py").resolve()
IMAGE = "pi-lcb-submission:py312"
REVISION = "28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24"


def digest(raw):
    return sha256(raw).hexdigest()


IMAGE_ID = "sha256:3ad394053adde58380477fb4d8dac6329b4559fd28c3af96fe77ae83a630919b"
VALID_TASK = re.compile(r"[a-zA-Z0-9_]{1,32}")


class DataOnlyUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"Unexpected class in pinned benchmark data: {module}.{name}")


def preflight():
    actual = subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", IMAGE], text=True).strip()
    revision = subprocess.check_output(["git", "-c", f"safe.directory={REPO.as_posix()}", "-C", str(REPO),
                                        "rev-parse", "HEAD"], text=True).strip()
    if actual != IMAGE_ID or revision != REVISION:
        raise RuntimeError("The pinned judge image or benchmark revision differs from the original experiment")
    return {"image_id": actual, "revision": revision}


def unpack(value):
    if value.lstrip().startswith("["):
        return json.loads(value)
    encoded = zlib.decompress(base64.b64decode(value))
    return json.loads(DataOnlyUnpickler(io.BytesIO(encoded)).load())


def judge(task, stage):
    if VALID_TASK.fullmatch(task) is None or stage not in ("baseline", "revision"):
        raise ValueError("Unknown task or candidate stage")
    manifest = json.loads(MANIFEST.read_bytes())
    item = next((item for item in manifest["tasks"] if item["id"] == task), None)
    if item is None:
        raise ValueError("Task is absent from the frozen prospective cohort")
    return judge_frozen(task, stage, item, DATA, PROGRAMS, JOB)


def judge_frozen(task, stage, item, data, programs, job):
    if VALID_TASK.fullmatch(task) is None or stage not in ("baseline", "revision") or item["id"] != task:
        raise ValueError("Invalid frozen task identity")
    raw = (data / f"{task}.json").read_bytes()
    if digest(raw) != item["sha256"]:
        raise RuntimeError("Pinned dataset row checksum differs")
    program = programs / f"{task}-{stage}.py"
    fingerprint = digest(program.read_bytes())
    if stage == "baseline" and item.get("archived_baseline") and fingerprint != item["archived_baseline"]["sha256"]:
        raise RuntimeError("Archived baseline checksum differs")
    if item.get("program_sha256") and fingerprint != item["program_sha256"][stage]:
        raise RuntimeError("Frozen program checksum differs")
    record = json.loads(raw)
    cases = json.loads(record["public_test_cases"]) + unpack(record["private_test_cases"])
    sample = {"input_output": json.dumps({"inputs": [x["input"] for x in cases], "outputs": [x["output"] for x in cases],
                                          "fn_name": json.loads(record["metadata"]).get("func_name")})}
    name = "week5-full-" + uuid.uuid4().hex[:14]
    with tempfile.TemporaryDirectory(prefix="judge-", dir=job) as temporary:
        trial = Path(temporary)
        shutil.copyfile(program, trial / "candidate.py")
        (trial / "sample.json").write_text(json.dumps(sample), encoding="utf-8")
        command = ["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only",
                   "--tmpfs", "/tmp:rw,size=128m", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                   "--memory", "2g", "--cpus", "2", "--pids-limit", "256", "--env", "PYTHONDONTWRITEBYTECODE=1",
                   "--mount", f"type=bind,source={REPO},target=/lcb,readonly",
                   "--mount", f"type=bind,source={trial},target=/trial",
                   "--mount", f"type=bind,source={VERIFY},target=/app/verify.py,readonly",
                   IMAGE_ID, "python", "/app/verify.py"]
        try:
            result = subprocess.run(command, capture_output=True, timeout=420, check=False)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=15, check=False)
            return {"task_id": task, "stage": stage, "status": "infrastructure_error", "reason": "container_timeout"}
        receipt = trial / "judge-result.json"
        if result.returncode or not receipt.is_file():
            reason = result.stderr.decode("utf-8", errors="replace").strip().splitlines()
            return {"task_id": task, "stage": stage, "status": "infrastructure_error",
                    "reason": (reason[-1] if reason else "missing native verdict")[:250]}
        verdict = json.loads(receipt.read_bytes())
    if verdict.get("judge_platform") != "Linux" or not verdict.get("total"):
        return {"task_id": task, "stage": stage, "status": "infrastructure_error", "reason": "missing Linux verdict"}
    meta = verdict.get("metadata") or {}
    accepted = verdict["reward"] == 1 and verdict["passed"] == len(cases)
    return {"task_id": task, "stage": stage, "status": "accepted" if accepted else "failed",
            "passed": verdict["passed"], "groups_evaluated": verdict["total"], "groups_available": len(cases),
            "error_code": meta.get("error_code"), "judge_platform": verdict["judge_platform"], "judge_python": verdict["judge_python"],
            "candidate_sha256": fingerprint, "dataset_sha256": item["sha256"], "judge_image_id": IMAGE_ID, "judge_revision": REVISION}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--task")
    parser.add_argument("--stage")
    args = parser.parse_args()
    print(json.dumps(preflight() if args.preflight else judge(args.task or "", args.stage or ""), ensure_ascii=True))
