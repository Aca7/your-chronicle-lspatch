#!/usr/bin/env python3
"""Merge completed targeted reviews without applying any workbook changes."""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CANDIDATES = ROOT / "work/translation/targeted_translation_review_candidates.csv"
DEFAULT_RESULTS = ROOT / "work/translation/targeted-review-batches"
DEFAULT_OUTPUT = ROOT / "work/translation/targeted_translation_review_merged.csv"
DEFAULT_ACTIONS = ROOT / "work/translation/targeted_translation_action_candidates.csv"

PLACEHOLDER_RE = re.compile(r"\{[^{}]*\}|<[^<>]+>|\\n|%\w+|\[[^\[\]]+\]")


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sig(text: str) -> Counter[str]:
    return Counter(PLACEHOLDER_RE.findall(text or ""))


def edit_ratio(before: str, after: str) -> float:
    if not before and not after:
        return 1.0
    return SequenceMatcher(None, before or "", after or "").ratio()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--actions", type=Path, default=DEFAULT_ACTIONS)
    args = parser.parse_args()

    candidates = {row["candidate_id"]: row for row in read(args.candidates)}
    merged: list[dict[str, str]] = []
    seen: set[str] = set()
    result_files = sorted(args.results_dir.glob("target-*.result.csv"))
    for path in result_files:
        for result in read(path):
            candidate_id = result.get("candidate_id", "")
            if candidate_id not in candidates or candidate_id in seen:
                continue
            seen.add(candidate_id)
            candidate = candidates[candidate_id]
            before = candidate.get("ko", "")
            after = result.get("corrected_ko", "")
            has_proposal = bool(after.strip()) and after != before
            placeholders_preserved = sig(before) == sig(after) if has_proposal else True
            ratio = edit_ratio(before, after) if has_proposal else 1.0
            verdict = result.get("verdict", "")
            if verdict == "confirmed-typo" and has_proposal and placeholders_preserved:
                action = "safe-typo-candidate"
            elif verdict == "translation-issue" and has_proposal and placeholders_preserved:
                action = "meaning-review-candidate"
            elif verdict in {"term-conflict", "context-review"}:
                action = "manual-context-candidate"
            elif verdict == "confirmed-typo" and not placeholders_preserved:
                action = "blocked-placeholder-change"
            else:
                action = "retain-only"
            merged.append({
                **candidate,
                "second_verdict": verdict,
                "second_confidence": result.get("confidence", ""),
                "second_corrected_ko": after,
                "second_rationale": result.get("rationale", ""),
                "second_batch": result.get("target_batch_id", path.stem),
                "has_proposal": "yes" if has_proposal else "no",
                "placeholders_preserved": "yes" if placeholders_preserved else "no",
                "proposal_similarity": f"{ratio:.4f}",
                "recommended_action": action,
            })

    merged.sort(key=lambda row: (row["recommended_action"], row["candidate_id"]))
    fields = list(merged[0]) if merged else []
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(merged)

    actions = [row for row in merged if row["recommended_action"] in {"safe-typo-candidate", "meaning-review-candidate", "manual-context-candidate", "blocked-placeholder-change"}]
    action_fields = [
        "candidate_id", "recommended_action", "second_verdict", "second_confidence", "has_proposal",
        "placeholders_preserved", "proposal_similarity", "ko", "second_corrected_ko", "second_rationale",
        "source_file", "row_number", "key", "field", "en", "ja", "zh", "candidate_reason_codes",
    ]
    with args.actions.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=action_fields)
        writer.writeheader()
        writer.writerows({field: row.get(field, "") for field in action_fields} for row in actions)

    print(f"result_files={len(result_files)} merged_rows={len(merged)}")
    print(f"merged_counts={dict(Counter(row['second_verdict'] for row in merged))}")
    print(f"action_counts={dict(Counter(row['recommended_action'] for row in merged))}")
    print(f"output={args.output}")
    print(f"actions={args.actions}")


if __name__ == "__main__":
    main()
