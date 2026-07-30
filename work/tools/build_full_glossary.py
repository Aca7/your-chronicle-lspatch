#!/usr/bin/env python3
"""Build a source-first glossary and full name/label translation memory.

This does not edit the translation workbook. It creates review artifacts only:
one compact curated glossary view and one exhaustive source-term inventory.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.csv"
DRAFT = ROOT / "work/translation/fantasy_glossary.draft.csv"
FULL = ROOT / "work/translation/translation_name_memory.full-candidate.csv"
CONFLICTS = ROOT / "work/translation/fantasy_glossary.conflict-review.csv"
NONLEXICAL = ROOT / "work/translation/fantasy_glossary.nonlexical-ui.csv"
SUMMARY = ROOT / "work/translation/fantasy_glossary.coverage.md"

NAME_FIELDS = {"name", "Title", "UpgradeName", "SecondaryEquipmentName", "mobile name"}
WORD_RE = re.compile(r"(?<![A-Za-z])([A-Za-z][A-Za-z0-9'’./+-]*)(?![A-Za-z])")
MIXED_RE = re.compile(r"[A-Za-z一-鿿ぁ-ゟァ-ヿ]")


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip())


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    workbook = load_csv(WORKBOOK)
    draft = load_csv(DRAFT)
    draft_map = {clean(row["source_term"]): row for row in draft}

    # Name/label rows are the reliable glossary grain. Long multiline text is
    # deliberately excluded from the exhaustive term inventory.
    raw_source_rows = [
        row
        for row in workbook
        if row.get("ko", "").strip()
        and row.get("field") in NAME_FIELDS
        and "\n" not in row.get("en", "")
        and len(row.get("en", "")) <= 120
    ]
    nonlexical_rows = [
        row for row in raw_source_rows
        if not re.search(r"[A-Za-z가-힣一-鿿ぁ-ゟァ-ヿ]", row.get("en", ""))
    ]
    source_rows = [row for row in raw_source_rows if row not in nonlexical_rows]
    write_csv(
        NONLEXICAL,
        nonlexical_rows,
        ["source_file", "source_category", "row_number", "key", "field", "en", "ja", "zh", "ko", "context_json"],
    )

    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in source_rows:
        grouped[(clean(row["en"]), row["field"])].append(row)

    full_rows: list[dict[str, str]] = []
    for (source_term, field), rows in sorted(grouped.items(), key=lambda item: (item[0][0].lower(), item[0][1])):
        variants = Counter(clean(row["ko"]) for row in rows)
        canonical = draft_map.get(source_term, {}).get("canonical_ko", "")
        if not canonical:
            canonical = variants.most_common(1)[0][0]

        if source_term in draft_map:
            status = "curated-draft"
        elif len(variants) > 1:
            status = "conflict-review"
        else:
            status = "stable-candidate"

        source_files = sorted({row["source_file"] for row in rows})
        keys = sorted({row["key"] for row in rows})
        mixed = any(MIXED_RE.search(value) for value in variants)

        full_rows.append(
            {
                "source_term": source_term,
                "field": field,
                "canonical_ko_candidate": canonical,
                "current_ko_variants": " || ".join(f"{value} [{count}]" for value, count in variants.most_common()),
                "variant_count": str(len(variants)),
                "occurrence_count": str(len(rows)),
                "status": status,
                "mixed_script_flag": "yes" if mixed else "no",
                "source_files": " || ".join(source_files),
                "keys": " || ".join(keys),
            }
        )

    fields = [
        "source_term",
        "field",
        "canonical_ko_candidate",
        "current_ko_variants",
        "variant_count",
        "occurrence_count",
        "status",
        "mixed_script_flag",
        "source_files",
        "keys",
    ]
    write_csv(FULL, full_rows, fields)

    status_counts = Counter(row["status"] for row in full_rows)
    conflict_rows = [row for row in full_rows if row["status"] == "conflict-review"]
    mixed_rows = [row for row in full_rows if row["mixed_script_flag"] == "yes"]
    exact_curated = sum(1 for row in full_rows if row["status"] == "curated-draft")
    write_csv(CONFLICTS, conflict_rows, fields)

    # Component words are reported separately from exact phrase entries. This
    # catches non-collision cases such as White Wolf/Mud Wolf/Wolf Claw.
    component_counts: dict[str, int] = Counter()
    for row in source_rows:
        for token in set(token.lower() for token in WORD_RE.findall(row["en"])):
            component_counts[token] += 1
    high_signal_components = sorted(
        ((token, count) for token, count in component_counts.items() if count >= 2),
        key=lambda item: (-item[1], item[0]),
    )

    report = [
        "# 전체 용어 사전 커버리지 보고서",
        "",
        "## 생성 범위",
        "",
        f"- 원본 workbook: `{WORKBOOK.name}` ({len(workbook):,}행)",
        f"- 이름·라벨 inventory: {len(source_rows):,}행",
        f"- 단어가 아닌 UI 토큰 별도 보관: `{NONLEXICAL.name}` ({len(nonlexical_rows):,}행)",
        f"- 고유 영문+field 항목: {len(full_rows):,}개",
        f"- 기존 curated draft와 직접 연결된 항목: {exact_curated:,}개",
        f"- 별도 충돌 검토 목록: `{CONFLICTS.name}` ({len(conflict_rows):,}개)",
        "- 설명문 전체는 문장 번역 영역이므로 이 inventory에서 제외하고, 이름·라벨의 용어 일관성에 집중했다.",
        "",
        "## 상태별 분류",
        "",
        f"- `stable-candidate`: {status_counts['stable-candidate']:,}개 — 현재 한글 변형이 하나인 항목",
        f"- `conflict-review`: {status_counts['conflict-review']:,}개 — 같은 영문+field에 한글 변형이 둘 이상인 항목",
        f"- `curated-draft`: {status_counts['curated-draft']:,}개 — 사람이 작성한 판타지 사전 후보와 연결된 항목",
        f"- 혼합 문자 경고: {len(mixed_rows):,}개 — 정상적인 HP/EXP/DLC 같은 표기는 별도 판정 필요",
        "",
        "## 해석",
        "",
        "이 파일은 모든 항목을 잃지 않고 모아 둔 번역 메모리다. `canonical_ko_candidate`는 확정 번역이 아니라, curated 사전이 있으면 그 값을 우선하고 없으면 현재 가장 많이 쓰인 한글을 임시 후보로 넣은 값이다.",
        "",
        f"구성 단어 빈도 후보는 {len(high_signal_components):,}개이며, 이 목록을 사용해 전체 문구에서 같은 단어의 변형을 추가 검토할 수 있다.",
        "",
        "## 다음 적용 기준",
        "",
        "1. `fantasy_glossary.draft.csv`의 승인 항목을 먼저 확정한다.",
        "2. 이 파일의 `conflict-review`를 원문·field·key 문맥으로 검토한다.",
        "3. 확정된 항목만 translation workbook에 매핑한다.",
        "4. 적용 후 같은 검사를 반복해 신규 충돌과 혼합 문자를 확인한다.",
        "",
        "이번 생성 작업은 번역 workbook과 APK를 수정하지 않았다.",
    ]
    SUMMARY.write_text("\n".join(report) + "\n", encoding="utf-8")

    print(json.dumps({
        "workbook_rows": len(workbook),
        "inventory_rows": len(source_rows),
        "unique_source_field": len(full_rows),
        "status_counts": status_counts,
        "mixed_script_rows": len(mixed_rows),
        "full_path": str(FULL),
        "summary_path": str(SUMMARY),
        "conflict_path": str(CONFLICTS),
        "nonlexical_path": str(NONLEXICAL),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
