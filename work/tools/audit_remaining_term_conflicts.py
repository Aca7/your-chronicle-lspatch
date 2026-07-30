#!/usr/bin/env python3
"""Report exact-source translation conflicts left for manual/context review."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.typo-glossary.csv"
CSV_OUT = ROOT / "work/translation/fantasy_glossary.remaining-conflicts.csv"
REPORT_OUT = ROOT / "work/translation/fantasy_glossary.remaining-conflicts.md"


def main() -> None:
    with WORKBOOK.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    groups: dict[tuple[str, str], dict[str, list[dict[str, str]]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        en = row["en"].strip()
        ko = row["ko"].strip()
        if en and ko:
            groups[(en, row["field"])][ko].append(row)

    findings = []
    for (en, field), variants in groups.items():
        if len(variants) < 2:
            continue
        classification = "문맥·문장 검토"
        if field == "name" and len(en) <= 80 and en != ">":
            classification = "수동 이름 검토"
        findings.append(
            {
                "source_term": en,
                "field": field,
                "classification": classification,
                "variant_count": str(len(variants)),
                "occurrence_count": str(sum(len(items) for items in variants.values())),
                "variants": " || ".join(f"{ko} [{len(items)}]" for ko, items in variants.items()),
                "keys": " || ".join(sorted({item["key"] for items in variants.values() for item in items})),
            }
        )

    findings.sort(key=lambda item: (-int(item["occurrence_count"]), item["source_term"], item["field"]))
    with CSV_OUT.open("w", encoding="utf-8", newline="") as handle:
        fields = list(findings[0]) if findings else ["source_term", "field", "classification", "variant_count", "occurrence_count", "variants", "keys"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(findings)

    classifications = defaultdict(int)
    for item in findings:
        classifications[item["classification"]] += 1
    report = [
        "# 판타지 용어 충돌 잔여 검토",
        "",
        f"대상: `{WORKBOOK.name}` {len(rows):,}행",
        "",
        f"- 동일 영문·field에 복수 한국어가 남은 그룹: {len(findings):,}개",
        f"- 잔여 발생 행: {sum(int(item['occurrence_count']) for item in findings):,}행",
        "",
        "자동 통일을 멈춘 이유별 그룹 수:",
        "",
    ]
    for label, count in sorted(classifications.items()):
        report.append(f"- {label}: {count:,}개")
    report += [
        "",
        "이 목록은 이미 적용 승인된 오타·핵심 용어 규칙을 다시 적용한 뒤에도 남은 항목이다.",
        "문장 전체의 번역 차이, `구슬`처럼 일반 명사인 항목, OOPArts의 일부 문자열처럼 동일한 한글 조각이 다른 단어에 포함된 경우는 자동 통일 대상에서 제외했다.",
    ]
    REPORT_OUT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"groups={len(findings)} rows={sum(int(item['occurrence_count']) for item in findings)} classifications={dict(classifications)}")


if __name__ == "__main__":
    main()
