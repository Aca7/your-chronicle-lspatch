#!/usr/bin/env python3
"""Merge strict candidate reviews and emit read-only action notes.

This script deliberately does not modify the workbook or APK. It validates the
strict result contract, joins results back to candidate rows, and separates
typo corrections from items requiring manual translation/context decisions.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CANDIDATES = ROOT / "work/translation/targeted_translation_review_candidates.csv"
DEFAULT_PILOT = ROOT / "work/translation/targeted-review-batches/strict-pilot-001.result.csv"
DEFAULT_RESULTS = ROOT / "work/translation/strict-review-batches"
DEFAULT_MERGED = ROOT / "work/translation/strict_translation_review_merged.csv"
DEFAULT_ACTIONS = ROOT / "work/translation/strict_translation_action_candidates.csv"
DEFAULT_TYPOS = ROOT / "work/translation/strict_translation_typo_candidates.csv"
DEFAULT_NOTE = ROOT / "work/translation/strict_translation_review_note.md"

RESULT_FIELDS = ["candidate_id", "verdict", "confidence", "corrected_ko", "rationale"]
VERDICTS = {"confirmed-typo", "translation-issue", "term-conflict", "context-review", "valid"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_result_csv(path: Path, candidates: dict[str, dict[str, str]]) -> tuple[list[dict[str, str]], list[str]]:
    """Read strict results and salvage unquoted commas without changing source files."""
    rows: list[dict[str, str]] = []
    errors: list[str] = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            return [], [f"{path.name}: empty file"]
        if header != RESULT_FIELDS:
            return [], [f"{path.name}: header mismatch"]
        for line_no, parts in enumerate(reader, 2):
            if not parts or not any(part.strip() for part in parts):
                continue
            if len(parts) == 5:
                row = dict(zip(RESULT_FIELDS, parts))
            elif len(parts) > 5 and len(parts) >= 4:
                candidate_id, verdict, confidence = parts[:3]
                candidate = candidates.get(candidate_id, {})
                if verdict == "confirmed-typo" and parts[3]:
                    tail = parts[3:]
                    original = candidate.get("ko", "")
                    options = []
                    for split in range(1, len(tail)):
                        corrected = ",".join(tail[:split])
                        rationale = ",".join(tail[split:])
                        score = SequenceMatcher(None, original, corrected).ratio()
                        options.append((score, corrected, rationale))
                    _, corrected, rationale = max(options, key=lambda item: item[0])
                    row = dict(zip(RESULT_FIELDS, [candidate_id, verdict, confidence, corrected, rationale]))
                else:
                    row = dict(zip(RESULT_FIELDS, [candidate_id, verdict, confidence, parts[3], ",".join(parts[4:])]))
            else:
                errors.append(f"{path.name}: malformed row {line_no}")
                continue
            if row.get("verdict", "") not in VERDICTS:
                errors.append(f"{path.name}: invalid verdict at row {line_no}")
                continue
            rows.append(row)
    return rows, errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--pilot", type=Path, default=DEFAULT_PILOT)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--merged", type=Path, default=DEFAULT_MERGED)
    parser.add_argument("--actions", type=Path, default=DEFAULT_ACTIONS)
    parser.add_argument("--typos", type=Path, default=DEFAULT_TYPOS)
    parser.add_argument("--note", type=Path, default=DEFAULT_NOTE)
    args = parser.parse_args()

    candidates = {row["candidate_id"]: row for row in read_csv(args.candidates)}
    result_paths = [args.pilot, *sorted(args.results_dir.glob("strict-*.result.csv"))]
    all_results: list[dict[str, str]] = []
    bad_files: list[str] = []
    for path in result_paths:
        rows, errors = read_result_csv(path, candidates)
        bad_files.extend(errors)
        for row in rows:
            row["result_file"] = path.name
            all_results.append(row)

    by_id: dict[str, dict[str, str]] = {}
    duplicate_ids: list[str] = []
    unknown_ids: list[str] = []
    for result in all_results:
        candidate_id = result["candidate_id"]
        if candidate_id not in candidates:
            unknown_ids.append(candidate_id)
            continue
        if candidate_id in by_id:
            duplicate_ids.append(candidate_id)
            continue
        by_id[candidate_id] = result

    merged: list[dict[str, str]] = []
    for candidate_id, candidate in candidates.items():
        result = by_id.get(candidate_id)
        if result is None:
            merged.append({
                **candidate,
                "strict_verdict": "unreviewed",
                "strict_confidence": "",
                "strict_corrected_ko": "",
                "strict_rationale": "",
                "strict_result_file": "",
                "proposal_similarity": "",
                "proposal_shape": "no-proposal",
                "recommended_action": "missing-review",
            })
            continue

        verdict = result["verdict"]
        corrected = result.get("corrected_ko", "").strip()
        original = candidate.get("ko", "")
        typo_proposal = verdict == "confirmed-typo" and bool(corrected) and corrected != original
        similarity = SequenceMatcher(None, original, corrected).ratio() if corrected else 0.0
        proposal_shape = "no-proposal" if not corrected else "likely-full-row" if similarity >= 0.90 else "fragment-or-ambiguous"
        if verdict == "confirmed-typo" and corrected:
            action = (
                "typo-correction-candidate"
                if typo_proposal and proposal_shape == "likely-full-row"
                else "typo-proposal-needs-reconstruction"
                if typo_proposal
                else "typo-proposal-same-as-original"
            )
        elif verdict == "translation-issue":
            action = "translation-manual-review"
        elif verdict in {"term-conflict", "context-review"}:
            action = "terminology-context-review"
        else:
            action = "no-action"
        merged.append({
            **candidate,
            "strict_verdict": verdict,
            "strict_confidence": result.get("confidence", ""),
            "strict_corrected_ko": result.get("corrected_ko", ""),
            "strict_rationale": result.get("rationale", ""),
            "strict_result_file": result.get("result_file", ""),
            "proposal_similarity": f"{similarity:.4f}",
            "proposal_shape": proposal_shape,
            "recommended_action": action,
        })

    merged_fields = list(merged[0]) if merged else []
    for path in (args.merged, args.actions, args.typos, args.note):
        path.parent.mkdir(parents=True, exist_ok=True)

    with args.merged.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=merged_fields)
        writer.writeheader()
        writer.writerows(merged)

    action_rows = [row for row in merged if row["recommended_action"] != "no-action"]
    action_fields = [
        "candidate_id", "recommended_action", "strict_verdict", "strict_confidence",
        "strict_corrected_ko", "strict_rationale", "proposal_similarity", "proposal_shape",
        "ko", "source_file", "row_number",
        "key", "field", "en", "ja", "zh", "candidate_reason_codes", "candidate_reasons",
    ]
    with args.actions.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=action_fields)
        writer.writeheader()
        writer.writerows({field: row.get(field, "") for field in action_fields} for row in action_rows)

    typo_rows = [row for row in merged if row["strict_verdict"] == "confirmed-typo"]
    with args.typos.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=action_fields)
        writer.writeheader()
        writer.writerows({field: row.get(field, "") for field in action_fields} for row in typo_rows)

    verdict_counts = Counter(row["strict_verdict"] for row in merged)
    action_counts = Counter(row["recommended_action"] for row in merged)
    corrected_non_typo = [
        row["candidate_id"] for row in merged
        if row.get("strict_corrected_ko", "").strip()
        and row.get("strict_verdict") != "confirmed-typo"
    ]
    note = [
        "# strict 번역 검증 결과 노트",
        "",
        "## 범위와 원칙",
        "",
        f"- 후보 전체: {len(candidates):,}행",
        f"- 결과 파일: {len(result_paths):,}개 (pilot 1개 + strict 배치 {len(result_paths)-1}개)",
        f"- 결과가 매핑된 후보: {len(by_id):,}행",
        f"- 미검증 후보: {len(candidates)-len(by_id):,}행",
        "- 전체 문장 재번역은 하지 않았으며, strict 판정과 짧은 근거만 기록했다.",
        "- 이 단계에서는 워크북·APK에 어떤 수정도 적용하지 않았다.",
        "",
        "## 판정 집계",
        "",
    ]
    for verdict in ["valid", "confirmed-typo", "translation-issue", "term-conflict", "context-review", "unreviewed"]:
        note.append(f"- `{verdict}`: {verdict_counts.get(verdict, 0):,}행")
    note += [
        "",
        "## 후속 조치별 분류",
        "",
    ]
    for action, count in sorted(action_counts.items()):
        note.append(f"- `{action}`: {count:,}행")
    note += [
        "",
        "## 확인 결과",
        "",
        f"- 오타 판정 후보: {len(typo_rows):,}행. 이 목록은 [strict_translation_typo_candidates.csv](strict_translation_typo_candidates.csv)에서 확인한다.",
        f"- 전체 행 교정본으로 보이는 오타 후보: {sum(row['recommended_action'] == 'typo-correction-candidate' for row in merged):,}행.",
        f"- 단어 조각 또는 불완전한 교정안: {sum(row['recommended_action'] == 'typo-proposal-needs-reconstruction' for row in merged):,}행. 원문 행에 직접 조합하기 전 수동 확인이 필요하다.",
        f"- 번역 오류·용어 충돌·문맥 재검토 후보: {len(action_rows)-len(typo_rows):,}행. 수정 전에는 [strict_translation_action_candidates.csv](strict_translation_action_candidates.csv)를 기준으로 수동 검토한다.",
        f"- 오타 이외 판정에 잘못 들어간 수정안: {len(corrected_non_typo):,}행.",
        f"- 중복 candidate_id: {len(duplicate_ids):,}건.",
        f"- 후보 목록에 없는 candidate_id: {len(unknown_ids):,}건.",
        f"- 결과 형식 오류: {len(bad_files):,}건.",
        "",
        "## 산출물",
        "",
        f"- 전체 매핑: `{args.merged}`",
        f"- 수정/재검토 후보: `{args.actions}`",
        f"- 오타 수정 후보만: `{args.typos}`",
        "",
        "다음 단계는 이 노트와 CSV를 검토한 뒤, 승인된 항목만 별도 적용 파일에 반영하는 것이다.",
    ]
    args.note.write_text("\n".join(note) + "\n", encoding="utf-8")

    print(f"candidates={len(candidates)} result_rows={len(all_results)} mapped={len(by_id)}")
    print(f"verdict_counts={dict(verdict_counts)}")
    print(f"action_counts={dict(action_counts)}")
    print(f"corrected_non_typo={len(corrected_non_typo)} duplicate_ids={len(duplicate_ids)} unknown_ids={len(unknown_ids)} bad_files={len(bad_files)}")
    print(f"merged={args.merged}")
    print(f"actions={args.actions}")
    print(f"typos={args.typos}")
    print(f"note={args.note}")


if __name__ == "__main__":
    main()
