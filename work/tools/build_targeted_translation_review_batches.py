#!/usr/bin/env python3
"""Split targeted translation candidates into smaller second-pass batches."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CANDIDATES = ROOT / "work/translation/targeted_translation_review_candidates.csv"
DEFAULT_CONTEXT = ROOT / "work/translation/translation_context_bible.md"
DEFAULT_OUTPUT = ROOT / "work/translation/targeted-review-batches"
DEFAULT_MANIFEST = ROOT / "work/translation/targeted_translation_review_manifest.csv"


def load_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise SystemExit(f"no header: {path}")
        return reader.fieldnames, list(reader)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--context", type=Path, default=DEFAULT_CONTEXT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args()
    if args.batch_size < 1:
        raise SystemExit("batch size must be positive")

    fields, rows = load_rows(args.candidates)
    required = {"candidate_id", "candidate_scope", "risk_score", "candidate_reason_codes", "en", "ja", "zh", "ko"}
    missing = required.difference(fields)
    if missing:
        raise SystemExit(f"candidate CSV missing fields: {sorted(missing)}")
    context = args.context.read_text(encoding="utf-8")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    batch_count = (len(rows) + args.batch_size - 1) // args.batch_size
    review_fields = ["target_batch_id", *fields]
    manifest = []
    for index in range(batch_count):
        batch_id = f"target-{index + 1:03d}"
        batch = rows[index * args.batch_size:(index + 1) * args.batch_size]
        csv_path = args.output_dir / f"{batch_id}.csv"
        prompt_path = args.output_dir / f"{batch_id}.prompt.md"
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=review_fields)
            writer.writeheader()
            for row in batch:
                writer.writerow({"target_batch_id": batch_id, **row})
        prompt = f"""# Your Chronicle 2차 번역 후보 검증 {batch_id}

## 기준서

아래 기준서를 먼저 읽고 후보 행에 적용한다.

```markdown
{context}
```

## 검증 대상

- 입력 CSV: `{csv_path.name}`
- 후보 행 수: {len(batch)}
- `candidate_id`를 결과 식별자로 반드시 보존한다.
- `candidate_scope=first-pass-finding`은 1차 판정의 재검증 대상이다.
- `candidate_scope=remaining-heuristic`은 휴리스틱 후보이며 오탐 가능성을 판단한다.
- English `en`을 1차 원문으로 보고 ja/zh는 보조 확인만 한다.

## 출력

`{batch_id}.result.csv`를 작성한다. 전체 후보 행을 빠짐없이 포함하고 다음 필드를 사용한다.

`target_batch_id,candidate_id,verdict,confidence,corrected_ko,rationale,source_file,row_number,key,field,en,ko`

판정은 `confirmed-typo`, `translation-issue`, `term-conflict`, `context-review`, `valid` 중 하나다.
1차 판정이 틀렸거나 휴리스틱 오탐이면 `valid`로 판정한다. 명백한 오타와 의미 오류만 `corrected_ko`를 제시한다. 태그·플레이스홀더·수식·URL·고유명은 임의로 고치지 않는다.

워크북·APK·기존 번역 파일은 수정하지 말고 결과 CSV만 작성한다.
"""
        prompt_path.write_text(prompt, encoding="utf-8")
        manifest.append({
            "target_batch_id": batch_id,
            "batch_number": str(index + 1),
            "row_start": str(index * args.batch_size + 1),
            "row_end": str(index * args.batch_size + len(batch)),
            "row_count": str(len(batch)),
            "csv_path": str(csv_path),
            "prompt_path": str(prompt_path),
            "status": "pending",
        })
    manifest_fields = ["target_batch_id", "batch_number", "row_start", "row_end", "row_count", "csv_path", "prompt_path", "status"]
    with args.manifest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=manifest_fields)
        writer.writeheader()
        writer.writerows(manifest)
    print(json.dumps({
        "candidate_rows": len(rows),
        "batch_size": args.batch_size,
        "batch_count": batch_count,
        "output_dir": str(args.output_dir),
        "manifest": str(args.manifest),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
