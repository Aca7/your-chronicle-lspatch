"""Review every shipped translation field against Japanese and help terminology.

Writes exact-source repairs; never rewrites a Japanese/English source cell or a
historical asset pack. The curated rules below are intentionally Japanese-gated.
"""
import csv
import gzip
import json
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path
from terminology_pass1 import refine, glossary_rows

ROOT = Path(__file__).resolve().parent
TRANSLATION = ROOT.parent / 'work/translation'
APPROVED_MEANINGS = json.loads((TRANSLATION / 'approved_meaning_translations.json').read_text(encoding='utf-8'))
ELEMENTS = dict(zip('火水風土雷氷光闇', ['불', '물', '바람', '땅', '번개', '얼음', '빛', '어둠']))


def read_memory():
    data = gzip.decompress((ROOT / 'data.gz').read_bytes())
    at = 0

    def integer():
        nonlocal at
        result = struct.unpack_from('<i', data, at)[0]
        at += 4
        return result

    def string():
        nonlocal at
        size = integer()
        result = data[at:at + size].decode('utf-8')
        at += size
        return result

    assert string() == 'YC-REPATCH-1'
    string(); string()
    rows = []
    for _ in range(integer()):
        table = string(); string()
        for _ in range(integer()):
            field = string()
            for _ in range(integer()):
                ident, en, ja, ko = [string() for _ in range(4)]
                rows.append(dict(table=table, id=ident, field=field, en=en, ja=ja, ko=ko))
    return rows


# Japanese, canonical Korean, explicitly reviewed obsolete Korean forms.
TERMS = [
    ('グリムヒルト', '그림힐트', ['그림힐드']),
    ('エルイシア', '엘루이시아', ['엘이시아', '엘루시아']),
    ('イオナ', '이오나', ['여나', '연아']),
    ('ギリング', '길링', ['기링']),
    ('イルザ', '일사', ['일사(이)']),
    ('剛腕の剣士', '강완의 검사', ['근육질 검사', '강골의 검사', '우람한 팔의 검사', '우람한 검사']),
    ('氷の魔帝', '얼음의 마제', ['얼음의 대마법사', '얼음 대마법사']),
    ('エレメンタルマスター', '정령술의 대가', ['원소술사', '정령술사']),
    ('インスタントアクション', '즉시 행동', ['즉시 액션']),
    ('付加効果', '추가 효과', ['부가 효과']),
    ('オーブテンプレート', '보주 템플릿', ['오브 템플릿']),
    ('クリスタルコンバーター', '크리스탈 변환기', ['수정 변환기']),
    ('オフラインボーナス', '오프라인 보너스', ['오프라인 보상']),
    ('転生の儀式', '환생 의식', ['환생의 의식']),
    ('プレート', '플레이트', ['태블릿']),
    ('火魔法', '불 마법', ['화염 마법', '화염마법', '화속성 마법']),
    ('火の魔法', '불 마법', ['화염 마법', '화염마법']),
    ('水魔法', '물 마법', ['수류 마법', '수냉 마법', '수속성 마법']),
    ('風魔法', '바람 마법', ['질풍 마법', '풍속성 마법', '바람의 마법']),
    ('土魔法', '땅 마법', ['대지 마법', '토속 마법', '토속성 마법']),
    ('土術師', '땅 마법사', ['대지 마법사']),
    ('水術師', '물 마법사', ['물의 마법사']),
    ('風術師', '바람 마법사', ['바람의 마법사']),
    ('水魔法使い', '물 마법사', ['물의 마법사']),
    ('土魔法使い', '땅 마법사', ['대지 마법사']),
    ('火の魔導書', '불의 마도서', ['화염 마도서']),
    ('水の魔導書', '물의 마도서', ['수류 마도서']),
    ('土の魔導書', '땅의 마도서', ['대지의 마도서']),
    ('土の精霊', '땅의 정령', ['대지의 정령']),
    ('土の大精霊', '땅의 대정령', ['대지의 대정령']),
    ('火の魔力', '불의 마력', ['화염 마력', '화염의 마력']),
    ('土の魔力', '땅의 마력', ['대지의 마력']),
    ('火属性', '불 속성', ['화염 속성', '화속성']),
    ('水属性', '물 속성', ['수속성']),
    ('風属性', '바람 속성', ['풍속성']),
    ('土属性', '땅 속성', ['대지 속성', '토속성']),
    ('光属性', '빛 속성', ['광속성']),
    ('闇属性', '어둠 속성', ['암속성', '암흑 속성']),
    ('ファイアーアーマー', '파이어 아머', ['화염 갑옷']),
    ('ウォーターアーマー', '워터 아머', ['수류 갑옷']),
    ('ウインドアーマー', '윈드 아머', ['질풍 갑옷']),
    ('アースアーマー', '어스 아머', ['대지 갑옷']),
    ('ハイドロブレード', '하이드로 블레이드', ['하이드로 블래스트']),
    ('ファイアーボール', '파이어볼', ['파이어 볼']),
    ('ウォーターボール', '워터볼', ['워터 볼']),
    ('魔大陸', '마대륙', ['마왕국']),
    ('廃棄神殿', '버려진 신전', ['망각의 신전', '폐기된 신전']),
    ('深紅のネックレス', '진홍빛 목걸이', ['심홍의 목걸이']),
    ('魔法理論派', '마법 이론파', ['마법이론파']),
    ('実用魔法派', '실용 마법파', ['실용마법파']),
    ('古典魔法派', '고전 마법파', ['고전마법파']),
]

TITLE_NAMES = {
    '森の民': '숲의 주민',
    '鎮魂の担い手': '진혼을 짊어진 자',
    '炎竜の加護': '화염룡의 가호',
    '見習い戦士': '견습 전사', '見習い魔術師': '견습 마법사', '見習いテイマー': '견습 조련사',
    'マッスル道場師範代': '근육 도장 사범대리',
    '悪の直感': '악의 직감', '神速の後継者': '신속의 계승자',
    'ファイアーマスター': '불의 달인', 'ウォーターマスター': '물의 달인',
    'ウインドマスター': '바람의 달인', 'アースマスター': '땅의 달인',
    'サンダーマスター': '번개의 달인', 'アイスマスター': '얼음의 달인',
    'ライトマスター': '빛의 달인', 'ダークマスター': '어둠의 달인',
}

# Exact Japanese names, reviewed across the entire 74-table memory. Contextual
# verbs (装備, 使用, 外す etc.) and runtime numeric qualifiers are not conflated.
EXACT_NAMES = {
    '精霊の泉': '정령의 샘', '廃棄神殿': '버려진 신전', '魔大陸': '마대륙',
    'ブルーベリーパイ': '블루베리 파이', '森の小屋': '숲속 오두막', '地下室': '지하실',
    '剣の鍛冶屋': '검 대장간', '槍の鍛冶屋': '창 대장간', '防具鍛冶屋': '방어구 대장간',
    '天才派の家': '천재학파의 집', '古代の広間': '고대의 홀', '古代文字': '고대 문자',
    '深紅のネックレス': '진홍빛 목걸이', '気力回復': '기력 회복', 'コスト': '비용',
    '習慣 効率+': '습관 효율+', 'オートサモン 効率+': '자동 소환 효율+',
    'オートレベルアップ 効率+': '자동 레벨업 효율+', 'オートレベルアップスロット': '자동 레벨업 슬롯',
    'リサーチドロップ率': '연구 드롭률', 'プログレスエフェクト': '진행 효과',
    'コンプリートエフェクト': '완료 효과', '装備自動化スロット': '장비 자동화 슬롯',
    'ノルンと話す 1/3': '노른과 대화하기 1/3', 'ノルンと話す 2/3': '노른과 대화하기 2/3',
    'ミスターグルメと話す 1/4': '미식가와 대화하기 1/4', 'ミスターグルメと話す 2/4': '미식가와 대화하기 2/4',
    'ミスターグルメと話す 3/4': '미식가와 대화하기 3/4', 'ミスターグルメと話す 4/4': '미식가와 대화하기 4/4',
    '次の守護者を解放する': '다음 수호자 해방하기', 'ムキムキの男': '근육질 남자',
}

EFFECTS = {
    'penetrate_p': '관통', 'guard_break_p': '가드 브레이크',
    'def_p': '견고', 'aoe_m': '전체 공격', 'drain_m': '드레인',
    'mdef_m': '가호', 'luck_f': '행운', 'collect_f': '수집',
    'attach_atk_f': '공격 부가', 'attach_def_f': '방어 부가',
    'maxhp_base': 'HP+', 'atk_base': 'PAtk+', 'def_base': 'PDef+',
    'matk_base': 'MAtk+', 'mdef_base': 'MDef+',
    'maintain_formation': '진형 유지', 'recover_formation': '진형 회복',
    **{'power_' + key: ko + '의 힘' for key, ko in zip(
        ['weapon', 'fire', 'water', 'wind', 'earth', 'thunder', 'ice', 'light', 'dark'],
        ['무기', *ELEMENTS.values()])},
}

CLASS_DESCRIPTIONS = {
    'fireMagicClassPrimary': '불 속성은 가장 강력한 공격 속성이지만, 자신이나 아군을 다치게 하지 않도록 주의해야 합니다.',
    'fireMagicClassIntermediate': '양, 밀도, 제어. 이 세 가지를 극한까지 익혔을 때 비로소 진정한 화염술사라 불릴 것입니다.',
    'fireMagicClassAdvanced': '진정한 여행자의 증거는 선택한 속성을 자유자재로 다루는 것입니다. 불을 다루어 적의 마법을 불태우십시오.',
    'waterMagicClassPrimary': '물 속성은 마법으로 치유하는 이들이 선호하지만, 대체로 공격력은 낮습니다.',
    'waterMagicClassIntermediate': '치유하는 이라도 자신을 지킬 방법은 알아야 합니다. 정밀한 제어를 익혀 날카로운 칼날을 만들고 적을 베어내십시오.',
    'waterMagicClassAdvanced': '많은 마물은 물을 기반으로 한 생명체입니다. 궁지에 몰린 물 마법사는 그 특성을 역이용하여 살아남습니다.',
    'windMagicClassPrimary': '숙련된 바람 마법사의 민첩함은 전사들의 동경을 받습니다.',
    'windMagicClassIntermediate': '자연에서 회오리바람은 날카로움보다 강력한 힘으로 알려져 있습니다. 바람 마법사도 같은 힘을 발휘할 수 있습니다.',
    'windMagicClassAdvanced': '바람 속성은 지원 역할로도 귀하게 여겨집니다. 아군을 민첩하게 하고 무기를 날카롭게 하는 힘은 어떤 모험가 파티에게나 매력적입니다.',
    'earthMagicClassPrimary': '무거운 돌을 빠르게 날리는 것은 단순하지만 얕볼 수 없습니다.',
    'earthMagicClassIntermediate': '산과 같은 압도적인 힘으로 적의 움직임을 멈출 수 있습니다.',
    'earthMagicClassAdvanced': '숙련된 땅 마법사는 강력한 방어자입니다. 대지를 솟구치게 하여 전장을 갈라놓고 지배합니다.',
}

HELP_EFFECT_TEXT = {
    'penetrate_p': '위력이 50% 증가합니다. 이 공격으로 적을 처치하면 초과 피해량의 5%를 다음 적에게 줍니다.',
    'guard_break_p': '공격할 때 적의 물리/마법 방어력을 50% 낮춥니다. 효과가 두 개 발동하면 75% 낮춥니다.',
    'def_p': '물리 방어력이 50% 증가합니다. 효과가 두 개 발동하면 125% 증가합니다.',
    'aoe_m': '위력이 50% 증가합니다. 공격할 때 다른 적들도 동시에 5%의 위력으로 공격합니다.',
    'drain_m': '적에게 준 피해량의 5%만큼 HP를 회복합니다. 효과가 두 개 발동하면 10%를 회복합니다.',
    'mdef_m': '마법 방어력이 50% 증가합니다. 효과가 두 개 발동하면 125% 증가합니다.',
    'luck_f': '이 공격으로 적을 처치하면 연구 드롭률이 5% 증가합니다. 효과가 두 개 발동하면 10% 증가합니다.',
    'collect_f': '이 공격으로 적을 처치하면 자원 드롭률이 5% 증가합니다. 효과가 두 개 발동하면 10% 증가합니다. 상자 등의 특별한 드롭은 이 능력의 영향을 받지 않습니다.',
    'attach_atk_f': '다음 아군의 물리 공격력과 마법 공격력을 50% 증가시킵니다. 효과가 두 개 발동하면 125% 증가합니다.',
    'attach_def_f': '다음 아군의 물리 방어력과 마법 방어력을 50% 증가시킵니다. 효과가 두 개 발동하면 125% 증가합니다.',
    'maintain_formation': '공격할 때 현재 진형의 지속 시간이 0.5초 증가합니다. 효과가 두 개 발동하면 1초 증가합니다.',
    'recover_formation': '공격할 때 모든 진형의 재사용 대기시간이 0.5초 감소합니다. 효과가 두 개 발동하면 1초 감소합니다.',
}
for key, stat in [('maxhp_base', 'HP'), ('atk_base', '물리 공격력'), ('def_base', '물리 방어력'), ('matk_base', '마법 공격력'), ('mdef_base', '마법 방어력')]:
    HELP_EFFECT_TEXT[key] = f'자신의 {stat}' + ('가' if stat == 'HP' else '이') + ' 10% 증가합니다. 효과가 두 개 발동하면 21% 증가합니다.'
for key, ko in zip(['weapon', 'fire', 'water', 'wind', 'earth', 'thunder', 'ice', 'light', 'dark'], ['무기', *ELEMENTS.values()]):
    percent = 10 if key in ['thunder', 'ice', 'light', 'dark'] else 5
    HELP_EFFECT_TEXT['power_' + key] = f'파티 내 {ko} 속성 수 x {percent}%의 위력 배율이 적용됩니다. 이 효과가 여러 개 발동하면 곱연산으로 적용됩니다.'


def repair(row):
    table, ident, field, ja, ko = [row[k] for k in ('table', 'id', 'field', 'ja', 'ko')]
    if table == 'backers' and field not in {'UpgradeName', 'UpgradeDescription'}:
        return ko
    for source, canonical, aliases in TERMS:
        if source in ja:
            for alias in aliases:
                ko = ko.replace(alias, canonical)
    if 'ノルン' in ja or (table == '[Translation]Upgrade_Action_Name' and ident == 'C6TalkEmblaB1'):
        ko = ko.replace('노르니가', '노른이').replace('노르니를', '노른을').replace('노르니는', '노른은').replace('노르니', '노른')
    if table == '[Translation]Upgrade_Action_Name' and ident in {'A9EventM6', 'A9EventM10', 'A9EventM11', 'A9EventR2'}:
        # Japanese uses 青年/彼 here; the same event's named character is ギリング.
        ko = ko.replace('기링', '길링')
    if table == '[Translation]Title_Name' and field == 'name':
        ko = TITLE_NAMES.get(ja, ko)
    if table == '[Translation]Upgrade_Action_Name' and field == 'description':
        if ja == '続いては、古典魔法派のエルイシア様、お願いします！':
            # GB3's next speaker is Franz even in Japanese. Preserve the JP/EN
            # contradiction as evidence; translate the selected Japanese source.
            ko = '이어서, 고전 마법파의 엘루이시아 님, 부탁드립니다!'
        if '氷の魔帝' in ja and ident == 'researcherBookB':
            ko = ko.replace("'대마법사'", "'얼음의 마제'")
    if field.lower().endswith(('name', 'title')) and table != 'backers':
        ko = EXACT_NAMES.get(ja, ko)
    # Adjust particles when a consonant-final alias becomes a vowel-final word.
    for wrong, right in [('보너스이', '보너스가'), ('보너스은', '보너스는'), ('보너스을', '보너스를'), ('보너스으로', '보너스로'), ('플레이트은', '플레이트는'), ('플레이트을', '플레이트를'), ('플레이트이 ', '플레이트가 ')]:
        ko = ko.replace(wrong, right)
    if ja in ELEMENTS and table in {'[Translation]Attribute_Name', '[Translation]Resource_Name'}:
        ko = ELEMENTS[ja]
    m = re.fullmatch(r'([火水風土])魔術の授業 - (初|中|上)級', ja)
    if m:
        ko = f'{ELEMENTS[m[1]]} 마법 수업 - ' + {'初': '초급', '中': '중급', '上': '상급'}[m[2]]
    m = re.fullmatch(r'([火水風土])魔術の先生', ja)
    if m:
        ko = ELEMENTS[m[1]] + ' 마법 교관'
    m = re.fullmatch(r'([火水風土雷氷光闇])魔力(上限拡張|回復効率|変換)', ja)
    if m:
        ko = ELEMENTS[m[1]] + ' 마력 ' + {'上限拡張': '상한 확장', '回復効率': '회복 효율', '変換': '변환'}[m[2]]
    m = re.fullmatch(r'([火水風土])の上級魔導書', ja)
    if m:
        ko = ELEMENTS[m[1]] + '의 상급 마도서'
    m = re.fullmatch(r'([火水風土])魔石(を作る)?', ja)
    if m:
        ko = ELEMENTS[m[1]] + ' 마석' + (' 만들기' if m[2] else '')
    m = re.fullmatch(r'([火水風土])・([火水風土])属性複合魔法の書 - (\d+)', ja)
    if m:
        ko = f'{ELEMENTS[m[1]]}·{ELEMENTS[m[2]]} 속성 복합 마법서 - {m[3]}'
    if table == '[Translation]Dungeon_DungeonName' and ident in CLASS_DESCRIPTIONS and field == 'description':
        ko = CLASS_DESCRIPTIONS[ident]
    if table == '[Translation]Additional_Effect_Name' and field == 'name':
        ko = EFFECTS.get(ident, ko)
        if ident.startswith(('formation_effect_', 'additional_effect_')):
            ko = ko.replace(' - ', '-')
    if table == '[Translation]Additional_Effect_Name' and field == 'description' and ident.startswith('power_'):
        # These cells have no Japanese; their names and the complete Japanese help
        # are the explicit source, rather than the synthetic English ROW context.
        ko = HELP_EFFECT_TEXT[ident]
    if table == 'UniqueEquipmentNameList':
        ko = {'火のドレス': '불의 드레스', '火の魔法のレギンス': '불 마법의 레깅스', '雷の剣': '번개의 검'}.get(ja, ko)
    if table == 'YC_HelpSection':
        if ident == 'type_skill' and field == 'Title':
            ko = '속성 상성'
        if ident == 'additional_effect' and field == 'Explanation':
            # Keep every original TMP/sprite tag verbatim, translate the Japanese
            # paragraphs including the omitted stacking explanations.
            parts = []
            pattern = r'(<size=19><sprite="AdditionalEffects" name="([^"]+)"></size>)'
            groups = {'penetrate_p': '[물리 진형]', 'aoe_m': '[마법 진형]', 'luck_f': '[우애 진형]', 'maxhp_base': '[기타]'}
            for m in re.finditer(pattern, ja):
                key = m[2]
                if key in groups:
                    parts.append(('\n' if parts else '') + groups[key])
                parts.append(m[1] + ' ' + EFFECTS[key] + ' ...\n' + HELP_EFFECT_TEXT[key])
            ko = '\n'.join(parts)
        if ident == 'wrath_additional_effect' and field == 'Explanation':
            ko = ko.replace('공격 부착', '공격 부가').replace('광역', '전체 공격').replace(' = 8.8', ' ≒ 8.8')
    if table == '[Translation]Resource_Name' and field == 'description':
        ko = {
            'fire': '마법으로 소환된 불입니다.', 'earth': '마법으로 소환된 땅입니다.',
            'manure': '땅의 마력이 깃든 똥으로 만든 비료. 식물이 건강하게 자라도록 돕는다.',
        }.get(ident, ko)
    if table == '[Translation]Equipment_Name' and ident == 'magmaRod' and field == 'description':
        ko = '안에 끓어오르는 마그마를 품은 로드. 불과 땅의 마력을 강화할 수 있다.'
    if table == '[Translation]Upgrade_Action_Name' and field == 'description':
        ko = {
            'A1EventG3A': '엄마가 땅 마법이 작물 키우는 데 도움이 된다고 했어! 하지만 난 땅 속성에 적성이 없는 것 같아...',
            'A2EventF1': '행상인이 이제야 도착해서 재료 준비가 좀 늦어지고 있어. 미안하지만 지금은 바빠! 아니면... 네가 도와주려는 거야? (일과 > 에너지에서 "불 마력 상한 확장"의 레벨을 올려야 할 것이다.)',
            'talkArmorsmithA6': '자네는 여행자인가? 보기 드문 손님이군. 그나저나 바람 마법을 쓸 수 있다니 좋겠어. 우린 불 마법 말고는 전혀 쓸 줄 몰라서 말이지.',
        }.get(ident, ko)
    if table == '[Translation]Sentence_All' and ident == 'SacredRitualAnnounce' and ja == '聖なる儀式を行いました。':
        ko = '신성한 의식을 거행했습니다.'
    ko = refine(row, ko)
    for approved in APPROVED_MEANINGS:
        if table in approved['tables'] and field == approved['field'] and ja == approved['ja']:
            return approved['ko']
    return ko


def main():
    rows = read_memory()
    repairs = []
    conflicts = defaultdict(set)
    for row in rows:
        ko = repair(row)
        if ko != row['ko']:
            repairs.append({**row, 'ko_before': row['ko'], 'ko': ko, 'reason': '일본어 원문·도움말 용어 직접 대조'})
        if row['ja'] and len(row['ja']) < 50 and row['field'].lower().endswith(('name', 'title')):
            conflicts[row['ja']].add(ko)
    with (TRANSLATION / 'japanese_help_term_repairs.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['table', 'id', 'field', 'en', 'ja', 'ko_before', 'ko', 'reason'])
        writer.writeheader(); writer.writerows(repairs)
    confirmed_names = {'グリムヒルト', 'エルイシア', 'イルザ', 'イオナ', 'ギリング'}
    glossary = [{'ja': j, 'ko': k, 'aliases': '|'.join(a), 'basis': '사용자 확정 캐릭터명 (2026-12-11)' if j in confirmed_names else '일본어 원문·도움말'} for j, k, a in TERMS]
    glossary += [{'ja': j, 'ko': k, 'aliases': '', 'basis': 'YC_HelpSection/type_skill'} for j, k in ELEMENTS.items()]
    glossary += [{'ja': j, 'ko': k, 'aliases': '', 'basis': '일본어 명칭 전수 충돌 대조'} for j, k in EXACT_NAMES.items()]
    glossary += [{'ja': j, 'ko': k, 'aliases': '', 'basis': '일본어 칭호 원문 직접 대조'} for j, k in TITLE_NAMES.items()]
    for row in rows:
        if row['table'] == '[Translation]Additional_Effect_Name' and row['field'] == 'name' and row['id'] in EFFECTS:
            glossary.append({'ja': row['ja'], 'ko': EFFECTS[row['id']], 'aliases': '', 'basis': '일본어 추가 효과명·도움말'})
    glossary += glossary_rows()
    glossary += [
        {'ja': '熟成した果汁', 'ko': '숙성된 과즙', 'aliases': '숙성된 수액|잘 익은 과일즙', 'basis': '사용자 승인 의미 교정 (2026-12-11)'},
        {'ja': '一度にレベルアップできる量', 'ko': '한 번에 올릴 수 있는 양', 'aliases': '', 'basis': '사용자 승인: 일본어의 자동 레벨업 1회 처리량 표현'},
        {'ja': '解放者', 'ko': '해방자', 'aliases': '', 'basis': '단체 설정은 유지하되 자칭 대사에 소속 정보를 임의로 추가하지 않음'},
    ]
    with (TRANSLATION / 'japanese_help_glossary.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ja', 'ko', 'aliases', 'basis'])
        writer.writeheader(); writer.writerows(glossary)
    report = {
        'source_language': 'ja', 'tables_scanned': len({r['table'] for r in rows}),
        'fields_scanned': len(rows), 'repairs': len(repairs),
        'repairs_by_table': dict(Counter(r['table'] for r in repairs)),
        'scope': '모든 내장 번역 필드의 용어 검색 및 일본어 명칭 충돌 검사. 수정 셀은 일본어 직접 대조. 전체 대사의 문장별 재번역 완료를 뜻하지 않음.',
        'remaining_same_ja_variants': {j: sorted(ks) for j, ks in conflicts.items() if len(ks) > 1},
    }
    (TRANSLATION / 'japanese_help_term_audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Scanned {report['tables_scanned']} tables / {len(rows)} fields; exact-source repairs {len(repairs)}")


if __name__ == '__main__':
    main()
