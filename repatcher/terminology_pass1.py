"""Japanese-gated terminology cleanup, without rebuilding or patching assets.

Only established nouns/labels are normalized. Dialogue voice, stage numbers,
temporary-effect qualifiers, quantities and context-dependent UI verbs remain.
"""
import re

# Japanese evidence, canonical Korean, reviewed Korean variants.
RULES = [
    ('聖なる秤', '신성한 저울', ['성스러운 저울']),
    ('後日談', '후일담', ['에필로그']),
    ('オートやる気使用', '의지 자동 사용', ['자동 헌신(의지)', '의지 자동 투자', '자동 의지 공헌', '자동 헌신', '자동 공헌']),
    ('加算倍率', '가산 배율', ['가산 계수', '합연산 계수', '가산배율']),
    ('乗算倍率', '곱연산 배율', ['승산 계수', '승산 배율', '곱연산 계수', '곱셈 계수', '곱셈 배율', '곱연산배율']),
    ('クールダウン', '재사용 대기시간', ['쿨다운', '쿨타임', '재사용 대기 시간']),
    ('クリスタルコンバーター効率', '크리스탈 변환기 효율', ['크리스탈 변환 효율']),
    ('自動回復', '자동 회복', ['재생']),
    ('レベルアップ', '레벨업', ['레벨 업']),
    ('ドロップ', '드롭', ['드랍']),
    ('リサーチドロップ率', '연구 드롭률', ['연구 자료 드롭 확률', '연구 자료 드롭률', '연구 드롭 확률', '연구 획득 확률', '연구 확률']),
    ('リサーチのドロップ率', '연구 드롭률', ['연구 자료 드롭 확률', '연구 자료 드롭률', '연구 드롭 확률', '연구 획득 확률', '연구 확률']),
    ('リサーチのドロップ量', '연구 드롭량', ['연구 자료 드롭량', '연구 획득량']),
    ('種のドロップ量', '씨앗 드롭량', ['씨앗 획득량']),
    ('経験値ドロップ量', '경험치 드롭량', ['경험치 획득량']),
    ('攻撃付加', '공격 부가', ['공격 부착', '공격부가']),
    ('防御付加', '방어 부가', ['방어 부착', '방어부가']),
    ('陣形維持', '진형 유지', ['진형유지']),
    ('陣形回復', '진형 회복', ['진형회복']),
    ('魔法理論派', '마법 이론파', ['마법 이론가', '마법이론파', '마법 이론학파']),
    ('実用魔法派', '실용 마법파', ['실용마법학파', '실용 마법학파', '실용마법파']),
    ('古典魔法派', '고전 마법파', ['고전마법학파', '고전 마법학파', '고전마법파']),
    ('天才派', '천재학파', ['천재 학파', '천재파']),
    ('人造アーティファクト', '인공 아티팩트', ['인조 부품', '인조 아티팩트']),
    ('アーティファクト', '아티팩트', ['유물']),
    ('魔物のリサーチ', '마물 연구', ['마물 조사']),
    ('古代の石碑', '고대 비석', ['고대 석비']),
    ('スライム愛好家', '슬라임 애호가', ['슬라임 마니아']),
    ('ミスターグルメ', '미식가', ['미스터 구르메', '미스터구르메']),
    ('幼い子供', '어린아이', ['어린 아이']),
    ('耐性', '내성', ['저항력']),
    ('ルーティン', '일과', ['루틴']),
    ('習慣', '습관', ['습득 포인트']),
    ('習慣効率', '습관 효율', ['습득 효율']),
    ('リソース', '자원', ['리소스']),
    ('パッシブスキル', '패시브 스킬', ['패시브 어빌리티']),
]

EXACT_LABELS = {
    '{0}のドロップ率': '{0} 드롭률',
    '{0}のドロップ量': '{0} 드롭량',
    'ひとときのやすらぎ': '잠시의 평온',
    'アジトを制圧する': '은신처 제압하기',
    '魔物の群れ': '마물 무리',
    'クエストスピード': '퀘스트 속도',
    '[ 概要 ]': '[ 개요 ]',
    'エリクサーを使う': '엘릭서 사용',
    'ポーションを使う': '포션 사용',
    '遺言を聞く': '유언 듣기',
}

# These are unambiguous game-system phrases, verified against the Japanese
# glossary. They also occur in English-expanded help paragraphs whose Japanese
# cell omits that whole paragraph; the established resource name still applies.
SYSTEM_ALIASES = [
    ('연구 자료 드롭 확률', '연구 드롭률'),
    ('연구 자료 드롭률', '연구 드롭률'),
    ('연구 자료 드롭량', '연구 드롭량'),
    ('습득 포인트', '습관'), ('습득 효율', '습관 효율'),
    ('패시브 어빌리티', '패시브 스킬'),
    ('레벨 업', '레벨업'),
]


def replace_term(value, alias, canonical):
    # Correct particles only when the replaced noun changes final-consonant
    # status. Never rewrite arbitrary following syllables inside another word.
    def final_consonant(word):
        c = word[-1]
        return (ord(c) - ord('가')) % 28 if '가' <= c <= '힣' else None
    old_end, new_end = final_consonant(alias), final_consonant(canonical)
    if old_end is not None and new_end is not None and bool(old_end) != bool(new_end):
        particles = {
            '으로': '으로' if new_end and new_end != 8 else '로',
            '로': '으로' if new_end and new_end != 8 else '로',
            '은': '은' if new_end else '는', '는': '은' if new_end else '는',
            '이': '이' if new_end else '가', '가': '이' if new_end else '가',
            '을': '을' if new_end else '를', '를': '을' if new_end else '를',
            '과': '과' if new_end else '와', '와': '과' if new_end else '와',
        }
        pattern = re.escape(alias) + r'(으로|로|은|는|이|가|을|를|과|와)(?=$|[\s.,!?…:;\"\x27“”‘’\)\]])'
        value = re.sub(pattern, lambda m: canonical + particles[m[1]], value)
    return value.replace(alias, canonical)


def refine(row, ko):
    ja = row['ja']
    for alias, canonical in SYSTEM_ALIASES:
        ko = replace_term(ko, alias, canonical)
    for source, canonical, aliases in RULES:
        if source in ja:
            for alias in sorted(aliases, key=len, reverse=True):
                ko = replace_term(ko, alias, canonical)
    if '魔物のリサーチ' in ja:
        ko = ko.replace('마물들을 조사', '마물을 연구')
    if row['table'] == '[Translation]Sentence_All' and row['id'] == 'OnQueueSlotNumberChanged':
        ko = ko.replace('나태에서 칸을', '나태에서 슬롯을')
    if 'ピン' in ja:
        ko = re.sub(r'(?<![가-힣])핀', '고정', ko)
        ko = ko.replace('고정(고정)', '고정')
    if row['field'].lower() in {'name', 'title'} and ja in EXACT_LABELS:
        temporary = '임시' in ko
        permanent = '영구' in ko
        all_effects = ko.startswith('모든 ')
        ko = EXACT_LABELS[ja]
        if all_effects:
            ko = '모든 ' + ko
        if temporary:
            ko += ' (임시)'
        if permanent:
            ko += ' (영구)'
    # Keep existing temporary/permanent/all-effect distinctions. Standardize
    # only where the word "temporary" is placed within the two quest labels.
    if row['table'] in {'[Translation]Quest_CompleteEffect', '[Translation]Quest_CompleteEffectTitle'} and row['field'] == 'name':
        if ko.startswith('임시 ') and not ko.endswith(' (임시)'):
            ko = ko[3:] + ' (임시)'
    # Spacing fixes tied to normalized terminology, not a dialogue-style pass.
    if 'ルーティン' in ja:
        ko = ko.replace('일과과 ', '일과와 ')
    if row['table'] == 'YC_HelpSection' and row['id'] == 'routine':
        ko = re.sub(r'[ \t]+(?=\r?$)', '', ko, flags=re.M)
    return ko


def glossary_rows():
    rows = [{'ja': j, 'ko': k, 'aliases': '|'.join(a), 'basis': '일본어 검사 JSON 기반 1차 용어 통일; 텍스트만 수정'} for j, k, a in RULES]
    rows += [{'ja': j, 'ko': k, 'aliases': '', 'basis': '일본어 동일 원문 라벨 1차 통일'} for j, k in EXACT_LABELS.items()]
    rows += [{'ja': 'ピン', 'ko': '고정', 'aliases': '핀', 'basis': '같은 고정 기능의 명칭 통일'}]
    rows += [{'ja': '習慣', 'ko': '습관', 'aliases': '습득 포인트', 'basis': '일본어 자원명; 같은 자원을 가리키는 도움말의 영문 확장 문단에도 적용'}]
    return rows
