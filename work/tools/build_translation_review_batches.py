#!/usr/bin/env python3
"""Split the corrected translation workbook into context-rich review batches."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.corrected.csv"
DEFAULT_CONTEXT = ROOT / "work/translation/translation_context_bible.md"
DEFAULT_OUTPUT = ROOT / "work/translation/review-batches"
DEFAULT_MANIFEST = ROOT / "work/translation/translation_review_manifest.csv"


def load_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise SystemExit("workbook has no header")
        return reader.fieldnames, list(reader)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--context", type=Path, default=DEFAULT_CONTEXT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--batch-size", type=int, default=50)
    args = parser.parse_args()
    if args.batch_size < 1:
        raise SystemExit("batch size must be positive")

    fieldnames, rows = load_rows(args.workbook)
    required = {"source_file", "row_number", "key", "field", "en", "ja", "zh", "ko"}
    missing = required.difference(fieldnames)
    if missing:
        raise SystemExit(f"workbook missing required fields: {sorted(missing)}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    context_text = args.context.read_text(encoding="utf-8")
    review_fields = ["batch_id", *fieldnames]
    manifest_rows: list[dict[str, str]] = []
    batch_count = (len(rows) + args.batch_size - 1) // args.batch_size

    for index in range(batch_count):
        start = index * args.batch_size
        batch = rows[start:start + args.batch_size]
        batch_id = f"batch-{index + 1:03d}"
        csv_path = args.output_dir / f"{batch_id}.csv"
        prompt_path = args.output_dir / f"{batch_id}.prompt.md"

        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=review_fields)
            writer.writeheader()
            for row in batch:
                writer.writerow({"batch_id": batch_id, **row})

        prompt = f"""# Your Chronicle 번역 검증 {batch_id}

## 기준서

아래 기준서를 먼저 읽고 이 배치의 모든 행에 적용한다.

```markdown
{context_text}
```

## 검증 대상

- 입력 CSV: `{csv_path.name}`
- 행 범위: {start + 1}~{start + len(batch)} / 전체 {len(rows)}행
- 각 행의 `en`, `ja`, `zh`, `ko`를 대조한다.

## 출력 판정

각 행에 대해 다음 중 하나로 판정한다.

- `confirmed-typo`: 명백한 오타·문자 혼입·누락·중복
- `translation-issue`: 원문 의미와 어긋나는 번역
- `term-conflict`: 전체 용어 사전과 충돌하거나 동일 원문과 번역이 다름
- `valid`: 문제 없음
- `context-review`: 고유명·캐릭터 말투·문맥으로 추가 판단 필요

태그·스프라이트·플레이스홀더·수식·키보드·URL·고유명은 임의로 수정하지 않는다. `confirmed-typo`와 `translation-issue`만 수정안을 제시하고, 나머지는 근거를 기록한다. 원본 CSV는 수정하지 않는다.
"""
        prompt_path.write_text(prompt, encoding="utf-8")
        manifest_rows.append(
            {
                "batch_id": batch_id,
                "batch_number": str(index + 1),
                "row_start": str(start + 1),
                "row_end": str(start + len(batch)),
                "row_count": str(len(batch)),
                "csv_path": str(csv_path),
                "prompt_path": str(prompt_path),
                "status": "pending",
            }
        )

    manifest_fields = ["batch_id", "batch_number", "row_start", "row_end", "row_count", "csv_path", "prompt_path", "status"]
    with args.manifest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=manifest_fields)
        writer.writeheader()
        writer.writerows(manifest_rows)

    print(json.dumps({
        "workbook_rows": len(rows),
        "batch_size": args.batch_size,
        "batch_count": batch_count,
        "output_dir": str(args.output_dir),
        "manifest": str(args.manifest),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
