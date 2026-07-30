#!/usr/bin/env python3
"""Merge disjoint typo-agent results and derive overlapping rare-token results."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CANDIDATES = ROOT / "work/translation/pure_typo_candidates.csv"
BASE = ROOT / "work/translation/pure_typo_candidates.validated.csv"
REPEATED = ROOT / "work/translation/pure_typo_candidates.validated.repeated-syllable.csv"
PUNCT = ROOT / "work/translation/pure_typo_candidates.validated.unbalanced-punctuation.csv"
RARE = ROOT / "work/translation/pure_typo_candidates.validated.rare-repeated-token.csv"
ALL = ROOT / "work/translation/pure_typo_candidates.validated.all.csv"
REPORT = ROOT / "work/translation/pure_typo_validation_report.all.md"

FIELDS = ["candidate_id", "verdict", "confidence", "source_file", "row_number", "key", "field", "token", "reason", "en", "ja", "zh", "ko", "corrected_ko", "rationale"]


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def identity(row: dict[str, str]) -> tuple[str, str, str, str, str]:
    return tuple(row[k] for k in ("source_file", "row_number", "key", "field", "token"))


def main() -> None:
    candidates = read(CANDIDATES)
    base = read(BASE)
    repeated = read(REPEATED)
    punct = read(PUNCT)
    validated_by_identity = {identity(row): row for row in [*base, *repeated, *punct]}

    rare_candidates = [row for row in candidates if row["kind"] == "rare-repeated-token"]
    rare_rows: list[dict[str, str]] = []
    for number, candidate in enumerate(rare_candidates, start=1):
        source = validated_by_identity.get(identity(candidate))
        if source is None:
            raise SystemExit(f"rare candidate was not covered by repeated-token validation: {identity(candidate)}")
        row = {field: source.get(field, "") for field in FIELDS}
        row["candidate_id"] = f"RARE-{number:03d}"
        row["reason"] = candidate["reason"]
        row["rationale"] = f"반복 음절/반복 어절 검증 결과를 재사용함: {source['rationale']}"
        rare_rows.append(row)

    with RARE.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rare_rows)

    all_rows = [*base, *repeated, *punct, *rare_rows]
    with ALL.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)

    counts = Counter(row["verdict"] for row in all_rows)
    report = [
        "# 유어 크로니클 오타 후보 전체 검증 보고",
        "",
        "오타 후보 생성기의 종류별 행을 에이전트 검증 결과로 합쳤다. `rare-repeated-token`은 반복 음절/반복 어절 후보의 부분집합이므로 해당 검증 결과를 재사용했다.",
        "",
        f"- 원시 후보 행: {len(candidates):,}",
        f"- 검증 결과 행: {len(all_rows):,}",
        f"- confirmed-typo: {counts['confirmed-typo']:,}",
        f"- valid-expression: {counts['valid-expression']:,}",
        f"- context-review: {counts['context-review']:,}",
        "",
        "이번 자동 후보군에서는 추가 확정 오타가 발견되지 않았다. 이는 번역 전체가 오타 없음이라는 뜻이 아니라, 후보 생성 규칙으로 포착된 범위의 판정 결과다.",
        "",
        f"세부 결과: `{ALL.name}`",
    ]
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"candidate_rows={len(candidates)} validated_rows={len(all_rows)} counts={dict(counts)}")


if __name__ == "__main__":
    main()
