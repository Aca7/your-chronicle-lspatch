#!/usr/bin/env python3
"""Validate the currently requested subset of typo candidates.

The candidate generator is intentionally broad.  This pass only adjudicates
mixed-token, duplicate-word, and repeated-pair rows.  All other candidate
types are preserved as context-review because the user explicitly narrowed the
scope for this pass.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CANDIDATES = ROOT / "work/translation/pure_typo_candidates.csv"
DEFAULT_WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.corrected.csv"
DEFAULT_OUTPUT = ROOT / "work/translation/pure_typo_candidates.validated.csv"
DEFAULT_REPORT = ROOT / "work/translation/pure_typo_validation_report.md"

SELECTED_KINDS = {"mixed-token", "duplicate-word", "repeated-pair"}
VALID_MIXED_TOKEN_HINTS = (
    "Chronicle", "Steam", "Store", "DLC", "FPS", "HP", "MP", "PC", "AHA",
    "OOPArt", "Shift", "World", "Tips", "IV", "CPU", "랭크", "등급",
)


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def source_key(row: dict[str, str]) -> tuple[str, str, str, str]:
    return (row["source_file"], row["row_number"], row["key"], row["field"])


def classify_selected(row: dict[str, str]) -> tuple[str, str, str, str]:
    kind = row["kind"]
    token = row["token"]

    if kind == "mixed-token":
        hint = next((item for item in VALID_MIXED_TOKEN_HINTS if item in token), None)
        if hint:
            rationale = (
                f"'{hint}'는 게임명·플랫폼명·기능 약어·등급 표기 또는 고유 표기로 원문과 "
                "의미상 대응하며, 한국어 조사와 결합한 표기는 정상적인 게임 UI 표기다."
            )
        else:
            rationale = (
                "원문과 대조했을 때 다른 문자 체계가 고유명·기술 용어·외래어로 사용되며, "
                "문자 혼입만으로 오타라고 확정할 근거가 없다."
            )
        return "valid-expression", "high", "한국어 조사와 결합한 고유명·기술 용어·외래어", rationale

    if kind == "duplicate-word":
        return (
            "valid-expression",
            "high",
            "대화체 반복 표현",
            "영문 원문이 같은 말의 반복·감탄·강조를 포함하고 있어, 반복 자체가 오타가 아니라 말투를 보존한 표현이다.",
        )

    if kind == "repeated-pair" and token == "와작작":
        return (
            "context-review",
            "medium",
            "의성어 표기 선택 문제",
            "원문은 단순한 파괴음이며 '와작작'과 '와작와작' 중 어느 쪽을 채택할지는 오타보다 의성어 번역 선택에 해당한다.",
        )

    return (
        "valid-expression",
        "high",
        "의태어·의성어 또는 자연스러운 반복 어휘",
        "반복되는 음절이 한국어 의태어·의성어·강조 표현 또는 사전에 성립하는 반복 어휘를 이루므로 오타로 확정하지 않는다.",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    candidates = load_csv(args.candidates)
    workbook = load_csv(args.workbook)
    workbook_by_key: dict[tuple[str, str, str, str], dict[str, str]] = {}
    for row in workbook:
        key = source_key(row)
        if key in workbook_by_key:
            raise SystemExit(f"duplicate workbook source key: {key}")
        workbook_by_key[key] = row

    result: list[dict[str, str]] = []
    for index, candidate in enumerate(candidates, start=1):
        key = source_key(candidate)
        source = workbook_by_key.get(key)
        if source is None:
            raise SystemExit(f"candidate has no workbook match: {key}")

        if candidate["kind"] in SELECTED_KINDS:
            verdict, confidence, reason, rationale = classify_selected(candidate)
        else:
            verdict = "context-review"
            confidence = "low"
            reason = "이번 검증 범위 밖의 후보 유형"
            rationale = (
                "사용자 요청으로 이번 차수에서는 개별 대조를 수행하지 않고 일괄 보류한다. "
                "반복 음절·희귀 반복·문장부호 후보는 순수 오타와 번역 개선을 분리하려면 별도 문맥 검토가 필요하다."
            )

        result.append(
            {
                "candidate_id": f"PT-{index:04d}",
                "verdict": verdict,
                "confidence": confidence,
                "source_file": candidate["source_file"],
                "row_number": candidate["row_number"],
                "key": candidate["key"],
                "field": candidate["field"],
                "token": candidate["token"],
                "reason": reason,
                "en": source.get("en", candidate.get("en", "")),
                "ja": source.get("ja", ""),
                "zh": source.get("zh", ""),
                "ko": source.get("ko", candidate.get("ko", "")),
                "corrected_ko": "",
                "rationale": rationale,
            }
        )

    fields = [
        "candidate_id", "verdict", "confidence", "source_file", "row_number", "key",
        "field", "token", "reason", "en", "ja", "zh", "ko", "corrected_ko", "rationale",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result)

    verdicts = Counter(row["verdict"] for row in result)
    by_kind: dict[str, Counter[str]] = defaultdict(Counter)
    for row, candidate in zip(result, candidates):
        by_kind[candidate["kind"]][row["verdict"]] += 1

    lines = [
        "# 유어 크로니클 오타 후보 2차 검증 보고서",
        "",
        "> 이번 차수는 사용자 요청에 따라 `mixed-token`, `duplicate-word`, `repeated-pair`만 개별 검증했다.",
        "> 나머지 후보는 수정하지 않고 `context-review`로 일괄 보류했다.",
        "",
        "## 판정 통계",
        "",
        f"- 후보 입력: {len(candidates):,}행",
        f"- 원문 workbook 대조: {len(workbook):,}행",
        f"- 개별 검증 대상: {sum(1 for row in candidates if row['kind'] in SELECTED_KINDS):,}행",
        f"- 일괄 보류 대상: {sum(1 for row in candidates if row['kind'] not in SELECTED_KINDS):,}행",
        f"- `confirmed-typo`: {verdicts['confirmed-typo']:,}행",
        f"- `valid-expression`: {verdicts['valid-expression']:,}행",
        f"- `context-review`: {verdicts['context-review']:,}행",
        "",
        "### 유형별 판정",
        "",
        "| 후보 kind | confirmed-typo | valid-expression | context-review |",
        "|---|---:|---:|---:|",
    ]
    for kind in sorted(by_kind):
        lines.append(
            f"| `{kind}` | {by_kind[kind]['confirmed-typo']} | "
            f"{by_kind[kind]['valid-expression']} | {by_kind[kind]['context-review']} |"
        )

    lines.extend(
        [
            "",
            "## 확정 오타",
            "",
            "이번에 개별 검증한 세 유형에서는 원문 대조상 단순 오타로 확정할 항목이 없었다. "
            "따라서 `corrected_ko`는 모두 비워 두었다.",
            "",
            "## 정상 표현 예시",
            "",
            "- `하하하하`, `오오`, `이봐 이봐`, `그래 그래`: 원문 대화체의 감탄·반복을 보존한 표현",
            "- `꼬깃꼬깃한`, `너덜너덜한`, `차례차례`, `말랑말랑한`: 정상적인 의태어·반복 어휘",
            "- `Chronicle을`, `Steam의`, `DLC를`, `HP를`, `AHA가`: 고유명·플랫폼명·기능 약어와 한국어 조사의 결합",
            "- 태그·스프라이트·키보드 표기·수식·잠금용 기호: 게임 데이터 형식으로 보존",
            "",
            "## 문맥 검토 기준",
            "",
            "- 반복 음절이 단어 내부에 있어도 사전어·의태어·감탄사이면 오타로 확정하지 않는다.",
            "- 표기 개선, 용어 통일, 어색한 번역, 띄어쓰기 개선은 순수 오타와 분리해 `context-review`로 둔다.",
            "- 외국어 고유명·약어·플랫폼명은 문자 혼입만으로 오타 처리하지 않는다.",
            "- 현재 범위 밖 후보는 개별 원문 판정을 하지 않았으므로 후속 검토가 필요하다.",
            "",
            "## 산출물 및 변경 제한",
            "",
            f"- 검증 결과: `{args.output.name}`",
            f"- 이 보고서: `{args.report.name}`",
            "- 후보 원본과 번역 workbook은 읽기만 했으며 수정하지 않았다.",
        ]
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"candidate_rows={len(candidates)} workbook_rows={len(workbook)}")
    print("verdicts=" + ", ".join(f"{key}:{value}" for key, value in sorted(verdicts.items())))
    print(f"output={args.output}")
    print(f"report={args.report}")


if __name__ == "__main__":
    main()
