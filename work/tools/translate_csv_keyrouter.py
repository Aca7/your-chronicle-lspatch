#!/usr/bin/env python3
"""Batch-translate empty Korean CSV fields through the local Gemini key router."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tempfile
import time
import uuid
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import error, request


DEFAULT_BASE_URL = "http://127.0.0.1:4010/v1"
DEFAULT_BATCH_SIZE = 50
DEFAULT_MAX_PROMPT_CHARS = 45000
DEFAULT_RETRIES = 3
# Only treat Unity TextMeshPro rich-text tags as structural markup. Generic
# ``<...>`` matching corrupts literal labels such as ``<< cost >>`` and
# comparison formulas such as ``<= 1000``.
UNITY_TAG_PATTERN = r"</?\s*(?:b|i|u|alpha|color|size|link|sprite)\b[^>]*>"
TOKEN_PATTERN = re.compile(rf"\{{[^{{}}]+\}}|{UNITY_TAG_PATTERN}", re.IGNORECASE)
MARKUP_PATTERN = re.compile(UNITY_TAG_PATTERN, re.IGNORECASE)


@dataclass(frozen=True)
class WorkItem:
    index: int
    row_id: str
    sources: dict[str, str]
    reference_source: str
    key: str
    field: str
    context: str
    metadata: dict[str, str]


class TranslationError(RuntimeError):
    pass


def reference_language(sources: dict[str, str]) -> str:
    """Choose a structurally valid locale for rich-text restoration."""

    for language in ("en", "ja", "zh"):
        if TOKEN_PATTERN.search(sources.get(language, "")):
            return language
    if sources.get("en", "").strip():
        return "en"
    return next(iter(sources))


def reference_value(sources: dict[str, str]) -> str:
    return sources[reference_language(sources)]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", help="source CSV")
    parser.add_argument("--output", type=Path, help="draft CSV; defaults to <input>.draft-ko.csv")
    parser.add_argument("--model", default=os.environ.get("KEYROUTER_MODEL", "gemini-flash-lite"))
    parser.add_argument(
        "--base-url",
        default=os.environ.get("KEYROUTER_BASE_URL", DEFAULT_BASE_URL),
        help="local key-router base URL (default: %(default)s)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("ROUTER_API_KEY") or os.environ.get("KEYROUTER_API_KEY") or "local-router-placeholder",
        help="router bearer key; uses ROUTER_API_KEY when set",
    )
    parser.add_argument("--router-client", default=os.environ.get("ROUTER_CLIENT", "csv-translator"))
    parser.add_argument("--request-id", default=os.environ.get("ROUTER_REQUEST_ID"))
    parser.add_argument(
        "--header",
        action="append",
        default=[],
        metavar="NAME=VALUE",
        help="additional HTTP header; may be repeated",
    )
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument(
        "--max-prompt-chars",
        type=int,
        default=DEFAULT_MAX_PROMPT_CHARS,
        help="adaptive prompt-size ceiling; use 0 to disable (default: %(default)s)",
    )
    parser.add_argument("--retries", type=int, default=DEFAULT_RETRIES)
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--max-tokens", type=int, default=6000)
    parser.add_argument(
        "--language-columns",
        help="comma-separated source-language columns; default: all language columns except metadata and target",
    )
    parser.add_argument("--target-column", default="ko")
    parser.add_argument("--limit", type=int, help="translate at most N rows")
    parser.add_argument("--overwrite", action="store_true", help="replace existing target translations")
    parser.add_argument("--allow-linebreak-change", action="store_true")
    parser.add_argument(
        "--keep-markup",
        action="store_true",
        help="keep protected Unity rich-text tags in the output instead of stripping them",
    )
    parser.add_argument("--dry-run", action="store_true", help="inspect eligible rows without API calls")
    parser.add_argument("--list-models", action="store_true", help="list models exposed by the local router")
    return parser.parse_args()


def row_identity(row: dict[str, str]) -> str:
    return "|".join(
        (row.get("source_file", ""), row.get("row_number", ""), row.get("key", ""), row.get("field", ""))
    )


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise TranslationError(f"CSV has no header: {path}")
        return list(reader), list(reader.fieldnames)


def merge_resume(rows: list[dict[str, str]], output: Path, target_column: str) -> int:
    if not output.exists():
        return 0
    old_rows, old_headers = read_csv(output)
    if target_column not in old_headers:
        raise TranslationError(f"existing output is missing target column {target_column!r}: {output}")
    old_by_id = {row_identity(row): row.get(target_column, "") for row in old_rows}
    merged = 0
    for row in rows:
        value = old_by_id.get(row_identity(row), "")
        if value and not row.get(target_column, ""):
            row[target_column] = value
            merged += 1
    return merged


METADATA_COLUMNS = {"source_file", "source_category", "row_number", "key", "field", "context_json"}


def choose_language_columns(headers: list[str], target_column: str, explicit: str | None) -> list[str]:
    if explicit:
        columns = [column.strip() for column in explicit.split(",") if column.strip()]
        missing = [column for column in columns if column not in headers]
        if missing:
            raise TranslationError(f"language columns are missing from CSV: {', '.join(missing)}")
        if target_column in columns:
            raise TranslationError(f"target column cannot also be a source column: {target_column!r}")
        return columns
    return [column for column in headers if column not in METADATA_COLUMNS and column != target_column]


def build_work_items(
    rows: list[dict[str, str]],
    target_column: str,
    language_columns: list[str],
    overwrite: bool,
    limit: int | None,
) -> list[WorkItem]:
    items: list[WorkItem] = []
    for index, row in enumerate(rows):
        if not overwrite and row.get(target_column, "").strip():
            continue
        sources = {
            column: row.get(column, "")
            for column in language_columns
            if row.get(column, "").strip()
        }
        if not sources:
            continue
        item = WorkItem(
            index=index,
            row_id=f"row_{index + 1}",
            sources=sources,
            reference_source=reference_value(sources),
            key=row.get("key", ""),
            field=row.get("field", ""),
            context=row.get("context_json", ""),
            metadata={
                "source_file": row.get("source_file", ""),
                "source_category": row.get("source_category", ""),
                "row_number": row.get("row_number", ""),
            },
        )
        items.append(item)
        if limit is not None and len(items) >= limit:
            break
    return items


def protected_tokens(value: str) -> Counter[str]:
    return Counter(TOKEN_PATTERN.findall(value))


def strip_markup(value: str) -> str:
    return MARKUP_PATTERN.sub("", value)


def mask_markup(value: str, prefix: str) -> str:
    index = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal index
        marker = f"[[{prefix}_TOKEN_{index}]]"
        index += 1
        return marker

    return TOKEN_PATTERN.sub(replace, value)


def masked_sources(sources: dict[str, str]) -> dict[str, str]:
    return {
        column: mask_markup(value, "EN" if column == "en" else column.upper())
        for column, value in sources.items()
    }


def restore_reference_markup(translation: str, sources: dict[str, str]) -> str:
    language = reference_language(sources)
    reference_source = sources[language]
    prefix = language.upper()
    tokens = TOKEN_PATTERN.findall(reference_source)
    markers = [f"[[{prefix}_TOKEN_{index}]]" for index in range(len(tokens))]
    marker_pattern = re.compile(r"\[\[[A-Z_]+_TOKEN_\d+\]\]")
    found_markers = marker_pattern.findall(translation)
    allowed = set(markers)
    # A non-reference locale can contain tags absent from English. Remove those
    # locale-specific markers instead of leaking them into the Korean slot.
    translation = marker_pattern.sub(lambda match: match.group(0) if match.group(0) in allowed else "", translation)
    found = Counter(marker for marker in found_markers if marker in allowed)
    if found != Counter(markers):
        raise TranslationError("structural placeholder marker mismatch")
    restored = translation
    for marker, token in zip(markers, tokens):
        restored = restored.replace(marker, token)
    return restored


def validate_translation(sources: dict[str, str] | str, translation: str, allow_linebreak_change: bool) -> None:
    if not translation.strip():
        raise TranslationError("model returned an empty translation")
    if isinstance(sources, str):
        sources = {"source": sources}
    # Other locales can contain malformed or locale-specific rich-text tags.
    # English is the canonical Unity source slot, so use it for structural checks
    # while still sending every locale to the model as translation context.
    reference_source = reference_value(sources)
    required_tokens = protected_tokens(reference_source)
    if required_tokens != protected_tokens(translation):
        raise TranslationError("placeholder or rich-text tag mismatch")
    if not allow_linebreak_change and reference_source.count("\n") != translation.count("\n"):
        raise TranslationError("explicit line-break count changed")


def prompt_for(items: list[WorkItem]) -> list[dict[str, Any]]:
    return [
        {
            "id": item.row_id,
            "sources": masked_sources(item.sources),
            "field": item.field,
            "key": item.key,
            "context": item.context,
            "metadata": item.metadata,
        }
        for item in items
    ]


def prompt_char_count(items: list[WorkItem]) -> int:
    return len(json.dumps(prompt_for(items), ensure_ascii=False, indent=2))


def build_batches(items: list[WorkItem], batch_size: int, max_prompt_chars: int) -> list[list[WorkItem]]:
    batches: list[list[WorkItem]] = []
    current: list[WorkItem] = []
    for item in items:
        candidate = [*current, item]
        too_many_rows = len(candidate) > batch_size
        too_large = max_prompt_chars > 0 and prompt_char_count(candidate) > max_prompt_chars
        if current and (too_many_rows or too_large):
            batches.append(current)
            current = [item]
        else:
            current = candidate
    if current:
        batches.append(current)
    return batches


def request_payload(
    model: str,
    items: list[WorkItem],
    temperature: float,
    max_tokens: int,
    router_client: str,
    request_id: str,
) -> bytes:
    system = """You are a professional Korean game localizer.
Translate each source string into natural Korean for a fantasy idle RPG.
Return ONLY a JSON array of objects with exactly these keys: id and translation.
Use the supplied id unchanged and return exactly one object for every input item.
Compare every supplied source-language version before translating. Resolve differences using the key, field, and context.
Markers such as [[EN_TOKEN_0]] are protected structural placeholders. Copy them exactly and do not translate, remove, or reorder them.
Do not output the original rich-text tags directly; the program restores them after validation.
Do not add explanations, markdown fences, translator notes, or extra punctuation outside the translation.
Keep names and terminology consistent across rows; translate UI labels briefly and descriptions naturally.
"""
    body = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(prompt_for(items), ensure_ascii=False, indent=2)},
        ],
        "router": {"client": router_client, "request_id": request_id},
    }
    return json.dumps(body, ensure_ascii=False).encode("utf-8")


def response_text(payload: dict[str, Any]) -> str:
    try:
        content = payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise TranslationError("API response has no choices[0].message.content") from exc
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    raise TranslationError("unsupported message content type")


def parse_extra_headers(values: list[str]) -> dict[str, str]:
    headers: dict[str, str] = {}
    for value in values:
        name, separator, header_value = value.partition("=")
        if not separator or not name.strip():
            raise TranslationError(f"invalid --header value, expected NAME=VALUE: {value!r}")
        headers[name.strip()] = header_value
    return headers


def parse_model_output(raw: str, items: list[WorkItem], allow_linebreak_change: bool) -> dict[str, str]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    try:
        decoded = json.loads(text)
    except json.JSONDecodeError as exc:
        raise TranslationError(f"model output is not valid JSON: {exc}") from exc
    if isinstance(decoded, dict) and isinstance(decoded.get("translations"), list):
        decoded = decoded["translations"]
    if not isinstance(decoded, list):
        raise TranslationError("model output must be a JSON array")
    expected = {item.row_id: item for item in items}
    result: dict[str, str] = {}
    for entry in decoded:
        if not isinstance(entry, dict) or set(entry) != {"id", "translation"}:
            raise TranslationError("each result must contain exactly id and translation")
        row_id = entry["id"]
        translation = entry["translation"]
        if not isinstance(row_id, str) or row_id not in expected or row_id in result or not isinstance(translation, str):
            raise TranslationError(f"unexpected or duplicate result id: {row_id!r}")
        translation = restore_reference_markup(translation, expected[row_id].sources)
        validate_translation(expected[row_id].sources, translation, allow_linebreak_change)
        result[row_id] = translation
    missing = set(expected) - set(result)
    if missing:
        raise TranslationError(f"model omitted result ids: {sorted(missing)}")
    return result


def http_error_detail(exc: error.HTTPError) -> str:
    try:
        body = exc.read().decode("utf-8", errors="replace").strip()
    except Exception:
        body = ""
    return f"HTTP {exc.code}: {body[:1000]}" if body else f"HTTP {exc.code}: {exc.reason}"


def call_api(
    base_url: str,
    api_key: str,
    model: str,
    items: list[WorkItem],
    temperature: float,
    max_tokens: int,
    retries: int,
    allow_linebreak_change: bool,
    router_client: str,
    request_id: str,
    extra_headers: dict[str, str],
) -> dict[str, str]:
    url = f"{base_url.rstrip('/')}/chat/completions"
    body = request_payload(model, items, temperature, max_tokens, router_client, request_id)
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-Router-Client": router_client,
            "X-Router-Request-Id": request_id,
            **extra_headers,
        }
        req = request.Request(url, data=body, headers=headers, method="POST")
        try:
            with request.urlopen(req, timeout=180) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return parse_model_output(response_text(payload), items, allow_linebreak_change)
        except error.HTTPError as exc:
            last_error = TranslationError(http_error_detail(exc))
        except (error.URLError, TimeoutError, json.JSONDecodeError, TranslationError) as exc:
            last_error = exc
        if attempt >= retries:
            break
        delay = min(60, 2**attempt)
        print(f"  retry {attempt + 1}/{retries} after {type(last_error).__name__}: {last_error}", file=sys.stderr)
        time.sleep(delay)
    raise TranslationError(f"API batch failed: {last_error}") from last_error


def should_split_failed_batch(exc: TranslationError) -> bool:
    message = str(exc).lower()
    return any(
        marker in message
        for marker in (
            "placeholder or rich-text tag mismatch",
            "model output is not valid json",
            "model omitted result ids",
            "unexpected or duplicate result id",
            "each result must contain exactly id and translation",
            "explicit line-break count changed",
            "structural placeholder marker mismatch",
            "api response has no choices[0].message.content",
            "http 400",
            "context length",
            "maximum context",
            "too many tokens",
        )
    )


def call_api_adaptive(
    base_url: str,
    api_key: str,
    model: str,
    items: list[WorkItem],
    temperature: float,
    max_tokens: int,
    retries: int,
    allow_linebreak_change: bool,
    router_client: str,
    request_id: str,
    extra_headers: dict[str, str],
) -> dict[str, str]:
    try:
        return call_api(
            base_url,
            api_key,
            model,
            items,
            temperature,
            max_tokens,
            retries,
            allow_linebreak_change,
            router_client,
            request_id,
            extra_headers,
        )
    except TranslationError as exc:
        if len(items) <= 1 or not should_split_failed_batch(exc):
            raise
        midpoint = len(items) // 2
        print(f"  batch rejected; splitting {len(items)} rows into {midpoint}+{len(items) - midpoint}", file=sys.stderr)
        left = call_api_adaptive(
            base_url,
            api_key,
            model,
            items[:midpoint],
            temperature,
            max_tokens,
            retries,
            allow_linebreak_change,
            router_client,
            request_id,
            extra_headers,
        )
        right = call_api_adaptive(
            base_url,
            api_key,
            model,
            items[midpoint:],
            temperature,
            max_tokens,
            retries,
            allow_linebreak_change,
            router_client,
            request_id,
            extra_headers,
        )
        return {**left, **right}


def list_models(base_url: str, api_key: str, extra_headers: dict[str, str]) -> int:
    req = request.Request(
        f"{base_url.rstrip('/')}/models",
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json", **extra_headers},
        method="GET",
    )
    try:
        with request.urlopen(req, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (error.HTTPError, error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"model list failed: {exc}", file=sys.stderr)
        return 1
    for item in payload.get("data", []):
        if isinstance(item, dict) and item.get("id"):
            print(item["id"])
    return 0


def write_csv_atomic(
    path: Path,
    rows: list[dict[str, str]],
    headers: list[str],
    keep_markup: bool = False,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    review_rows = [dict(row) for row in rows]
    if not keep_markup:
        for review_row in review_rows:
            for header in headers:
                if header not in METADATA_COLUMNS and header != "context_json":
                    review_row[header] = strip_markup(review_row.get(header, ""))
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(review_rows)
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def main() -> int:
    args = parse_args()
    request_id = args.request_id or f"csv-translation-{uuid.uuid4().hex[:12]}"
    extra_headers = parse_extra_headers(args.header)
    if args.list_models:
        return list_models(args.base_url, args.api_key, extra_headers)
    if args.input is None:
        raise SystemExit("input CSV is required unless --list-models is used")
    if args.batch_size <= 0 or args.max_prompt_chars < 0 or args.retries < 0:
        raise SystemExit("--batch-size must be positive, --max-prompt-chars cannot be negative, and --retries cannot be negative")
    if not args.input.exists():
        raise SystemExit(f"input CSV not found: {args.input}")

    output = args.output or args.input.with_name(f"{args.input.stem}.draft-ko.csv")
    if output.resolve() == args.input.resolve():
        raise SystemExit("output CSV must be different from the input CSV; the source is never overwritten")
    rows, headers = read_csv(args.input)
    if args.target_column not in headers:
        raise SystemExit(f"target column {args.target_column!r} is not present in {args.input}")
    merged = merge_resume(rows, output, args.target_column)
    if output.exists() and not args.dry_run:
        write_csv_atomic(output, rows, headers, keep_markup=args.keep_markup)
    language_columns = choose_language_columns(headers, args.target_column, args.language_columns)
    if not language_columns:
        raise SystemExit("no source-language columns were found")
    items = build_work_items(rows, args.target_column, language_columns, args.overwrite, args.limit)
    batches = build_batches(items, args.batch_size, args.max_prompt_chars)
    print(f"router={args.base_url} client={args.router_client} request_id={request_id}")
    print(f"source columns={','.join(language_columns)}")
    print(f"rows={len(rows)} eligible={len(items)} resumed={merged} batches={len(batches)}")
    if args.dry_run:
        return 0

    processed = 0
    for batch_number, batch in enumerate(batches, start=1):
        print(f"batch {batch_number}/{len(batches)}: rows {processed + 1}-{processed + len(batch)} prompt_chars={prompt_char_count(batch)}")
        translations = call_api_adaptive(
            args.base_url,
            args.api_key,
            args.model,
            batch,
            args.temperature,
            args.max_tokens,
            args.retries,
            args.allow_linebreak_change,
            args.router_client,
            request_id,
            extra_headers,
        )
        for item in batch:
            rows[item.index][args.target_column] = translations[item.row_id]
        write_csv_atomic(output, rows, headers, keep_markup=args.keep_markup)
        print(f"  checkpoint saved: {output}")
        processed += len(batch)
    if not items:
        write_csv_atomic(output, rows, headers, keep_markup=args.keep_markup)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except TranslationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
