"""Replay the saved Week 5 model proposals through a locally running RSI-Flow."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4


EVIDENCE = Path(__file__).with_name("evidence")


def read(name):
    return json.loads((EVIDENCE / name).read_bytes())


def proposal(source):
    value = source["proposal"].strip()
    if value.startswith("```"):
        value = value.split("\n", 1)[1].removesuffix("```").strip()
    return json.loads(value)


def replay(url, number, arm, graph, settings):
    flow_id = "@week5.generated/W5_" + uuid4().hex
    body = {"caseNumber": number, "mode": "baseline" if arm == "signature" else "guided",
            "flowId": flow_id, "flow": graph, **settings}
    request = Request(url + "/api/week5-engine/run", json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=40) as response:
            data = json.load(response)
    except HTTPError as error:
        data = json.load(error)
    if data.get("result") is False or "flowId" not in data:
        if not data.get("message") and not data.get("error"):
            raise RuntimeError(f"Missing native rejection for case {number}: {data}")
        return "rejected", data
    if data["flowId"] != flow_id or not data["candidateReceipt"]["invocation"]:
        raise RuntimeError(f"Wrong native invocation for case {number}")
    return "passed" if data["verification"]["passed"] else "failed", data


def run(url, case):
    rows = read("prospective-structure-results.json")["rows"]
    counts = {condition: Counter() for condition in ("fixed", "checked", "checked_reused")}
    for row in rows:
        number = row["case_id"]
        if case is not None and case != number:
            continue
        for arm, original in row["proposals"].items():
            graph = proposal(original)
            for condition, archived in row["execution"][arm].items():
                if condition not in counts:
                    continue
                settings = {"checkApplicability": True} if condition != "fixed" else {}
                if condition == "checked_reused":
                    settings["reuseBaseline"] = True
                status, actual = replay(url, number, arm, graph, settings)
                if status != archived["status"]:
                    raise RuntimeError(f"{number} {arm} {condition}: expected {archived['status']}, got {status}")
                if status != "rejected":
                    if (actual["verification"] != archived["native"]["verification"]
                            or actual["candidateReceipt"]["program_sha256"] != row["program_sha256"]["revision"]):
                        raise RuntimeError(f"Candidate or expected output changed for {number}")
                counts[condition][status] += 1
        print(f"Case {number} ({row['id']}) reproduced", flush=True)
    if not any(counts.values()):
        raise SystemExit("Choose a case from 20 through 31")
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--backend", default="http://127.0.0.1:39915")
    parser.add_argument("--case", type=int)
    options = parser.parse_args()
    run(options.backend.rstrip("/"), options.case)
