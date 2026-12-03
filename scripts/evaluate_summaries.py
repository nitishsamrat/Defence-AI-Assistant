"""Score summarisation factual consistency on the synthetic set.

This loads the local GGUF model. It does not call a cloud API.
Use --limit to run a subset. Unrun items are reported as not executed.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.summarizer import summarize_text  # noqa: E402
from app.services.verifier import verify_summary  # noqa: E402
DATASET = ROOT / "data" / "eval" / "summary_test.json"
RESULTS = ROOT / "data" / "eval" / "results"


def fact_present(fact: str, summary: str) -> bool:
    return fact.lower() in summary.lower()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="Run only the first N items. 0 means all.")
    args = parser.parse_args()
    payload = json.loads(DATASET.read_text(encoding="utf-8"))
    items = payload["items"]
    selected = items if args.limit <= 0 else items[: args.limit]
    rows = []
    faithful = 0
    fact_hits = 0
    fact_total = 0
    for item in selected:
        source = f"[Page {item['page']}]\n{item['text']}"
        result = summarize_text(source)
        verification = verify_summary(result["summary"], source)
        supported = verification["unsupported_count"] == 0
        if supported:
            faithful += 1
        required = item["required_facts"]
        present = [fact for fact in required if fact_present(fact, result["summary"])]
        fact_hits += len(present)
        fact_total += len(required)
        rows.append(
            {
                "id": item["id"],
                "summary": result["summary"],
                "model_chunk_output": result["chunks"][0]["model_output"] if result["chunks"] else "",
                "faithful": supported,
                "unsupported": verification["unsupported"],
                "required_facts": required,
                "facts_present": present,
                "fact_recall": (len(present) / len(required)) if required else None,
            }
        )
    report = {
        "task": "summarisation_factual_consistency",
        "dataset_size": len(items),
        "executed": len(selected),
        "not_executed": len(items) - len(selected),
        "faithful_summaries": faithful,
        "faithfulness": round(faithful / len(selected), 4) if selected else None,
        "required_facts_present": fact_hits,
        "required_facts_total": fact_total,
        "fact_recall": round(fact_hits / fact_total, 4) if fact_total else None,
        "model_was_finetuned": False,
        "items": rows,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / "summary_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Executed {len(selected)} of {len(items)} summary items.")
    print(f"Faithfulness (no unsupported sentence): {faithful}/{len(selected)}")
    if fact_total:
        print(f"Required-fact recall: {fact_hits}/{fact_total} = {report['fact_recall']:.2%}")
    else:
        print("No required facts in the executed slice.")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
