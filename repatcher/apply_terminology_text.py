"""Apply pass-one terminology to text sources and report; never build binaries."""
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from review_japanese_terms import read_memory, repair, APPROVED_MEANINGS
from terminology_pass1 import refine, glossary_rows

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'work/translation'
TAG = re.compile(r'</?(?:b|i|u|s|size|sprite|link|color|alpha|font|material|align|voffset|cspace|mspace|indent|line-height|mark|nobr|style|sub|sup)\b[^>]*>', re.I)
SLOT = re.compile(r'(?<!\{)\{\d+(?:,\s*-?\d+)?(?::[^{}]*)?\}(?!\})')


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def validate_change(before, after, key):
    assert TAG.findall(before) == TAG.findall(after), (key, 'TMP tag changed')
    assert SLOT.findall(before) == SLOT.findall(after), (key, 'placeholder changed')
    assert re.findall(r'\d+(?:\.\d+)?', before) == re.findall(r'\d+(?:\.\d+)?', after), (key, 'number changed')
    for marker in ['임시', '영구', '모든']:
        assert (marker in before) == (marker in after), (key, marker)


def cell_spans(raw):
    records, fields = [], []
    start = at = 0
    quoted = False
    while at < len(raw):
        char = raw[at]
        if char == '"':
            if quoted and at + 1 < len(raw) and raw[at + 1] == '"':
                at += 2
                continue
            quoted = not quoted
        if not quoted and char in ',\r\n':
            fields.append((start, at))
            if char != ',':
                records.append(fields)
                fields = []
                if char == '\r' and at + 1 < len(raw) and raw[at + 1] == '\n':
                    at += 1
            start = at + 1
        at += 1
    if start < len(raw):
        fields.append((start, len(raw)))
        records.append(fields)
    return records


def sync_workbook(changes):
    path = OUT / 'translation_workbook.final.csv'
    original_bytes = path.read_bytes()
    raw = original_bytes.decode('utf-8-sig')
    before = list(csv.DictReader(io.StringIO(raw, newline='')))
    spans = cell_spans(raw)
    assert len(spans) == len(before) + 1
    lookup = defaultdict(set)
    for row in changes:
        lookup[(row['table'], row['id'], row['field'], re.sub(r'\s+', '', row['ja']))].add(row['ko'])
    edits, log, after = [], [], []
    for n, original in enumerate(before, 1):
        row = dict(original)
        stem = Path(row['source_file']).stem
        table = '[Translation]' + stem[12:] if stem.startswith('Translation_') else stem
        ident = '' if table == 'UniqueEquipmentNameList' else row['key']
        known = lookup.get((table, ident, row['field'], re.sub(r'\s+', '', row['ja'])))
        if known and len(known) == 1:
            row['ko'] = next(iter(known))
        elif row['ja'].strip() not in {'', '>', '<', '-', '*', '...'} and (table != 'backers' or row['field'] in {'UpgradeName', 'UpgradeDescription'}):
            row['ko'] = refine({'table': table, 'id': ident, 'field': row['field'], 'ja': row['ja']}, row['ko'])
        if original['ko'] != row['ko']:
            validate_change(original['ko'], row['ko'], (table, ident, row['field']))
            at, end = spans[n][8]
            if raw[at:end].startswith('"'):
                encoded = '"' + row['ko'].replace('"', '""') + '"'
            else:
                buffer = io.StringIO(newline='')
                csv.writer(buffer).writerow([row['ko']])
                encoded = buffer.getvalue()[:-2]
            edits.append((at, end, encoded))
            log.append({k: row[k] for k in ('source_file', 'key', 'field', 'ja', 'ko')} | {'ko_before': original['ko']})
        assert all(original[k] == row[k] for k in row if k != 'ko')
        after.append(row)
    for at, end, value in reversed(edits):
        raw = raw[:at] + value + raw[end:]
    assert list(csv.DictReader(io.StringIO(raw, newline=''))) == after
    encoded = raw.encode('utf-8')
    if original_bytes.startswith(b'\xef\xbb\xbf'):
        encoded = b'\xef\xbb\xbf' + encoded
    path.write_bytes(encoded)
    with (OUT / 'japanese_terminology_pass1_workbook_repairs.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['source_file', 'key', 'field', 'ja', 'ko_before', 'ko'])
        writer.writeheader(); writer.writerows(log)
    return log


def main():
    protected = json.loads((OUT / 'terminology_pass1_protected_hashes.json').read_text(encoding='utf-8'))
    for path, expected in protected.items():
        assert digest(path) == expected, ('protected binary changed before text pass', path)
    before = json.loads((OUT / 'terminology_pass1_before.json').read_text(encoding='utf-8'))
    after = read_memory()
    assert len(before) == len(after)
    changes = []
    for old, new in zip(before, after):
        new['ko'] = repair(new)
        assert {k: v for k, v in old.items() if k != 'ko'} == {k: v for k, v in new.items() if k != 'ko'}
        if old['ko'] != new['ko']:
            validate_change(old['ko'], new['ko'], (new['table'], new['id'], new['field']))
            changes.append(new | {'ko_before': old['ko']})
    with (OUT / 'japanese_terminology_pass1_repairs.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['table', 'id', 'field', 'en', 'ja', 'ko_before', 'ko'])
        writer.writeheader(); writer.writerows(changes)
    workbook_log = sync_workbook(changes)

    # Refresh English-key legacy glossary only where the exact old label and
    # its English lookup identify a unique reviewed replacement.
    by_english = defaultdict(set)
    for row in changes:
        if row['field'].lower() in {'name', 'title'} and len(row['en']) < 100:
            by_english[(row['en'], row['ko_before'])].add(row['ko'])
    glossary_path = OUT / 'fantasy_glossary.final.csv'
    glossary = list(csv.DictReader(glossary_path.open(encoding='utf-8-sig', newline='')))
    legacy_count = 0
    for entry in glossary:
        values = by_english.get((entry['source_term'], entry['canonical_ko']))
        if values and len(values) == 1:
            entry['canonical_ko'] = next(iter(values))
            entry['policy'] = '일본어 동일 원문 1차 용어 통일'
            entry['notes'] = '현행 일본어 기준: japanese_help_glossary.csv; 텍스트만 수정'
            legacy_count += 1
    if legacy_count:
        with glossary_path.open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(glossary[0]))
            writer.writeheader(); writer.writerows(glossary)

    source_path = OUT / 'japanese_same_source_audit.json'
    source_hash = digest(source_path)
    source = json.loads(source_path.read_text(encoding='utf-8'))
    places = []
    for row in csv.DictReader((OUT / 'place_names.windows_2.8.2.csv').open(encoding='utf-8-sig', newline='')):
        places.extend((alias, row['canonical_ko']) for alias in row['aliases'].split('|'))
    places.sort(key=lambda pair: len(pair[0]), reverse=True)
    def normalized(ko):
        for alias, canonical in places:
            ko = ko.replace(alias, canonical)
        return ko
    changed_keys = {(r['table'], r['id'], r['field'], r['en'], r['ja']) for r in changes}
    results = []
    for group in source['installed']['findings']:
        variants = defaultdict(list)
        touched = 0
        for variant in group['variants']:
            for record in variant['occurrences']:
                ko = normalized(repair(record))
                ref = {k: record[k] for k in ('table', 'id', 'field', 'row', 'en')}
                ref['snapshot_ko'] = record['ko']
                variants[ko].append(ref)
                touched += (record['table'], record['id'], record['field'], record['en'], record['ja']) in changed_keys
        bases = {re.sub(r'^임시\s+|\s*\(임시\)$', '', re.sub(r'\s+\d+(?:/\d+)?$', '', ko.strip())) for ko in variants}
        if len(variants) == 1:
            status = 'single_translation_in_text'
        elif len(bases) == 1:
            status = 'stage_or_effect_qualifier_preserved'
        elif group['category'] == 'context-review':
            status = 'ui_context_preserved'
        else:
            status = 'remaining_sentence_or_context_review'
        results.append({
            'group_id': group['group_id'], 'ja': group['ja'],
            'snapshot_category': group['category'], 'snapshot_variant_count': group['variant_count'],
            'text_variant_count': len(variants), 'status': status,
            'fields_changed_in_pass1': touched,
            'text_variants': [{'ko': ko, 'references': refs} for ko, refs in sorted(variants.items())],
        })
    review_path = OUT / 'japanese_same_source_review.json'
    reviews = json.loads(review_path.read_text(encoding='utf-8'))
    by_id = {r['group_id']: r for r in results}
    for group_id, review in reviews.items():
        result = by_id[group_id]
        review['text_pass1'] = {
            'status': result['status'], 'text_variant_count': result['text_variant_count'],
            'fields_changed_in_this_pass': result['fields_changed_in_pass1'],
            'built_or_applied_to_game': False,
        }
    reviews['JA-f61233dba1a3']['source_context_note'] = '다음 일본어 화자는 프란츠입니다. 소개문 JP/EN 및 뒤 대사의 원문 불일치는 docs/CHARACTER_TITLE_REVIEW.md에 기록했습니다. 한국어 행 혼입으로 단정하지 않습니다.'
    review_path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    for path, expected in protected.items():
        assert digest(path) == expected, ('protected binary changed during text pass', path)
    assert digest(source_path) == source_hash, 'historical audit snapshot changed'
    summary = {
        'text_only': True, 'built': False, 'applied_to_game': False,
        'translation_fields_changed': len(changes), 'tables_changed': len({r['table'] for r in changes}),
        'workbook_korean_cells_changed': len(workbook_log), 'legacy_glossary_entries_changed': legacy_count,
        'glossary_pass1_entries': len(glossary_rows()),
        'audit_groups_processed': len(results), 'audit_groups_touched_in_this_pass': sum(r['fields_changed_in_pass1'] > 0 for r in results),
        'group_status_counts': dict(Counter(r['status'] for r in results)),
        'protected_binary_hash_check': 'PASS', 'protected_binary_count': len(protected),
        'source_japanese_english_preserved': True, 'numbers_placeholders_TMP_tags_preserved': True,
        'temporary_permanent_all_qualifiers_preserved': True,
        'historical_snapshot_sha256': source_hash,
    }
    report = {
        'summary': summary, 'changes': changes, 'groups': results,
        'meaning_review_remaining': [],
        'approved_meaning_decisions': APPROVED_MEANINGS,
        'protected_binary_sha256': protected,
    }
    (OUT / 'japanese_terminology_pass1.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = [
        '# 일본어 기준 1차 용어 통일 — 텍스트 수정', '',
        f"번역 {len(changes)}필드({summary['tables_changed']}개 표), 번역 원장 한국어 {len(workbook_log)}셀을 수정했습니다. 기존 JSON의 184개 발견 그룹을 전부 처리 상태와 함께 다시 정리했습니다.", '',
        '**빌드와 게임 적용은 하지 않았습니다.** 설치된 패치기는 v0.2.3이며 이번 텍스트 변경이 들어 있지 않습니다. 게임 자산 5개·패치기 EXE 2개의 SHA-256은 작업 시작과 같습니다.', '',
        '## 통일한 용어', '', '| 일본어 / 개념 | 통일 표기 |', '|---|---|',
        '| 聖なる秤 | 신성한 저울 |',
        '| オートやる気使用 | 의지 자동 사용 |',
        '| 加算倍率 / 乗算倍率 | 가산 배율 / 곱연산 배율 |',
        '| クールダウン | 재사용 대기시간 |',
        '| リサーチドロップ率 / 種のドロップ量 | 연구 드롭률 / 씨앗 드롭량 |',
        '| クリスタルコンバーター効率 | 크리스탈 변환기 효율 |',
        '| 後日談 / ピン / レベルアップ | 후일담 / 고정 / 레벨업 |',
        '| 人造アーティファクト / 古代の石碑 | 인공 아티팩트 / 고대 비석 |',
        '| 自動回復 / 習慣 | 자동 회복 / 습관 |', '',
        '임시 효과 표기는 `(임시)`로 위치를 맞추되 임시/영구/모든 효과의 구분을 유지했습니다. 대화 단계 번호, 수치, 변수, 실제 TMP 태그, 일본어·영어 원문 열은 보존했습니다.', '',
        '## 기존 184그룹의 현재 텍스트 상태', '', '| 상태 | 그룹 수 |', '|---|---:|',
    ]
    lines += [f'| {status} | {count} |' for status, count in sorted(summary['group_status_counts'].items())]
    lines += [
        '', '## 남은 의미·문맥 검토', '',
        '전체 문장을 같은 문체로 재작성하지 않았습니다. `나/당신/주인공`, `장비/장착`, `환생/환생 횟수`, `총 경험치/획득 경험치`, 단위의 `%/+` 등은 화자·기능·측정값이 달라 자동 합치지 않았습니다.', '',
        '액체 트렌트 수식, 자동 레벨업 처리량, 알더의 해방자 언급은 이후 사용자 선택으로 확정했습니다. approved_meaning_translations.json과 APPROVED_MEANING_DECISIONS.md의 결정을 따릅니다. 프란츠 소개문의 원문 내부 충돌은 CHARACTER_TITLE_REVIEW.md의 기록을 따릅니다.', '',
        '## 파일', '',
        '- `japanese_terminology_pass1.json`: 184그룹의 정리 후 번역·위치·처리 상태와 남은 의미 검토.',
        '- `japanese_terminology_pass1_repairs.csv`: 이번 번역 필드 변경 전후.',
        '- `japanese_terminology_pass1_workbook_repairs.csv`: 번역 원장 한국어 변경 전후.',
        '- `japanese_help_glossary.csv`: 확정 이름과 이번 용어를 포함한 현행 일본어 용어집.',
        '- `japanese_help_term_repairs.csv`: 다음 빌드용 누적 검토 번역. 이번에는 EXE에 반영하지 않음.',
        '- `japanese_same_source_audit.json`: 최초 검사 원본 스냅샷. 비교 증거로 보존.', '',
    ]
    (ROOT / 'docs/TERMINOLOGY_PASS1.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
