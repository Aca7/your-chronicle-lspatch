#!/usr/bin/env python3
"""Audit all translated fields for known typos, residue, and glossary variants."""

from __future__ import annotations

import csv
import re
import argparse
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.csv"
DEFAULT_FINDINGS = ROOT / "work/translation/full_text_terminology_findings.csv"
DEFAULT_REPORT = ROOT / "work/translation/full_text_terminology_audit.md"

# These are audit rules, not automatic replacements. Some variants are valid
# in a specific context, so each finding remains reviewable before applying.
RULES = [
    ("typo", "아동료", "동료", "명백한 오탈자"),
    ("typo", "노르n", "노른", "혼합 문자 오염"),
    ("residue", "와이즈그ローブ", "와이즈그로브", "일본어 문자 잔류"),
    ("residue", "엘이シ아", "엘이시아", "일본어 문자 잔류"),
    ("residue", "市場の日記", "시장 일기", "일본어 문장 잔류"),
    ("residue", "エギルと話す", "에길과 대화", "일본어 문장 잔류"),
    ("residue", "シグルズと話す", "시구르드와 대화", "일본어 문장 잔류"),
    ("residue", "守護者", "수호자", "한자 잔류"),
    ("residue", "瘴氣", "마기", "한자 잔류·용어 검토"),
    ("residue", "瘴氣(장기)", "마기", "한자 잔류·용어 검토"),
    ("residue", "來世", "다음 생", "한자 잔류"),
    ("variant", "리서치", "연구", "게임 자원명 통일 후보"),
    ("variant", "드랍", "드롭", "표기 통일 후보"),
    ("variant", "울프", "늑대", "종족명 통일 후보"),
    ("variant", "화이트 울프", "흰 늑대", "종족명 통일 후보"),
    ("variant", "머드 울프", "진흙 늑대", "종족명 통일 후보"),
    ("variant", "울프 클로", "늑대의 발톱", "종족명 통일 후보"),
    ("variant", "울프 바이트", "늑대의 물기", "종족명 통일 후보"),
    ("variant", "리저드", "리자드", "종족명 음역 통일 후보"),
    ("variant", "리저드맨", "리자드맨", "종족명 음역 통일 후보"),
    ("variant", "트런트", "트렌트", "종족명 음역 통일 후보"),
    ("variant", "트랜트", "트렌트", "종족명 음역 통일 후보"),
    ("variant", "와이버른", "와이번", "종족명 음역 통일 후보"),
    ("variant", "레서 와이번", "하급 와이번", "수식어 번역 통일 후보"),
    ("variant", "섀도우 비스트", "그림자 야수", "종족명 번역 통일 후보"),
    ("variant", "섀도 비스트", "그림자 야수", "종족명 번역 통일 후보"),
    ("variant", "그리디 비스트", "탐욕의 야수", "종족명 번역 통일 후보"),
    ("variant", "레이지 고블린", "분노의 고블린", "종족명 번역 통일 후보"),
    ("variant", "암흑 의식", "어둠의 의식", "핵심 시스템 용어 통일 후보"),
    ("variant", "성스러운 의식", "신성한 의식", "핵심 시스템 용어 통일 후보"),
    ("variant", "정령 신전", "정령의 사당", "시설명 통일 후보"),
    ("variant", "정령의 신전", "정령의 사당", "시설명 통일 후보"),
    ("variant", "엘리멘탈 마스터", "정령술의 대가", "칭호 통일 후보"),
    ("variant", "오리할콘", "오리하르콘", "판타지 금속명 통일 후보"),
    ("variant", "아스트랄계", "아스트랄 세계", "세계명 통일 후보"),
    ("variant", "큐 슬롯", "대기열 슬롯", "UI 용어 통일 후보"),
    ("context", "오브", "보주", "문맥 검토: 마법 물체명"),
    ("context", "구슬", "보주", "문맥 검토: 일반 구슬과 구분"),
    ("context", "몬스터", "마물", "문맥 검토: 튜토리얼 기술 용어 예외 가능"),
    ("context", "드래곤", "용", "문맥 검토: 고유명은 별도 결정"),
    ("context", "테이머", "조련사", "문맥 검토: 직업명 체계"),
    ("context", "소서러", "마법사", "문맥 검토: 직업명 체계"),
    ("context", "프리스트", "사제", "문맥 검토: 종교 직업명 체계"),
]

MIXED_RE = re.compile(r"[A-Za-z一-鿿ぁ-ゟァ-ヿ]")


def load_rows(workbook: Path) -> list[dict[str, str]]:
    with workbook.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--findings", type=Path, default=DEFAULT_FINDINGS)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    rows = load_rows(args.workbook)
    findings: list[dict[str, str]] = []
    rule_counts = Counter()
    for row in rows:
        ko = row.get("ko", "")
        if not ko.strip():
            continue
        for kind, pattern, suggestion, note in RULES:
            count = ko.count(pattern)
            if not count:
                continue
            rule_counts[(kind, pattern)] += count
            findings.append(
                {
                    "kind": kind,
                    "pattern": pattern,
                    "suggestion": suggestion,
                    "note": note,
                    "occurrences_in_row": str(count),
                    "source_file": row["source_file"],
                    "row_number": row["row_number"],
                    "key": row["key"],
                    "field": row["field"],
                    "en": row["en"],
                    "ko": ko,
                }
            )

    with args.findings.open("w", encoding="utf-8", newline="") as handle:
        fields = list(findings[0]) if findings else ["kind", "pattern", "suggestion", "note", "occurrences_in_row", "source_file", "row_number", "key", "field", "en", "ko"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(findings)

    all_mixed = []
    for row in rows:
        ko = row.get("ko", "")
        if ko.strip() and MIXED_RE.search(ko):
            all_mixed.append(row)

    report = [
        "# 전체 텍스트 용어 감사",
        "",
        f"대상: `{args.workbook.name}` {len(rows):,}행 전체. 이름·라벨뿐 아니라 설명·도움말·공지·전투 로그까지 검사했다.",
        "",
        f"- 규칙 발견 행: {len(findings):,}행",
        f"- 규칙이 잡은 실제 문자열 발생 수: {sum(rule_counts.values()):,}회",
        f"- 전체 혼합 문자 행: {len(all_mixed):,}행 (HP/EXP/DLC/태그 등 정상 표기 포함)",
        "",
        "## 판정",
        "",
        f"- 명백한 오탈자·잔류 후보: {sum(n for (kind, _), n in rule_counts.items() if kind in {'typo', 'residue'}):,}회",
        f"- 표기 통일 후보: {sum(n for (kind, _), n in rule_counts.items() if kind == 'variant'):,}회",
        f"- 문맥 검토 후보: {sum(n for (kind, _), n in rule_counts.items() if kind == 'context'):,}회",
        "",
        "## 규칙별 발생 수",
        "",
    ]
    for (kind, pattern), count in sorted(rule_counts.items(), key=lambda item: (-item[1], item[0][1])):
        report.append(f"- `{kind}` `{pattern}`: {count}회")
    report += [
        "",
        "이번 감사는 자동 치환하지 않았다. `typo/residue`는 우선 수정 후보이고, `variant/context`는 원문·field·게임 화면을 확인한 뒤 적용해야 한다.",
    ]
    args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"rows={len(rows)} findings={len(findings)} occurrences={sum(rule_counts.values())} mixed_rows={len(all_mixed)}")


if __name__ == "__main__":
    main()
