"""Ask the PFE test questions and measure the answers.

python scripts/evaluate_pfe.py [--name baseline] [--only pfe_001,pfe_002]

file_found / page_found: an expected article / article page is among the returned sources.
refusal_ok: "negative" questions are refused and the others are not.
Whether the answer text is right must be read by a person: compare "answer" with "expected".
Each result is saved at once, so running the same name again continues where it stopped.
"""
from __future__ import annotations

import argparse
import json
import time

from pfe_client import ROOT, DocuMindClient

QUESTIONS = ROOT / "evaluation" / "datasets" / "pfe_cbmir_questions.json"
REFUSAL = "I cannot find this information"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="baseline")
    parser.add_argument("--only")
    args = parser.parse_args()

    items = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    if args.only:
        items = [item for item in items if item["id"] in args.only.split(",")]
    output = ROOT / "evaluation" / "results" / f"pfe_{args.name}.json"
    results = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {}
    client = DocuMindClient()

    for item in items:
        if item["id"] in results:
            continue
        start = time.perf_counter()
        reply = client.post("/answer", json={"question": item["question"], "top_k": 5})
        returned = [(source["source_filename"], source["page_number"]) for source in reply["sources"]]
        expected = [(source["filename"], source["page"]) for source in item["expected_sources"]]
        refused = REFUSAL in reply["answer"]
        results[item["id"]] = {
            "question": item["question"],
            "type": item["type"],
            "expected": item["expected_answer"],
            "answer": reply["answer"],
            "sources": returned,
            "file_found": all(name in [r[0] for r in returned] for name, _ in expected) if expected else None,
            "page_found": all(pair in returned for pair in expected) if expected else None,
            "refusal_ok": refused == (item["type"] == "negative"),
            "seconds": round(time.perf_counter() - start, 1),
        }
        output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        row = results[item["id"]]
        print(item["id"], row["type"], "file", row["file_found"], "page", row["page_found"],
              "refusal_ok", row["refusal_ok"], f"{row['seconds']}s", flush=True)

    rows = list(results.values())
    for key in ("file_found", "page_found", "refusal_ok"):
        values = [row[key] for row in rows if row[key] is not None]
        print(f"{key}: {sum(values)}/{len(values)}")
    print("mean seconds:", round(sum(row["seconds"] for row in rows) / len(rows), 1))


if __name__ == "__main__":
    main()
