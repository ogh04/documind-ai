"""Load PFE articles into DocuMind: upload, process, index.

python scripts/load_articles.py --questions   only the articles used by the test questions
python scripts/load_articles.py               every PDF in data/articles

Loaded articles are recorded in data/loaded.json, so a second run skips them.
Delete that file if the database is emptied.
"""
from __future__ import annotations

import argparse
import json
import shutil
import time

from pfe_client import ROOT, DocuMindClient

ARTICLES = ROOT / "data" / "articles"
MANIFEST = ROOT / "data" / "loaded.json"
MIN_FREE_GB = 3.2
QUESTIONS = ROOT / "evaluation" / "datasets" / "pfe_cbmir_questions.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", action="store_true")
    args = parser.parse_args()

    names = sorted(path.name for path in ARTICLES.glob("*.pdf"))
    if args.questions:
        items = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        needed = {source["filename"] for item in items for source in item["expected_sources"]}
        names = [name for name in names if name in needed]

    loaded = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    client = DocuMindClient()

    for number, name in enumerate(names, start=1):
        if name in loaded:
            continue
        free_gb = shutil.disk_usage(ROOT).free / 1024**3
        if free_gb < MIN_FREE_GB:
            print(f"Stopped: only {free_gb:.1f} GB of disk space left. Free some space and run this again.")
            break
        start = time.perf_counter()
        try:
            content = (ARTICLES / name).read_bytes()
            document = client.post("/documents/upload", files={"file": (name, content, "application/pdf")})
            processed = client.post(f"/documents/{document['id']}/process")
            client.post(f"/documents/{document['id']}/index")
        except Exception as error:
            print(f"[{number}/{len(names)}] FAILED {name}: {error}", flush=True)
            continue
        loaded[name] = {"document_id": document["id"], "chunks": processed["chunk_count"]}
        MANIFEST.write_text(json.dumps(loaded, ensure_ascii=False, indent=2), encoding="utf-8")
        seconds = time.perf_counter() - start
        print(f"[{number}/{len(names)}] {processed['chunk_count']} chunks, {seconds:.0f}s  {name}", flush=True)


if __name__ == "__main__":
    main()
