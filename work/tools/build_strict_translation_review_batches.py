#!/usr/bin/env python3
"""Build strict, non-retranslation batches for the remaining candidates."""

from __future__ import annotations

import argparse
import csv
import glob
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CANDIDATES = ROOT / "work/translation/targeted_translation_review_candidates.csv"
DEFAULT_CONTEXT = ROOT / "work/translation/translation_context_bible.md"
DEFAULT_OUTPUT = ROOT / "work/translation/strict-review-batches"
DEFAULT_COMPLETED_GLOB = str(ROOT / "work/translation/targeted-review-batches/strict-pilot-*.result.csv")
DEFAULT_MANIFEST = ROOT / "work/translation/strict_translation_review_manifest.csv"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--context", type=Path, default=DEFAULT_CONTEXT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--completed-glob", default=DEFAULT_COMPLETED_GLOB)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args()
    if args.batch_size < 1:
        raise SystemExit("batch size must be positive")

    candidates = read(args.candidates)
    completed_ids = {
        row["candidate_id"]
        for path in glob.glob(args.completed_glob)
        for row in read(Path(path))
        if row.get("candidate_id")
    }
    remaining = [row for row in candidates if row.get("candidate_id") not in completed_ids]
    context = args.context.read_text(encoding="utf-8")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for start in range(0, len(remaining), args.batch_size):
        batch = remaining[start:start + args.batch_size]
        batch_id = f"strict-{start // args.batch_size + 1:03d}"
        csv_path = args.output_dir / f"{batch_id}.csv"
        prompt_path = args.output_dir / f"{batch_id}.prompt.md"
        fields = list(batch[0])
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["strict_batch_id", *fields])
            writer.writeheader()
            for row in batch:
                writer.writerow({"strict_batch_id": batch_id, **row})
        prompt = f"""# Your Chronicle 엄격형 번역 후보 검증 {batch_id}

## 기준서

```markdown
{context}
```

## 대상

- 입력 파일: `{csv_path.name}`
- 후보 수: {len(batch)}
- 모든 후보 행을 빠짐없이 처리한다.
- `candidate_id`를 그대로 결과에 보존한다.
- English `en`을 1차 원문으로 보고 ja/zh는 보조 확인만 한다.

## 판정 기준

- `confirmed-typo`: 명백한 오타·문자 누락·중복
- `translation-issue`: 영어 원문 의미와 어긋남
- `term-conflict`: 동일 용어가 일관되지 않음
- `context-review`: 고유명·말투·문맥상 추가 판단 필요
- `valid`: 문제 없음

## 엄격한 출력 제한

- 전체 문장을 새로 번역하거나 다듬지 않는다.
- 현재 `ko` 문장을 기준으로 문제 여부만 판정한다.
- `corrected_ko`는 `confirmed-typo`일 때만 작성한다.
- `translation-issue`, `term-conflict`, `context-review`, `valid`는 corrected_ko를 비운다.
- rationale은 한두 문장으로 짧게 쓴다.
- 태그·플레이스홀더·수식·URL·고유명은 임의로 고치지 않는다.

## 출력

`{batch_id}.result.csv`를 작성한다. 필드는 다음 5개만 사용한다.

`candidate_id,verdict,confidence,corrected_ko,rationale`

워크북·APK·기존 번역 파일은 수정하지 않는다.
"""
        prompt_path.write_text(prompt, encoding="utf-8")
        manifest.append({
            "strict_batch_id": batch_id,
            "batch_number": str(start // args.batch_size + 1),
            "row_start": str(start + 1),
            "row_end": str(start + len(batch)),
            "row_count": str(len(batch)),
            "csv_path": str(csv_path),
            "prompt_path": str(prompt_path),
            "status": "pending",
        })
    fields = ["strict_batch_id", "batch_number", "row_start", "row_end", "row_count", "csv_path", "prompt_path", "status"]
    with args.manifest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(manifest)
    print(json.dumps({
        "candidate_rows": len(candidates),
        "completed_rows": len(completed_ids),
        "remaining_rows": len(remaining),
        "batch_size": args.batch_size,
        "batch_count": len(manifest),
        "output_dir": str(args.output_dir),
        "manifest": str(args.manifest),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
