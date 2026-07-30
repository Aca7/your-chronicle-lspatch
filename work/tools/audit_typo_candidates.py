#!/usr/bin/env python3
"""Find likely pure-typo candidates in the Korean translation column.

This is a candidate generator, not an automatic correction pass. Game terms,
names, dialogue effects, and intentional repetition are kept for review.
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORKBOOK = ROOT / "work/translation/translation_workbook.apply-ko.corrected.csv"
DEFAULT_OUTPUT = ROOT / "work/translation/pure_typo_candidates.csv"
KOREAN_TOKEN_RE = re.compile(r"[가-힣]{2,}")
MIXED_TOKEN_RE = re.compile(r"[가-힣]+[A-Za-z一-鿿ぁ-ゟァ-ヿ]+|[A-Za-z一-鿿ぁ-ゟァ-ヿ]+[가-힣]+")
REPEATED_CHAR_RE = re.compile(r"([가-힣])\1")
REPEATED_PAIR_RE = re.compile(r"([가-힣]{2})\1")
DUPLICATE_WORD_RE = re.compile(r"\b([가-힣]{2,})\s+\1\b")
UNBALANCED = [("(", ")"), ("[", "]"), ('"', '"')]

# These are common intentional forms in a game and should not be promoted by
# the mechanical repeated-syllable rule on their own.
SAFE_REPETITIONS = {"하하", "호호", "허허", "후후", "마마님"}


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def add_candidate(bucket: dict[tuple[str, str, str, str, str], dict[str, str]], row: dict[str, str], kind: str, token: str, reason: str) -> None:
    key = (row["source_file"], row["row_number"], row["key"], kind, token)
    bucket.setdefault(
        key,
        {
            "kind": kind,
            "token": token,
            "reason": reason,
            "source_file": row["source_file"],
            "row_number": row["row_number"],
            "key": row["key"],
            "field": row["field"],
            "en": row.get("en", ""),
            "ko": row.get("ko", ""),
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    rows = load_rows(args.workbook)
    token_counts = Counter(token for row in rows for token in KOREAN_TOKEN_RE.findall(row.get("ko", "")))
    candidates: dict[tuple[str, str, str, str, str], dict[str, str]] = {}

    for row in rows:
        ko = row.get("ko", "")
        if not ko.strip():
            continue

        for token in KOREAN_TOKEN_RE.findall(ko):
            if token not in SAFE_REPETITIONS and REPEATED_PAIR_RE.search(token):
                add_candidate(candidates, row, "repeated-pair", token, "같은 2음절이 연속 반복됨")
            elif token not in SAFE_REPETITIONS and REPEATED_CHAR_RE.search(token):
                add_candidate(candidates, row, "repeated-syllable", token, "같은 음절이 연속 반복됨")
            if token_counts[token] == 1 and len(token) >= 4 and REPEATED_CHAR_RE.search(token):
                add_candidate(candidates, row, "rare-repeated-token", token, "전체 번역본에서 1회만 등장하는 반복 음절 토큰")

        for match in DUPLICATE_WORD_RE.finditer(ko):
            add_candidate(candidates, row, "duplicate-word", match.group(1), "같은 단어가 공백을 두고 중복됨")

        for token in MIXED_TOKEN_RE.findall(ko):
            add_candidate(candidates, row, "mixed-token", token, "한국어 단어 안에 다른 문자 체계가 섞임")

        for opener, closer in UNBALANCED:
            if opener == closer:
                if ko.count(opener) % 2:
                    add_candidate(candidates, row, "unbalanced-punctuation", opener, "문장부호 개수가 홀수임")
            elif ko.count(opener) != ko.count(closer):
                add_candidate(candidates, row, "unbalanced-punctuation", opener + closer, "괄호 짝이 맞지 않음")

    fields = ["kind", "token", "reason", "source_file", "row_number", "key", "field", "en", "ko"]
    result = sorted(candidates.values(), key=lambda row: (row["source_file"], int(row["row_number"]), row["field"], row["kind"], row["token"]))
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result)
    counts = Counter(row["kind"] for row in result)
    print(f"workbook_rows={len(rows)} candidate_rows={len(result)}")
    print("kinds=" + ", ".join(f"{kind}:{count}" for kind, count in sorted(counts.items())))
    print(f"output={args.output}")


if __name__ == "__main__":
    main()
