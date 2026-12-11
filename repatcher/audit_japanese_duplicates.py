"""Read-only audit: identical Japanese sources with differing Korean translations.

Reads installed TextAssets, not a historical pack. All fields and all tables are
included. Exact Japanese equality is the grouping key; source whitespace, tags,
punctuation, numbers and variables are never discarded to manufacture a match.
Only audit artifacts are written. This script cannot patch game assets.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from patch_pc_textassets import load_tables, language_groups, identity_header, row_value
from unity_io import close_environment

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'work/translation'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def whitespace(value):
    return re.sub(r'\s+', '', value)


def stage_base(value):
    # Diagnostics only. The exact original variants are always retained.
    return re.sub(r'\s+\d+(?:/\d+)?$', '', value.strip())


def classify(ja, variants, records):
    values = [v['ko'] for v in variants]
    if ja.strip() in {'>', '<', '-', '*', '...'}:
        return 'source-placeholder', '일본어 문장이 아닌 기호만 들어간 원장 셀입니다. 실제 동일 일본어 번역 충돌과 구분합니다.'
    if any(not v.strip() for v in values):
        return 'missing-translation', '일본어가 같은데 한국어가 빈 셀이 섞여 있습니다.'
    if len({whitespace(v) for v in values}) == 1:
        return 'spacing-only', '한국어의 띄어쓰기·줄바꿈만 다릅니다.'
    if len({stage_base(v) for v in values}) == 1:
        return 'stage-only', '한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.'
    if ja in {'装備', '使用', '外す', '閉じる', '投入', 'アクション', '編成', '転生', '合計経験値', '何もしない', 'ステータス', 'インターバル', 'スキップ', '邪眼', '理想', '[ 概要 ]', '{0}の最大値', 'ステータス+', 'オフラインボーナス+', '最大Hp'}:
        return 'context-review', 'UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.'
    temporary = {re.sub(r'^임시\s+|\s*\(임시\)$', '', v.strip()) for v in values}
    if len(temporary) == 1:
        return 'temporary-label', '임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.'
    if len(ja) <= 50 and not re.search(r'[。！？\n]', ja) and all(len(v) < 100 for v in values) and all(r['field'].lower() in {'name', 'title'} for r in records):
        return 'name-variant', '같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.'
    return 'sentence-variant', '동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.'


def groups_for(entries):
    groups = defaultdict(list)
    for entry in entries:
        if entry['ja'].strip():
            groups[entry['ja']].append(entry)
    results = []
    for ja, records in sorted(groups.items()):
        by_ko = defaultdict(list)
        for r in records:
            by_ko[r['ko']].append(r)
        if len(by_ko) < 2:
            continue
        variants = [{'ko': ko, 'occurrences': rs} for ko, rs in sorted(by_ko.items())]
        category, reason = classify(ja, variants, records)
        by_identity = defaultdict(set)
        by_english = defaultdict(set)
        for r in records:
            by_identity[(r['table'], r['id'], r['field'])].add(r['ko'])
            by_english[r['en']].add(r['ko'])
        results.append({
            'group_id': 'JA-' + hashlib.sha256(ja.encode()).hexdigest()[:12],
            'ja': ja, 'category': category, 'reason': reason,
            'occurrences': len(records), 'variant_count': len(variants),
            'same_table_id_field_conflict': any(len(ks) > 1 for ks in by_identity.values()),
            'same_english_also_conflicts': any(len(ks) > 1 for ks in by_english.values()),
            'variants': variants,
        })
    return groups, results


def markdown_cell(value):
    return value.replace('|', '\\|').replace('\r', '').replace('\n', '<br>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT.parent / 'YourChronicle_Data')
    args = parser.parse_args()
    asset_names = ['resources.assets', 'sharedassets0.assets', 'sharedassets1.assets']
    before = {name: digest(args.data / name) for name in asset_names}
    tables, envs = load_tables(args.data)
    entries = []
    for name, table in sorted(tables.items()):
        headers = table.rows[0]
        groups, _ = language_groups(headers)
        for row_number, row in enumerate(table.rows[1:], 2):
            ident = row_value(row, headers, identity_header(headers))
            context = {
                f: {lang: row_value(row, headers, g.get(lang)) for lang in ('ja', 'en')}
                for f, g in groups.items()
            }
            for field, group in groups.items():
                entries.append({
                    'table': name, 'row': row_number, 'id': ident, 'field': field,
                    'ja': row_value(row, headers, group.get('ja')),
                    'ko': row_value(row, headers, group.get('zh')),
                    'en': row_value(row, headers, group.get('en')),
                    'context': context,
                })
    for environment in envs.values():
        close_environment(environment)
    groups, findings = groups_for(entries)
    saved_reviews = json.loads((OUT / 'japanese_same_source_review.json').read_text(encoding='utf-8'))
    by_id = {g['group_id']: g for g in findings}
    reviews = {key: value for key, value in saved_reviews.items() if key in by_id}
    for group_id, review in reviews.items():
        by_id[group_id]['manual_review'] = review
    # The workbook is an older/different-version source. Audit separately so its
    # old translations are never mistaken for installed-game conflicts.
    workbook = OUT / 'translation_workbook.final.csv'
    workbook_hash = digest(workbook)
    source_entries = []
    with workbook.open(encoding='utf-8-sig', newline='') as f:
        for n, row in enumerate(csv.DictReader(f), 2):
            source_entries.append({
                'table': row['source_file'], 'row': row['row_number'], 'workbook_row': n,
                'id': row['key'], 'field': row['field'], 'ja': row['ja'],
                'ko': row['ko'], 'en': row['en'], 'context': row.get('context_json', ''),
            })
    workbook_groups, workbook_findings = groups_for(source_entries)
    counts = Counter(g['category'] for g in findings)
    result = {
        'source_language': 'ja', 'comparison': 'exact Japanese and exact Korean; no source normalization',
        'installed': {
            'data_directory': str(args.data.resolve()), 'tables': len(tables),
            'fields': len(entries), 'nonempty_japanese_fields': sum(bool(r['ja'].strip()) for r in entries),
            'empty_japanese_fields_excluded': sum(not r['ja'].strip() for r in entries),
            'unique_japanese_sources': len(groups), 'conflict_groups': len(findings),
            'affected_fields': sum(g['occurrences'] for g in findings),
            'category_counts': dict(counts), 'source_sha256': before,
            'same_japanese_and_english_conflict_groups': sum(g['same_english_also_conflicts'] for g in findings),
            'manual_review_priority_counts': dict(Counter(r['priority'] for r in reviews.values())),
            'findings': findings,
        },
        'workbook': {
            'path': str(workbook.resolve()), 'sha256': workbook_hash,
            'fields': len(source_entries), 'unique_japanese_sources': len(workbook_groups),
            'conflict_groups': len(workbook_findings),
            'affected_fields': sum(g['occurrences'] for g in workbook_findings),
            'source_placeholder_groups': sum(g['category'] == 'source-placeholder' for g in workbook_findings),
            'findings': workbook_findings,
        },
        'limitations': [
            'Conflict means different Korean text for identical Japanese, not a confirmed translation error.',
            'All translated TextAsset fields are included; static UI without a paired Japanese source cannot be grouped.',
            'The workbook is reported separately; it is not merged with installed-game findings.',
            'No translations, patcher binaries, game assets, commits or releases are modified.',
        ],
    }
    for name, original_hash in before.items():
        assert digest(args.data / name) == original_hash, ('game asset changed during audit', name)
    assert digest(workbook) == workbook_hash, 'workbook changed during audit'
    result['read_only_hash_check'] = 'PASS'
    (OUT / 'japanese_same_source_audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    fields = ['dataset', 'group_id', 'category', 'reason', 'review_priority', 'review_note', 'variant_count', 'occurrences', 'ja', 'ko', 'table', 'row', 'id', 'field', 'en']
    with (OUT / 'japanese_same_source_findings.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for dataset, grouped in [('installed', findings), ('workbook', workbook_findings)]:
            for group in grouped:
                for variant in group['variants']:
                    for record in variant['occurrences']:
                        writer.writerow({
                            'dataset': dataset,
                            'review_priority': group.get('manual_review', {}).get('priority', ''),
                            'review_note': group.get('manual_review', {}).get('note', ''),
                            **{key: group[key] for key in ('group_id', 'category', 'reason', 'variant_count', 'occurrences', 'ja')},
                            **{key: record[key] for key in ('ko', 'table', 'row', 'id', 'field', 'en')},
                        })
    report = [
        '# 동일 일본어 원문 / 한국어 번역 불일치 검사', '',
        '검사일: 2026-12-11. 번역은 수정하지 않았습니다.', '',
        f"현재 설치 게임의 번역표 {len(tables)}개, 전체 언어 필드 {len(entries):,}개를 읽었습니다. 일본어가 있는 {result['installed']['nonempty_japanese_fields']:,}개 필드를 일본어 원문이 완전히 같은 경우끼리 묶었습니다.", '',
        f"- 서로 다른 한국어가 있는 일본어 원문: **{len(findings)}그룹 / {sum(g['occurrences'] for g in findings):,}개 필드**.",
        f"- 그중 영어까지 같은데 한국어가 다른 경우도 {sum(g['same_english_also_conflicts'] for g in findings)}그룹 있습니다. 영어의 차이만으로 모든 불일치가 설명되지는 않습니다.",
        '- 이름·UI 라벨·설명·대사·도움말·공지·전투 로그·후원자·버전 기록을 모두 포함합니다.',
        '- 일본어의 공백·문장부호·태그·변수·숫자를 제거하여 억지로 같은 원문으로 취급하지 않았습니다.',
        '- 차이가 있다는 사실과 번역 오류 판정은 다릅니다. 단계 번호·임시 효과·문맥 차이는 별도로 표시합니다.',
        f"- 번역 원장 {len(source_entries):,}행은 별도로 검사하여 {len(workbook_findings)}그룹을 기록했습니다. 버전이 다른 원장을 현행 게임 결과와 합산하지 않습니다.",
        f"- 원장 결과의 기호만 있는 원문 {sum(g['category'] == 'source-placeholder' for g in workbook_findings)}그룹은 실제 일본어 문장과 구분하여 표시했습니다.",
        '- 원본 자산 3개와 번역 원장의 검사 전후 SHA-256 동일: PASS.', '',
        '## 직접 대조에서 확인한 우선 검토 항목', '',
        'P1은 일본어와 의미·정보가 달라진 사례, P2는 명칭·용어·내용 통일 검토, P3는 표현·표기 차이입니다. 번호·임시 표시·UI 역할만으로 자동 오류 판정을 내리지 않았습니다. 수정은 적용하지 않았습니다.', '',
        '| 우선순위 | 그룹 | 직접 대조 결과 |', '|---|---|---|',
    ]
    for group_id, review in reviews.items():
        report.append(f"| {review['priority']} | [{group_id}](#{group_id.lower()}) | {markdown_cell(review['note'])} |")
    report += [
        '',
        '## 현재 게임 분류', '', '| 분류 | 그룹 수 |', '|---|---:|',
    ]
    report += [f'| {category} | {count} |' for category, count in sorted(counts.items())]
    report += ['', '## 현재 게임 전체 발견 목록', '']
    for group in findings:
        report += [f"<a id=\"{group['group_id'].lower()}\"></a>", '', f"### {group['group_id']} — {group['category']}", '', group['reason'], '']
        if 'manual_review' in group:
            review = group['manual_review']
            report += [f"**직접 대조 ({review['priority']}):** {review['note']}", '']
        report += ['**일본어**', '', '> ' + group['ja'].replace('\n', '\n> '), '', '| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |', '|---|---|']
        for variant in group['variants']:
            refs = '<br>'.join(markdown_cell(f"{r['table']} / {r['id']} / {r['field']} / {r['row']}") for r in variant['occurrences'])
            report.append(f"| {markdown_cell(variant['ko'])} | {refs} |")
        report.append('')
    report += ['## 재검사', '', '`PYTHONPATH`에 `pydeps`, `work/tools`, `repatcher`를 포함하고 `python repatcher/audit_japanese_duplicates.py --data <현재 게임 Data 폴더>`를 실행합니다.', '', '전체 영어 문맥과 같은 행의 일본어 이름·설명은 JSON의 `context`에 보존합니다. 원장 결과 전체는 JSON과 CSV의 `workbook` 구분에 있습니다.', '']
    (OUT / 'japanese_same_source_audit.md').write_text('\n'.join(report), encoding='utf-8')
    print(json.dumps({
        'tables': len(tables), 'fields': len(entries), 'installed_conflict_groups': len(findings),
        'installed_affected_fields': sum(g['occurrences'] for g in findings),
        'categories': dict(counts), 'workbook_conflict_groups': len(workbook_findings),
        'read_only_hash_check': 'PASS',
    }, ensure_ascii=False))


if __name__ == '__main__':
    main()
