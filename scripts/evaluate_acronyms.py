"""Score the acronym resolver on the held-out file. No model is loaded."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.acronyms import resolve_acronyms  # noqa: E402
DATASET = ROOT / "data" / "eval" / "acronym_test.json"
RESULTS = ROOT / "data" / "eval" / "results"


def main() -> None:
    payload = json.loads(DATASET.read_text(encoding="utf-8"))
    failures = []
    correct = 0
    for item in payload["items"]:
        found = resolve_acronyms(item["text"])
        matches = [row for row in found if row["key"] == item["target"]]
        if item["expected_status"] == "absent":
            ok = len(matches) == 0
            actual = "absent" if ok else matches[0]["status"]
            meaning = None if ok else matches[0]["meaning"]
        elif not matches:
            ok = False
            actual = "absent"
            meaning = None
        else:
            row = matches[0]
            actual = row["status"]
            meaning = row["meaning"]
            ok = actual == item["expected_status"] and (
                item["expected_meaning"] is None
                or meaning.lower() == item["expected_meaning"].lower()
            )
        if ok:
            correct += 1
        else:
            failures.append(
                {
                    "id": item["id"],
                    "text": item["text"],
                    "expected_status": item["expected_status"],
                    "expected_meaning": item["expected_meaning"],
                    "actual_status": actual,
                    "actual_meaning": meaning,
                }
            )
    total = len(payload["items"])
    report = {
        "task": "acronym_expansion",
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 4) if total else 0,
        "failures": failures,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / "acronym_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Acronym accuracy: {correct}/{total} = {report['accuracy']:.2%}")
    print(f"Failures: {len(failures)}")
    for failure in failures:
        print(f"  {failure['id']}: expected {failure['expected_status']} {failure['expected_meaning']!r}")
        print(f"    actual {failure['actual_status']} {failure['actual_meaning']!r}")
        print(f"    text: {failure['text']}")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
