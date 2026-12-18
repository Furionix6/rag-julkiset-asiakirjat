"""Evaluation suite: run against a built index. Exits non-zero below the thresholds, so CI fails.

Checks per question (evals/questions.jsonl):
- retrieval: is `expected_doc` among the retrieved sources?
- answer: does the answer contain every `must_contain` term (case-insensitive)?
- refusal: for `expect_no_answer` questions, does the answer say it was not found in the documents?

Next step (milestone 2): add an LLM-as-judge faithfulness score, e.g. with Ragas or DeepEval, using the
`contexts` that answer() returns.
"""

import json
import sys
from pathlib import Path

from rag_docs.answer import answer
from rag_docs.config import Settings
from rag_docs.store import VectorStore

MIN_RETRIEVAL_HIT_RATE = 0.8
MIN_ANSWER_PASS_RATE = 0.7
REFUSAL_MARKERS = ("en löydä", "ei löydy", "ei sisällä")


def main() -> int:
    settings = Settings.from_env()
    store = VectorStore.load(settings.index_dir)
    lines = Path(__file__).with_name("questions.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip() and not line.startswith('{"question": "TODO')]

    retrieval_total = retrieval_hits = answer_total = answer_passes = 0
    for case in cases:
        result = answer(case["question"], store, settings)
        text = (result["answer"] or "").lower()

        if case.get("expected_doc"):
            retrieval_total += 1
            hit = case["expected_doc"] in {s["doc_id"] for s in result["sources"]}
            retrieval_hits += hit
        else:
            hit = None

        answer_total += 1
        if case.get("expect_no_answer"):
            passed = any(marker in text for marker in REFUSAL_MARKERS)
        else:
            passed = all(term.lower() in text for term in case.get("must_contain", []))
        answer_passes += passed

        print(f"{'PASS' if passed else 'FAIL'}  retrieval={hit}  {case['question']}")

    retrieval_rate = retrieval_hits / retrieval_total if retrieval_total else 1.0
    answer_rate = answer_passes / answer_total if answer_total else 0.0
    print(f"\nRetrieval hit rate: {retrieval_rate:.0%} (min {MIN_RETRIEVAL_HIT_RATE:.0%})")
    print(f"Answer pass rate:   {answer_rate:.0%} (min {MIN_ANSWER_PASS_RATE:.0%})")
    return 0 if retrieval_rate >= MIN_RETRIEVAL_HIT_RATE and answer_rate >= MIN_ANSWER_PASS_RATE else 1


if __name__ == "__main__":
    sys.exit(main())
