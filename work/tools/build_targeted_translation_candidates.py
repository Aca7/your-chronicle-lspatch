#!/usr/bin/env python3
"""Build a small, high-signal candidate set for the second translation QA pass.

The first pass reviewed fixed 50-row batches with an agent.  This script keeps
all non-valid first-pass findings and scans only the remaining workbook rows
with deterministic, conservative heuristics.  It never edits the workbook or
applies a translation.
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.corrected.csv"
DEFAULT_RESULTS = ROOT / "work/translation/review-batches"
DEFAULT_OUTPUT = ROOT / "work/translation/targeted_translation_review_candidates.csv"
DEFAULT_REPORT = ROOT / "work/translation/targeted_translation_review_candidates.md"

IDENTITY = ("source_file", "row_number", "key", "field")
KOREAN_TOKEN_RE = re.compile(r"[가-힣]{2,}")
MIXED_TOKEN_RE = re.compile(r"[가-힣]+[A-Za-z一-鿿ぁ-ゟァ-ヿ]+|[A-Za-z一-鿿ぁ-ゟァ-ヿ]+[가-힣]+")
REPEATED_CHAR_RE = re.compile(r"([가-힣])\1")
REPEATED_PAIR_RE = re.compile(r"([가-힣]{2})\1")
DUPLICATE_WORD_RE = re.compile(r"\b([가-힣]{2,})\s+\1\b")
PLACEHOLDER_RE = re.compile(r"\{[^{}]*\}|<[^<>]+>|\\n|%\w+|\[[^\[\]]+\]")
CJK_RE = re.compile(r"[一-鿿ぁ-ゟァ-ヿ]")
UNBALANCED = (("(", ")"), ("[", "]"), ('"', '"'))
SAFE_REPETITIONS = {"하하", "호호", "허허", "후후", "마마님"}


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def identity(row: dict[str, str]) -> tuple[str, str, str, str]:
    return tuple(row.get(field, "") for field in IDENTITY)


def normalized(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def add_candidate(
    bucket: dict[tuple[str, str, str, str], dict[str, str]],
    row: dict[str, str],
    *,
    scope: str,
    reason_code: str,
    reason: str,
    risk: int,
    reviewed: dict[str, str] | None = None,
) -> None:
    key = identity(row)
    item = bucket.get(key)
    if item is None:
        item = {
            "candidate_scope": scope,
            "risk_score": str(risk),
            "candidate_reason_codes": reason_code,
            "candidate_reasons": reason,
            "reviewed_verdict": (reviewed or {}).get("verdict", ""),
            "reviewed_confidence": (reviewed or {}).get("confidence", ""),
            "reviewed_batch": (reviewed or {}).get("batch_id", ""),
            "corrected_ko": (reviewed or {}).get("corrected_ko", ""),
            "review_rationale": (reviewed or {}).get("rationale", ""),
            **{field: row.get(field, "") for field in row},
        }
        bucket[key] = item
        return

    codes = item["candidate_reason_codes"].split("|")
    if reason_code not in codes:
        codes.append(reason_code)
        item["candidate_reason_codes"] = "|".join(codes)
        item["candidate_reasons"] += f"; {reason}"
    item["risk_score"] = str(max(int(item["risk_score"]), risk))


def placeholder_signature(text: str) -> Counter[str]:
    return Counter(PLACEHOLDER_RE.findall(text or ""))


def heuristic_reasons(row: dict[str, str], token_counts: Counter[str], variants: dict[tuple[str, str], set[str]]) -> list[tuple[str, str, int]]:
    ko = row.get("ko", "")
    en = row.get("en", "")
    reasons: list[tuple[str, str, int]] = []
    if not ko.strip() and en.strip():
        reasons.append(("empty-ko", "영문 원문은 있으나 한국어 번역이 비어 있음", 3))

    for token in KOREAN_TOKEN_RE.findall(ko):
        if token not in SAFE_REPETITIONS and REPEATED_PAIR_RE.search(token):
            reasons.append(("repeated-pair", f"같은 2음절이 연속 반복됨: {token}", 3))
        elif token not in SAFE_REPETITIONS and REPEATED_CHAR_RE.search(token):
            reasons.append(("repeated-syllable", f"같은 음절이 연속 반복됨: {token}", 3))
        if token_counts[token] == 1 and len(token) >= 4 and REPEATED_CHAR_RE.search(token):
            reasons.append(("rare-repeated-token", f"1회만 등장하는 반복 음절 토큰: {token}", 3))
    for match in DUPLICATE_WORD_RE.finditer(ko):
        reasons.append(("duplicate-word", f"같은 단어가 공백을 두고 중복됨: {match.group(1)}", 3))
    for token in MIXED_TOKEN_RE.findall(ko):
        reasons.append(("mixed-token", f"한국어 토큰 안에 다른 문자 체계가 섞임: {token}", 2))
    if CJK_RE.search(ko):
        reasons.append(("non-korean-script", "한국어 칸에 한자·일본어 문자가 남아 있음", 2))
    if en.strip() and normalized(en) == normalized(ko):
        reasons.append(("unchanged-from-en", "한국어 칸이 영문 원문과 동일함", 1))

    for opener, closer in UNBALANCED:
        if opener == closer:
            if ko.count(opener) % 2:
                reasons.append(("unbalanced-punctuation", f"문장부호 개수가 홀수임: {opener}", 1))
        elif ko.count(opener) != ko.count(closer):
            reasons.append(("unbalanced-punctuation", f"괄호 짝이 맞지 않음: {opener}{closer}", 1))

    if placeholder_signature(en) != placeholder_signature(ko):
        reasons.append(("placeholder-mismatch", "원문과 한국어의 태그·플레이스홀더 개수가 다름", 3))

    variant_set = variants.get((en, row.get("field", "")), set())
    if len(variant_set) > 1:
        reasons.append(("term-conflict", f"동일 영문+필드에 한국어 변형이 {len(variant_set)}개 존재함", 2))
    return reasons


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    rows = load_csv(args.workbook)
    by_identity = {identity(row): row for row in rows}
    reviewed: dict[tuple[str, str, str, str], dict[str, str]] = {}
    duplicate_review_rows = 0
    duplicate_review_disagreements = 0
    result_mismatches = 0
    result_source_mismatches = 0
    result_files = sorted(args.results_dir.glob("batch-*.result.csv"))
    for result_path in result_files:
        input_path = result_path.with_name(result_path.name.replace(".result.csv", ".csv"))
        input_rows = load_csv(input_path)
        input_by_core = {
            tuple(item.get(field, "") for field in ("row_number", "key", "field", "en", "ja", "zh", "ko")): item
            for item in input_rows
        }
        for result in load_csv(result_path):
            core = tuple(result.get(field, "") for field in ("row_number", "key", "field", "en", "ja", "zh", "ko"))
            input_row = input_by_core.get(core)
            if input_row is None:
                # The result sometimes contains hallucinated rows. Do not
                # mark a workbook row as reviewed unless it matches its own
                # batch input on all source fields.
                result_mismatches += 1
                continue
            if result.get("source_file", "") != input_row.get("source_file", ""):
                result_source_mismatches += 1
            key = identity(input_row)
            if key not in by_identity:
                result_mismatches += 1
                continue
            if key in reviewed:
                duplicate_review_rows += 1
                previous = reviewed[key]
                if previous.get("verdict") != result.get("verdict"):
                    duplicate_review_disagreements += 1
                # A non-valid finding is more useful for targeted review than
                # a duplicate valid result. If both are non-valid, preserve
                # the first result so the output remains deterministic.
                if previous.get("verdict") == "valid" and result.get("verdict") != "valid":
                    reviewed[key] = result
                continue
            reviewed[key] = {**result, "batch_id": result.get("batch_id") or result_path.stem.replace(".result", ""), "source_file": input_row.get("source_file", "")}

    variants: dict[tuple[str, str], set[str]] = defaultdict(set)
    token_counts: Counter[str] = Counter()
    for row in rows:
        variants[(row.get("en", ""), row.get("field", ""))].add(normalized(row.get("ko", "")))
        token_counts.update(KOREAN_TOKEN_RE.findall(row.get("ko", "")))

    candidates: dict[tuple[str, str, str, str], dict[str, str]] = {}
    reviewed_nonvalid = Counter()
    for key, result in reviewed.items():
        if result.get("verdict") == "valid":
            continue
        row = by_identity[key]
        reviewed_nonvalid[result.get("verdict", "unknown")] += 1
        add_candidate(
            candidates,
            row,
            scope="first-pass-finding",
            reason_code=f"prior-{result.get('verdict', 'unknown')}",
            reason=f"1차 검증 판정: {result.get('verdict', 'unknown')}",
            risk={"confirmed-typo": 3, "translation-issue": 3, "term-conflict": 2, "context-review": 1}.get(result.get("verdict", ""), 1),
            reviewed=result,
        )

    unreviewed = 0
    heuristic_counts: Counter[str] = Counter()
    for key, row in by_identity.items():
        if key in reviewed:
            continue
        unreviewed += 1
        for reason_code, reason, risk in heuristic_reasons(row, token_counts, variants):
            heuristic_counts[reason_code] += 1
            add_candidate(
                candidates,
                row,
                scope="remaining-heuristic",
                reason_code=reason_code,
                reason=reason,
                risk=risk,
            )

    fields = [
        "candidate_id", "candidate_scope", "risk_score", "candidate_reason_codes", "candidate_reasons",
        "reviewed_verdict", "reviewed_confidence", "reviewed_batch", "corrected_ko", "review_rationale",
        "source_file", "source_category", "row_number", "key", "field", "en", "ja", "zh", "ko", "context_json",
    ]
    ordered = sorted(candidates.values(), key=lambda item: (-int(item["risk_score"]), item["source_file"], int(item["row_number"]), item["field"]))
    for index, item in enumerate(ordered, start=1):
        item["candidate_id"] = f"TQ-{index:04d}"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(ordered)

    scope_counts = Counter(item["candidate_scope"] for item in ordered)
    risk_counts = Counter(item["risk_score"] for item in ordered)
    report = [
        "# Your Chronicle 2차 번역 검증 후보",
        "",
        "이 파일은 후보 추출 결과이며 번역 원본이나 APK를 수정하지 않았다.",
        "",
        "## 데이터 품질 점검",
        "",
        f"- 워크북 행 수: {len(rows):,}",
        f"- 1차 검증 결과 파일 수: {len(result_files):,}",
        f"- 1차 검증 완료 행: {len(reviewed):,}",
        f"- 1차 결과 중복 레코드: {duplicate_review_rows:,}건, 판정 불일치 {duplicate_review_disagreements:,}건",
        f"- 워크북과 식별자가 맞지 않아 제외한 1차 결과: {result_mismatches:,}건",
        f"- 1차 결과의 source_file만 입력 배치와 달랐던 행: {result_source_mismatches:,}건",
        f"- 미검증 행: {unreviewed:,}",
        f"- 1차 비정상 판정 후보: {sum(reviewed_nonvalid.values()):,} — {dict(reviewed_nonvalid)}",
        f"- 미검증 행에서 heuristic으로 추가된 후보: {sum(heuristic_counts.values()):,}건(중복 사유 포함)",
        f"- 최종 고유 후보 행: {len(ordered):,}",
        f"- 후보 범위: {dict(scope_counts)}",
        f"- 위험도 분포: {dict(risk_counts)} (3=높음, 2=중간, 1=낮음)",
        "",
        "## 후보 선정 기준",
        "",
        "- 1차 검증에서 valid가 아닌 모든 행을 보존했다.",
        "- 남은 행에서는 명백한 반복·혼합 문자·빈 번역·플레이스홀더 불일치·동일 원문 용어 충돌을 우선 추렸다.",
        "- 휴리스틱은 오탐 가능성이 있으므로 자동 수정하지 않는다.",
        "- 동일 후보에 여러 사유가 있으면 한 행에 사유 코드를 합쳤다.",
        "",
        "## 산출물",
        "",
        f"- 후보 CSV: `{args.output}`",
        f"- 이 보고서: `{args.report}`",
    ]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"workbook_rows={len(rows)} reviewed_rows={len(reviewed)} unreviewed_rows={unreviewed}")
    print(f"result_files={len(result_files)} reviewed_nonvalid={sum(reviewed_nonvalid.values())}")
    print(f"duplicate_review_rows={duplicate_review_rows} duplicate_review_disagreements={duplicate_review_disagreements} result_mismatches={result_mismatches} result_source_mismatches={result_source_mismatches}")
    print(f"candidate_rows={len(ordered)} output={args.output}")
    print(f"reviewed_counts={dict(reviewed_nonvalid)}")
    print(f"heuristic_counts={dict(heuristic_counts)}")


if __name__ == "__main__":
    main()
