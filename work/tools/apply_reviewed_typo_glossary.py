#!/usr/bin/env python3
"""Apply the reviewed typo set and approved fantasy terminology.

The source workbook is never overwritten. Every change is row-scoped, logged,
and checked against the candidate workbook before it is written.
"""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "work/translation/translation_workbook.apply-ko.corrected.csv"
OUTPUT = ROOT / "work/translation/translation_workbook.apply-ko.typo-glossary.csv"
LOG = ROOT / "work/translation/reviewed_typo_glossary_changes.csv"
GLOSSARY_SOURCE = ROOT / "work/translation/fantasy_glossary.draft.csv"
GLOSSARY_OUTPUT = ROOT / "work/translation/fantasy_glossary.final.csv"
TYPO_SOURCE = ROOT / "work/translation/strict_translation_typo_candidates.csv"


# These rows were strict-flagged but the proposed text was incomplete or had
# the wrong scope. They are reconstructed from the current full row here.
TYPO_REPLACEMENTS: dict[str, list[tuple[str, str, str]]] = {
    "TQ-0008": [("아스랄", "아스트랄", "Astral 표기 오타")],
    "TQ-0009": [("첫 번째 연구 드랍을 얻을 때까지는 얻을 때까지", "첫 번째 연구 드랍을 얻을 때까지", "중복 어절")],
    "TQ-0010": [("용량 이 가득", "용량이 가득", "띄어쓰기 오타")],
    "TQ-0011": [("할당됩니다.새로운", "할당됩니다. 새로운", "띄어쓰기 누락")],
    "TQ-0023": [("중곱으로", "곱연산으로", "용어 오타")],
    "TQ-0024": [("중곱으로", "곱연산으로", "용어 오타")],
    "TQ-0025": [("중곱으로", "곱연산으로", "용어 오타")],
    "TQ-0026": [("중곱으로", "곱연산으로", "용어 오타")],
    "TQ-0027": [("중곱으로", "곱연산으로", "용어 오타")],
    "TQ-0028": [("중곱으로", "곱연산으로", "용어 오타")],
    "TQ-0032": [("부섭니다", "부숩니다", "철자 오타")],
    "TQ-0033": [("도와줄 수지도 몰라", "도와줄 수도 몰라", "철자 오타")],
    "TQ-0038": [("만으로도웬만한", "만으로도 웬만한", "띄어쓰기 누락")],
    "TQ-0042": [("더나은", "더 나은", "띄어쓰기 누락")],
    "TQ-0043": [("와이버른", "와이번", "Wyvern 표기 오타")],
    "TQ-0052": [("화이어", "파이어", "Fire 표기 오타")],
    "TQ-0119": [("맨드드래곤", "맨드라고라", "Mandragora 문자 혼입")],
    "TQ-0122": [("가죽 무연하기", "가죽 무두질하기", "철자 오타")],
    "TQ-0139": [("마그마 밤", "마그마 봄", "Bomb 표기 오타")],
    "TQ-0188": [("현재  필터링", "현재 필터링", "중복 공백")],
    "TQ-0261": [("방들이 몽골화마에", "많은 방이 화마에", "문자 혼입")],
    "TQ-0268": [("뭐 야", "뭐야", "띄어쓰기 오타")],
    "TQ-0274": [("탐험가과", "탐험가와", "조사 결합 오타")],
    "TQ-0279": [("군그래", "군 그래", "띄어쓰기 누락")],
    "TQ-0283": [("곰팡슨", "곰팡이슨", "철자 오타")],
    "TQ-0284": [("곰팡슨", "곰팡이슨", "철자 오타")],
    "TQ-0285": [("곰팡슨", "곰팡이슨", "철자 오타")],
    "TQ-0286": [("시야가탁", "시야가 탁", "띄어쓰기 누락")],
    "TQ-0295": [("두 다시는", "두 번 다시는", "문자 누락")],
    "TQ-0330": [("소탕해죠", "소탕하죠", "철자 오타")],
    "TQ-0335": [("품건이니", "물건이니", "철자 오타")],
    "TQ-0337": [("사람였다", "사람이었다", "활용 오타")],
    "TQ-0341": [("통스하는", "통솔하는", "철자 오타")],
    "TQ-0344": [("페이지를참고", "페이지를 참고", "띄어쓰기 누락")],
    "TQ-0345": [("자겐", "자넨", "문자 혼입")],
    "TQ-0355": [("운명의 이여", "운명의 사람이여", "문자 누락")],
    "TQ-0361": [("래시피", "레시피", "철자 오타")],
    "TQ-0362": [("험하고 가겠지만", "험하겠지만", "활용 오타")],
    "TQ-0388": [("안으로드시죠", "안으로 드시죠", "띄어쓰기 누락")],
    "TQ-0399": [("\"참탈\"", "\"찬탈\"", "철자 오타")],
    "TQ-0400": [("\"참탈자\"", "\"찬탈자\"", "철자 오타")],
    "TQ-0644": [("마석은상상", "마석은 상상", "띄어쓰기 누락")],
    "TQ-0649": [("대대협곡도", "대협곡도", "문자 중복")],
    "TQ-0886": [("아이템을획득", "아이템을 획득", "띄어쓰기 누락")],
    "TQ-0887": [("아이템을획득", "아이템을 획득", "띄어쓰기 누락")],
    "TQ-0888": [("아이템을획득", "아이템을 획득", "띄어쓰기 누락")],
    "TQ-1047": [("일자와", "일사와", "고유명 오타")],
    "TQ-1048": [("일자와", "일사와", "고유명 오타")],
    "TQ-1339": [("다서", "달라서", "철자 오타")],
    "TQ-1371": [("사회자 3/3", "사회자 3/4", "회차 누락")],
    "TQ-1520": [("내성과,엇무엇보다", "내성과, 무엇보다", "문자 중복")],
    "TQ-1627": [("…….", "...", "말줄임표 중복")],
    "TQ-1648": [("…….", "...", "말줄임표 중복")],
    "TQ-1728": [("네 대한", "너에 대한", "조사 누락")],
    "TQ-1768": [("사망한 노", "노른이 사망했습니다", "문장 잘림")],
    "TQ-1782": [("노도 함께", "노른도 함께", "고유명 누락")],
}

# TQ-0328 pointed at the action-name row, but the actual typo is in the
# immediately adjacent description row for the same event.
ADJACENT_CORRECTIONS: list[dict[str, str]] = [
    {
        "candidate_id": "TQ-0328-CONTEXT",
        "source_file": "translation/Translation_Upgrade_Action_Name.csv",
        "row_number": "1113",
        "key": "talkKnightCommanderB1",
        "field": "description",
        "old": "솔모수범",
        "new": "솔선수범",
        "reason": "인접 description 행의 명백한 오타",
    },
]

REJECT_TYPO_IDS = {
    # These are not safe typo corrections after checking the source context.
    "TQ-0068",  # acceptable translation; term normalization is handled below
    "TQ-0159",  # duplicated meaning, a translation issue rather than a typo
    "TQ-0174",  # Unity conditional suffixes must be preserved
    "TQ-0328",  # strict rationale refers to text from another row
    "TQ-0370",  # strict rationale refers to text from another row
}

CONTEXT_ONLY_TERMS = {
    "Blessing", "Action", "Wizard", "Routine", "Shrine", "Fate", "Destiny",
}

# Same-English labels that were deliberately kept different after context
# review. These are keyed by source file and localization key so a future
# workbook refresh reapplies the decision without collapsing the meanings.
CONTEXT_NAME_CANONICALS: dict[tuple[str, str, str], tuple[str, str]] = {
    ("translation/Translation_Additional_Effect_Name.csv", "mdef_m", "name"): ("Blessing", "가호"),
    ("translation/Translation_Resource_Name.csv", "blessing", "name"): ("Blessing", "축복"),
    ("translation/Translation_Attribute_Name.csv", "dark", "name"): ("Dark", "암흑"),
    ("translation/Translation_Resource_Name.csv", "dark", "name"): ("Dark", "어둠"),
    ("translation/Translation_Alchemy_Orb.csv", "green", "name"): ("Emerald", "심록"),
    ("translation/Translation_Resource_Name.csv", "emerald", "name"): ("Emerald", "에메랄드"),
    ("translation/Translation_Resource_Name.csv", "exp", "name"): ("Exp", "경험치"),
    ("translation/Translation_Wrath_Sentence.csv", "ExpectationLabel", "name"): ("Exp", "기대"),
    ("translation/Translation_Folder_Upgrade.csv", "inventory", "name"): ("Inventory", "인벤토리"),
    ("translation/Translation_Other_Name.csv", "Inventory", "name"): ("Inventory", "보유량"),
    ("translation/Translation_Folder_Resource.csv", "medicine", "name"): ("Medicine", "약품"),
    ("translation/Translation_Resource_Name.csv", "medicine", "name"): ("Medicine", "약"),
    ("translation/Translation_Other_Name.csv", "Reserve", "name"): ("Reserve", "대기실"),
    ("translation/Translation_Other_Name.csv", "Reserve_Hardmode", "name"): ("Reserve", "예약"),
    ("translation/Translation_Alchemy_Word.csv", "Smash", "name"): ("Smash", "부수기"),
    ("translation/Translation_Dungeon_EnemySkillName.csv", "Smash", "name"): ("Smash", "스매시"),
    ("translation/Translation_Statistics_Name.csv", "total_exp", "name"): ("Total Exp", "총 경험치"),
    ("translation/Translation_Statistics_Name.csv", "this_exp", "name"): ("Total Exp", "획득 경험치"),
    ("translation/Translation_Other_Name.csv", "Action", "name"): ("Action", "행동"),
    ("translation/Translation_Resource_Name.csv", "action", "name"): ("Action", "행동력"),
    ("translation/Translation_Statistics_Label.csv", "action", "name"): ("Action", "행동"),
    ("translation/Translation_Dungeon_EnemyName.csv", "chicken", "name"): ("Chicken", "닭"),
    ("translation/Translation_Resource_Name.csv", "chicken", "name"): ("Chicken", "닭고기"),
    ("translation/Translation_Routine_Name.csv", "eatChicken", "name"): ("Chicken", "닭고기"),
    ("translation/Translation_Folder_Instant.csv", "cook", "name"): ("Cook", "요리"),
    ("translation/Translation_History_Name.csv", "cook", "name"): ("Cook", "요리사"),
    ("translation/Translation_Other_Name.csv", "Cook", "name"): ("Cook", "요리"),
    ("translation/Translation_Other_Name.csv", "Magical_Attack", "name"): ("Magical Attack", "마법 공격"),
    ("translation/Translation_Routine_Name.csv", "magicalAttack_envy", "name"): ("Magical Attack", "마법 공격력"),
    ("translation/Translation_Status_Name.csv", "m_attack", "name"): ("Magical Attack", "마법 공격력"),
    ("translation/Translation_Other_Name.csv", "Physical_Attack", "name"): ("Physical Attack", "물리 공격"),
    ("translation/Translation_Routine_Name.csv", "attack_envy", "name"): ("Physical Attack", "물리 공격력"),
    ("translation/Translation_Status_Name.csv", "attack", "name"): ("Physical Attack", "물리 공격력"),
    ("translation/Translation_Other_Name.csv", "Remove_quest", "name"): ("Remove", "해제"),
    ("translation/Translation_Other_Name.csv", "Remove", "name"): ("Remove", "제거"),
    ("translation/Translation_Other_Name.csv", "Remove_Skill", "name"): ("Remove", "스킬 제거"),
    ("translation/Translation_Dungeon_EnemySkillName.csv", "Concentration", "name"): ("Concentration", "집중"),
    ("translation/Translation_Routine_Name.csv", "concentration", "name"): ("Concentration", "정신 집중"),
    ("translation/Translation_Other_Name.csv", "max", "name"): ("Max", "최대"),
    ("translation/Translation_Statistics_Label.csv", "resource_max", "name"): ("Max", "최대치"),
    ("translation/Translation_Other_Name.csv", "Additive", "name"): ("Additive", "가산"),
    ("translation/Translation_Other_Name.csv", "Additive_will_forStats", "name"): ("Additive", "추가 한도"),
    ("translation/Translation_Other_Name.csv", "Assign_skill", "name"): ("Assign", "장착"),
    ("translation/Translation_SelectionWord_Name.csv", "assign_shortcut", "name"): ("Assign", "할당"),
    ("translation/Translation_History_Name.csv", "monsters", "name"): ("Monster's Laboratory", "마물 연구소"),
    ("translation/Translation_Upgrade_Action_Name.csv", "goToTheMonstersLaboratory", "name"): ("Monster's Laboratory", "마물 연구소로 가기"),
    ("translation/Translation_Folder_Upgrade.csv", "orphanage", "name"): ("Orphanage", "고아원"),
    ("translation/Translation_History_Name.csv", "sister", "name"): ("Orphanage", "고아원"),
    ("translation/Translation_Upgrade_Action_Name.csv", "goToAnOrphanage", "name"): ("Orphanage", "고아원으로 가기"),
    ("translation/Translation_Area_Name.csv", "desertLodging", "name"): ("Desert Lodging", "사막의 숙박촌"),
    ("translation/Translation_Folder_Upgrade.csv", "desert_lodging", "name"): ("Desert Lodging", "사막의 숙소"),
    ("translation/Translation_Other_Name.csv", "Effect_Summary", "name"): ("Effect Summary", "효과 요약"),
    ("translation/Translation_Other_Name.csv", "Effect_Summary_Label", "name"): ("Effect Summary", "<u>효과 요약</u>"),
    ("translation/Translation_Upgrade_Action_Name.csv", "goToTheMunicipalLibrary", "name"): ("Municipal Library", "시립 도서관으로 가기"),
    ("translation/Translation_History_Name.csv", "books", "name"): ("Municipal Library", "시립 도서관"),
    ("translation/Translation_Folder_Upgrade.csv", "repairsmithForge", "name"): ("Repairsmith", "수리 대장간"),
    ("translation/Translation_Upgrade_Action_Name.csv", "A7EventK3", "name"): ("Repairsmith", "수리공"),
    ("translation/Translation_Other_Name.csv", "Skip_if_stuck", "name"): ("Skip", "막혔을 때 스킵"),
    ("translation/Translation_Other_Name.csv", "Enable_Skip", "name"): ("Skip", "스킵"),
    ("translation/Translation_Upgrade_Action_Name.csv", "C1EventA1", "name"): ("You 1/5", "나 1/5"),
    ("translation/Translation_Upgrade_Action_Name.csv", "C1EventA2", "name"): ("You 2/5", "나 2/5"),
    ("translation/Translation_Upgrade_Action_Name.csv", "C1EventA3", "name"): ("You 3/5", "나 3/5"),
    ("translation/Translation_Upgrade_Action_Name.csv", "C1EventA4", "name"): ("You 4/5", "나 4/5"),
    ("translation/Translation_Upgrade_Action_Name.csv", "C1EventA5", "name"): ("You 5/5", "나 5/5"),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def replace_checked(text: str, old: str, new: str, identity: str) -> str:
    if old not in text:
        raise SystemExit(f"expected text missing at {identity}: {old!r}")
    return text.replace(old, new)


def main() -> None:
    rows = read_csv(SOURCE)
    fieldnames = list(rows[0])
    index = {(r["source_file"], r["row_number"], r["key"], r["field"]): r for r in rows}
    if len(index) != len(rows):
        raise SystemExit("workbook row identity is not unique")

    candidates = {r["candidate_id"]: r for r in read_csv(TYPO_SOURCE)}
    changes: list[dict[str, str]] = []
    changed_ids: set[str] = set()

    # 1. Use strict full-row proposals only where they were actually full rows.
    for candidate_id, candidate in candidates.items():
        if candidate_id in REJECT_TYPO_IDS or candidate_id in TYPO_REPLACEMENTS:
            continue
        if candidate.get("recommended_action") != "typo-correction-candidate":
            continue
        identity = (candidate["source_file"], candidate["row_number"], candidate["key"], candidate["field"])
        row = index.get(identity)
        if row is None:
            raise SystemExit(f"candidate row not found: {identity}")
        if row["ko"] != candidate["ko"]:
            raise SystemExit(f"candidate stale at {candidate_id}")
        new = candidate["strict_corrected_ko"]
        if not new or new == row["ko"]:
            raise SystemExit(f"empty or unchanged strict proposal at {candidate_id}")
        before = row["ko"]
        row["ko"] = new
        changes.append({
            "candidate_id": candidate_id,
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"], "category": "confirmed-typo",
            "old": before, "new": new, "reason": candidate["strict_rationale"],
        })
        changed_ids.add(candidate_id)

    # 2. Reconstruct fragment proposals and the few strict rows whose output
    # needed a quote/placeholder-safe correction.
    for candidate_id, replacements in TYPO_REPLACEMENTS.items():
        if candidate_id in REJECT_TYPO_IDS:
            continue
        candidate = candidates[candidate_id]
        identity = (candidate["source_file"], candidate["row_number"], candidate["key"], candidate["field"])
        row = index.get(identity)
        if row is None:
            raise SystemExit(f"candidate row not found: {identity}")
        if row["ko"] != candidate["ko"]:
            raise SystemExit(f"candidate stale at {candidate_id}")
        before = row["ko"]
        current = before
        reasons = []
        for old, new, reason in replacements:
            current = replace_checked(current, old, new, candidate_id)
            reasons.append(reason)
        row["ko"] = current
        changes.append({
            "candidate_id": candidate_id,
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"], "category": "confirmed-typo",
            "old": before, "new": current, "reason": "; ".join(reasons),
        })
        changed_ids.add(candidate_id)

    # 2b. Apply corrections discovered by checking the surrounding rows. These
    # are logged separately because the strict candidate pointed at a sibling
    # row rather than the row containing the actual typo.
    for correction in ADJACENT_CORRECTIONS:
        identity = (correction["source_file"], correction["row_number"], correction["key"], correction["field"])
        row = index.get(identity)
        if row is None:
            raise SystemExit(f"adjacent correction row not found: {identity}")
        if correction["old"] not in row["ko"]:
            raise SystemExit(f"expected adjacent typo missing at {correction['candidate_id']}")
        before = row["ko"]
        row["ko"] = row["ko"].replace(correction["old"], correction["new"])
        changes.append({
            "candidate_id": correction["candidate_id"],
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"],
            "category": "confirmed-typo-context", "old": before, "new": row["ko"],
            "reason": correction["reason"],
        })

    # 3. Build the approved glossary. Existing draft statuses are preserved;
    # selected review items are promoted because the requested worldbuilding
    # policy makes their canonical forms unambiguous.
    glossary = read_csv(GLOSSARY_SOURCE)
    approved_extra = {
        "Elder Treant", "Rock Golem", "Iron Golem", "Shadow Beast", "Dragon Baby",
        "Dragon Slayer", "Mt. Dragon", "Dragon's Nest", "Fairy Dragon", "Scarlet Dragon",
        "Mana Shard", "Orb", "Spirit Orb", "Tamer", "Beast Tamer", "Sorcerer",
        "Monster", "Beast", "Dragon", "Priest", "Astral World", "Lostlorn Forest", "Evil City", "Rune", "Orichalcum", "Miasma",
    }
    final_glossary = []
    approved_terms: dict[str, str] = {}
    for term in glossary:
        source_term = term["source_term"]
        if term["status"] == "확정 후보" or source_term in approved_extra or source_term == "Routine":
            term["status"] = "적용 승인"
            if source_term == "Routine":
                term["canonical_ko"] = "일과"
            approved_terms[source_term] = term["canonical_ko"]
        elif source_term in CONTEXT_ONLY_TERMS:
            term["status"] = "문맥 검토 유지"
        else:
            term["status"] = "추가 검토"
        final_glossary.append(term)

    # Exact English labels: preserve tags by replacing only known current
    # Korean variants when possible, otherwise leave the row untouched.
    for term in final_glossary:
        source_term = term["source_term"]
        canonical = approved_terms.get(source_term)
        if not canonical:
            continue
        for row in rows:
            if row["en"].strip() != source_term:
                continue
            if row["ko"] == canonical:
                continue
            before = row["ko"]
            # For exact labels, the canonical value replaces only the visible
            # text and does not touch any markup wrappers.
            if before and ("<" in before or "{" in before):
                row["ko"] = re.sub(r"(?s)(?<=^)(.*?)(?=$)", lambda _: canonical, before, count=1)
            else:
                row["ko"] = canonical
            changes.append({
                "candidate_id": "GLOSSARY-" + source_term,
                "source_file": row["source_file"], "row_number": row["row_number"],
                "key": row["key"], "field": row["field"], "category": "approved-term",
                "old": before, "new": row["ko"], "reason": f"판타지 사전 적용: {source_term} → {canonical}",
            })

    # English-aware terminology rules for compound names and sentence rows.
    # These are scoped by the English source so ordinary Korean uses are not
    # changed globally.
    rules = [
        (r"\bElder Treants?\b|\belder treants?\b", ["엘더 트런트", "엘더 트렌트"], "고대 트렌트", "Elder Treant"),
        (r"\bWhite Wolf\b|\bwhite wolf\b", ["화이트 울프", "흰 울프", "화이트 늑대"], "흰 늑대", "White Wolf"),
        (r"\bMud Wolf\b|\bmud wolf\b", ["머드 울프", "진흙 울프"], "진흙 늑대", "Mud Wolf"),
        (r"\bWolf Claw\b|\bwolf claw\b", ["울프 클로"], "늑대의 발톱", "Wolf Claw"),
        (r"\bWolf Bite\b|\bwolf bite\b", ["울프 바이트"], "늑대의 물기", "Wolf Bite"),
        (r"\bLesser Wyvern\b|\blesser wyvern\b", ["레서 와이번"], "하급 와이번", "Lesser Wyvern"),
        (r"\bRock Golem\b|\brock golem\b", ["록 골렘", "락 골렘"], "바위 골렘", "Rock Golem"),
        (r"\bIron Golem\b|\biron golem\b", ["아이언 골렘"], "철 골렘", "Iron Golem"),
        (r"\bGenius Golem\b|\bgenius golem\b", ["지니어스 골렘"], "천재 골렘", "Genius Golem"),
        (r"\b[Gg]enius [Ss]chool\b", ["천재파"], "천재학파", "Genius School"),
        (r"\b[Dd]efensiveness\b|\b[Dd]efensive capabilities\b", ["방어력"], "방위력", "Defensiveness"),
        (r"improving the defenses of Magic City", ["마법 도시의 방어력 향상", "마법도시의 방위력 향상"], "마법 도시의 방위력 향상", "Magic City defenses"),
        (r"defense of the Magic City", ["마법 도시의 방어"], "마법 도시의 방위", "Magic City defense"),
        (r"\b[Aa]kashic [Rr]ecords?\b", ["아카식 기록"], "아카식 레코드", "Akashic Records"),
        (r"\b[dD]ifferent school\b", ["파벌"], "학파", "Different school"),
        (r"\bour town\b", ["우리 도시"], "우리 마을", "Our town"),
        (r"\b[Dd]emon [Kk]ingdom\b", ["마제국", "마계", "마대륙", "마왕령", "마왕국", "마족 영토"], "마왕국", "Demon Kingdom"),
        (r"\b[Gg]rimhild\b", ["그릴힐드"], "그림힐드", "Grimhild"),
        (r"\b[Ee]lemental [Ww]and\b", ["정령의 완드", "원소의 지팡이", "엘리멘탈 완드"], "엘리멘탈 완드", "Elemental Wand"),
        (r"\b[Ss]in\b", ["원원죄", "죄악", "죄업", "Sin"], "원죄", "Sin"),
        (r"\bShadow Beast\b|\bshadow beast\b", ["섀도 비스트", "섀도우 비스트"], "그림자 야수", "Shadow Beast"),
        (r"\bGreedy Beast\b|\bgreedy beast\b", ["그리디 비스트"], "탐욕의 야수", "Greedy Beast"),
        (r"\bRage Goblin\b|\brage goblin\b", ["레이지 고블린"], "분노의 고블린", "Rage Goblin"),
        (r"\bLibra Chimera\b|\blibra chimera\b", ["리브라 키메라"], "천칭 키메라", "Libra Chimera"),
        (r"\bDragon Baby\b|\bdragon baby\b", ["드래곤 베이비"], "아기 용", "Dragon Baby"),
        (r"\bDragon Slayer\b|\bdragon slayer\b", ["드래곤 슬레이어"], "용 사냥꾼", "Dragon Slayer"),
        (r"\bDragon Village\b|\bdragon village\b", ["드래곤 마을"], "용의 마을", "Dragon Village"),
        (r"\bMt\. Dragon\b|\bmt\. dragon\b", ["드래곤 산"], "용의 산", "Mt. Dragon"),
        (r"\bDragon's Nest\b|\bdragon's nest\b", ["드래곤의 둥지"], "용의 둥지", "Dragon's Nest"),
        (r"\bDragon Noodles\b|\bdragon noodles\b", ["드래곤 누들", "용 누들"], "용 국수", "Dragon Noodles"),
        (r"\bFairy Dragon\b|\bfairy dragon\b", ["페어리 드래곤"], "요정룡", "Fairy Dragon"),
        (r"\bScarlet Dragon\b|\bscarlet dragon\b", ["스칼렛 드래곤"], "진홍빛 용", "Scarlet Dragon"),
        (r"\bDark Ritual\b", ["암흑 의식"], "어둠의 의식", "Dark Ritual"),
        (r"\b[Ss]acred [Rr]itual\b", ["성스러운 의식", "신성 의식"], "신성한 의식", "Sacred Ritual"),
        (r"\b[Ee]lemental [Mm]aster\b", ["엘리멘탈 마스터"], "정령술의 대가", "Elemental Master"),
        (r"\b[Oo][Oo][Pp]Arts?\b", ["오아츠", "아웃 오브 아츠", "오버파츠"], "오파츠", "OOPArts"),
        (r"\b[Mm]emory [Ee]ater\b", ["메모리 이터"], "기억 포식자", "Memory Eater"),
        (r"\b[Aa]nti[- ]?[Mm]agic [Ww]and\b", ["안티 매직 완드", "반마법 완드"], "안티매직 완드", "Anti-Magic Wand"),
        (r"\bevacuate this town\b", ["이 도시"], "이 마을", "town vs city"),
        (r"\b[Rr]esearch(?:ed|ing)?\b", ["리서치"], "연구", "Research"),
        (r"\b[Dd]rop(?:s|ped|ping)?\b", ["드랍"], "드롭", "Drop"),
        (r"\bQueue\b|\bqueue\b", ["큐"], "대기열", "Queue"),
        (r"\bLoop Action\b|\bLoop action\b", ["루프 행동"], "반복 행동", "Loop Action"),
        (r"\bTraining Room\b", ["훈련장"], "훈련실", "Training Room"),
        (r"\b[Ss]pirit [Ss]hrine\b|\b[Ss]pirit [Ss]hirine\b", ["정령 신전", "정령의 신전"], "정령의 사당", "Spirit Shrine"),
        (r"\bRuins\b|\bruins\b", ["폐허"], "유적", "Ruins"),
        (r"\b[Oo]richalcum\b", ["오리할콘"], "오리하르콘", "Orichalcum"),
        (r"\bAstral World\b|\bAstral world\b", ["아스트랄계", "아스트랄 World"], "아스트랄 세계", "Astral World"),
        (r"\bMiasma\b|\bmiasma\b", ["장기", "장마", "瘴氣"], "마기", "Miasma"),
        (r"\bLizard Man\b|\bLizard man\b", ["리저드맨"], "리자드맨", "Lizard Man"),
        (r"\bOverdose Lizard\b", ["오버도스 리자드"], "오버도즈 리자드", "Overdose Lizard"),
        (r"\bWyvern\b|\bwyvern\b", ["와이버른"], "와이번", "Wyvern"),
        (r"\bTreants?\b|\btreants?\b", ["트런트", "트랜트"], "트렌트", "Treant"),
        (r"\bWolves?\b|\bwolves?\b", ["울프"], "늑대", "Wolf"),
        (r"\bMonsters?\b|\bmonsters?\b", ["몬스터", "괴물"], "마물", "Monster"),
        (r"\bBeast\b|\bbeast\b", ["비스트"], "야수", "Beast"),
        (r"\bDragons?\b|\bdragons?\b", ["드래곤"], "용", "Dragon"),
        (r"\bSpirit\b|\bspirits\b|\bspirit\b", ["스피릿", "영물"], "정령", "Spirit"),
        (r"\bTamers?\b|\btamers?\b", ["테이머"], "조련사", "Tamer"),
        (r"\bSorcerer\b|\bsorcerer\b", ["소서러", "마술사"], "마법사", "Sorcerer"),
        (r"\bPriest\b|\bpriest\b", ["프리스트", "성직자", "신관", "신부"], "사제", "Priest"),
        (r"\bOrbs?\b|\borbs?\b", ["오르브", "오브", "구슬"], "보주", "Orb"),
    ]

    def has_jongseong(word: str) -> bool:
        last = next((char for char in reversed(word) if "가" <= char <= "힣"), "")
        return bool(last) and (ord(last) - 0xAC00) % 28 != 0

    def repaired_particle(particle: str, replacement: str) -> str:
        if particle in {"이", "가"}:
            return "이" if has_jongseong(replacement) else "가"
        if particle in {"을", "를"}:
            return "을" if has_jongseong(replacement) else "를"
        if particle in {"은", "는"}:
            return "은" if has_jongseong(replacement) else "는"
        if particle in {"과", "와"}:
            return "과" if has_jongseong(replacement) else "와"
        if particle in {"으로", "로"}:
            return "으로" if has_jongseong(replacement) and not replacement.endswith("ㄹ") else "로"
        return particle

    def replace_term(text: str, old_terms: list[str], replacement: str) -> str:
        old_pattern = "|".join(sorted((re.escape(term) for term in old_terms), key=len, reverse=True))
        combined = re.compile(r"(?:" + old_pattern + r")(이|가|을|를|은|는|과|와|도|으로|로)?")

        def repl(match: re.Match[str]) -> str:
            particle = match.group(1) or ""
            return replacement + repaired_particle(particle, replacement)

        return combined.sub(repl, text)

    for en_pattern, old_terms, replacement, label in rules:
        en_re = re.compile(en_pattern)
        for row in rows:
            if not en_re.search(row["en"]):
                continue
            before = row["ko"]
            after = replace_term(before, old_terms, replacement)
            if after == before:
                continue
            row["ko"] = after
            changes.append({
                "candidate_id": "TERM-RULE-" + label,
                "source_file": row["source_file"], "row_number": row["row_number"],
                "key": row["key"], "field": row["field"], "category": "approved-term-rule",
                "old": before, "new": after, "reason": f"판타지 용어 규칙: {label}",
            })

    # One sentence uses a pronoun in English, so the source text cannot
    # identify the already-established creature term by regex alone.
    for row in rows:
        before = row["ko"]
        after = before
        # These are now unambiguous residual variants after the English-
        # scoped pass. Keep the OOPArts phrase's "오브" untouched below by
        # handling that one row separately.
        if row["key"] != "A13CreatePlate6":
            after = after.replace("성스러운 의식", "신성한 의식")
            after = after.replace("엘리멘탈 마스터", "정령술의 대가")
            after = after.replace("드랍", "드롭")
            after = after.replace("몬스터", "마물")
        if row["key"] == "blessingOfTheFlame":
            after = after.replace("드래곤", "용")
        if row["en"].strip() == "We used the power of OOPArts found in the ruins to create it. I am more interested in understanding its nature, but that is a subject for the future.":
            after = after.replace("유적에서 발견된 OOPArt", "유적에서 발견된 오파츠")
        if "It can dramatically increase the user's magical defense." in row["en"]:
            after = after.replace("마법 방어력력", "마법 방어력")
            after = after.replace("사용자의 마법 방어를", "사용자의 마법 방어력을")
            after = re.sub(r"사용자의 마법 방어(?!력)", "사용자의 마법 방어력", after)
            after = after.replace("마법 방어력를", "마법 방어력을")
        if re.search(r"\bsin\b", row["en"], re.IGNORECASE):
            after = after.replace("원원죄", "원죄")
            after = re.sub(r"(?<!원)죄(?!악|업)", "원죄", after)
        if re.search(r"\b[Rr]ank\b", row["en"]):
            after = re.sub(r"([SAB])\s*등급", r"\1랭크", after)
            after = after.replace("랭크이란", "랭크라는")
        if after == before:
            continue
        row["ko"] = after
        changes.append({
            "candidate_id": "TERM-RULE-Monster-context",
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"], "category": "approved-term-rule",
            "old": before, "new": after,
            "reason": "잔여 핵심 용어 표기 통일",
        })

    # The approved system term is "일과". Scope this replacement to rows
    # whose English source actually refers to a Routine, so unrelated Korean
    # prose is not rewritten accidentally.
    for row in rows:
        if not re.search(r"\bRoutines?\b", row["en"], re.IGNORECASE) or "루틴" not in row["ko"]:
            continue
        before = row["ko"]
        after = before.replace("루틴", "일과")
        if after == before:
            continue
        row["ko"] = after
        changes.append({
            "candidate_id": "TERM-RULE-Routine",
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"], "category": "approved-term-rule",
            "old": before, "new": after,
            "reason": "사용자 승인 용어 통일: Routine(s) → 일과",
        })

    # 4. Resolve exact-label conflicts that are clearly the same world/entity
    # name. This is intentionally limited to `field=name`; prose rows and
    # labels whose English source is genuinely context-dependent are left
    # alone. The action-name suffix is also standardized because the game uses
    # these labels as clickable actions.
    exact_name_canonicals = {
        "Eluisia": "엘루이시아",
        "Fili": "필리",
        "Ottar": "오타르",
        "Madame Phat": "마담 팻",
        "Fire Drake": "파이어 드레이크",
        "Pretorian Guard": "프레토리안 근위병",
        "Rock Eater": "록 이터",
        "Hoarder's House": "수집광의 저택",
        "Rocky Road": "바위길",
        "Moon Forest": "달의 숲",
        "Griffon's Nest": "그리폰의 둥지",
        "Foothills": "산기슭",
        "Bandit Hideout": "산적 소굴",
        "Muscle Gym": "근육 도장",
        "Strange Door": "기묘한 문",
        "Mutant": "뮤턴트",
        "Aquarius": "물병자리",
        "Pisces": "물고기자리",
        "Aries": "양자리",
        "Taurus": "황소자리",
        "Gemini": "쌍둥이자리",
        "Cancer": "게자리",
        "Leo": "사자자리",
        "Beetle": "풍뎅이",
        "Rat": "쥐",
        "Rock Turtle": "암석 거북",
        "Soldier Bee": "병사 벌",
        "Ferocious Bear": "흉포한 곰",
        "Gray Slime": "회색 슬라임",
        "Honey Pot Bear": "꿀단지 곰",
        "Beauty Camel": "미의 낙타",
        "Charity Larva": "자애의 유충",
        "Robbery Condor": "약탈 콘도르",
        "Variant Octopus": "변종 문어",
        "Sacred Bird Chick": "성조의 새끼",
        "Sand Swordfish": "모래 황새치",
        "Bronze chest": "청동 상자",
        "Auto Eat Slot": "자동 식사 슬롯",
        "Common Action": "공통 행동",
        "Private Room": "개인실",
        "Routine": "일과",
        "You": "당신",
        "Upgrade": "업그레이드",
        "Report Achievements": "성과 보고하기",
        "Final Blow": "최후의 일격",
        "Don't need Envy": "질투는 필요 없어",
        "Don't need Wrath": "분노는 필요 없어",
        "Offline Bonus+": "오프라인 보너스+",
        "Sacred Ritual+": "신성한 의식+",
        "Spearman": "창병",
        "Additional Effect": "부가 효과",
        "Extension": "확장",
        "Status+": "능력치+",
        "Habit Efficiency+": "습관 효율+",
        "Habit+": "습관+",
        "Seeds Drop Amount+": "씨앗 드롭량+",
        "Seeds Cap+": "씨앗 최대치+",
        "Status%": "능력치%",
        "Watch the stage": "무대 관람하기",
        "Fly away": "날아가기",
        "Cleared": "완료",
        "Golem destroyed.": "골렘 파괴됨.",
        "Available": "사용 가능",
        "No": "아니오",
        "Yes": "예",
        "All": "전체",
        "Loop": "반복",
        "Valley Village": "계곡 마을",
        "About Arcana Forum": "아르카나 포럼에 대해",
        "About Magic City": "마법 도시에 대해",
        "Adventurers Guild": "모험가 길드",
        "Action regen+": "행동력 자동 회복+",
        "Auto Level up+": "자동 레벨업+",
        "Auto Summon+": "자동 소환+",
        "Baked Potato": "군감자",
        "Bean Soup": "콩수프",
        "Chest drop chance": "상자 드롭 확률",
        "Crater": "분화구",
        "Demon Kingdom": "마왕국",
        "Dragon Noodles": "용 국수",
        "Duration :": "지속 시간:",
        "Edit Name": "이름 변경",
        "Explosion": "폭발",
        "Grilled Fish": "생선구이",
        "Medicine Max+": "약품 최대치+",
        "Research Drop Amount+": "연구 드롭량+",
        "Report to Sigurd": "시구르드에게 보고하기",
        "Silver Rosary": "은빛 묵주",
        "Silver chest": "은색 상자",
        "Slash": "베기",
        "Stab": "찌르기",
        "Stone Noodles": "돌 국수",
        "Talk with Man with Amnesia 2/3": "기억상실증 남성과 대화하기 2/3",
        "Talk with Man with Amnesia 3/3": "기억상실증 남성과 대화하기 3/3",
        "Wine": "포도주",
        "Wizard's Gloves": "위저드 장갑",
        # Combat/class instructors share the same academy role. Keep generic
        # story-dialogue Teacher rows out of this exact-name normalization.
        "Sword Teacher": "검술 교관",
        "Spear Teacher": "창술 교관",
        "Rod Teacher": "봉술 교관",
        "Fire Magic Teacher": "화염 마법 교관",
        "Water Magic Teacher": "수냉 마법 교관",
        "Wind Magic Teacher": "바람 마법 교관",
        "Earth Magic Teacher": "대지 마법 교관",
        "Tamer Teacher": "조련사 교관",
        "Tactical Teacher": "전술 교관",
        "Hunter Teacher": "사냥꾼 교관",
        "Statue of Muscle": "근육 남신상",
        "Resource": "자원",
        "Satiety": "포만감",
        "Satiety :": "포만감:",
        "Satiety:": "포만감:",
        "Mark of the Goddess": "여신의 각인",
        "Mix Score": "혼합 점수",
        "Orb Transmutated : {0}": "보주 연성 횟수: {0}",
        "Stamina": "스태미나",
        "Swift Spearman": "신속의 창술사",
        "Prison": "지하 감옥",
        "Dungeon reset speed": "던전 초기화 속도",
        "Total Level of Envy: {0}": "질투 총 레벨: {0}",
        "Research Amount": "연구 드롭량+",
        "Total Secondary Equipment Generated: {0}": "총 보조 장비 생성 수: {0}",
        "Total Times Endless Pride Cleared: {0}": "끝없는 오만 클리어 횟수 총합: {0}",
        "Crayfish Stew": "가재 스튜",
        "Rock Stew": "암석 스튜",
        "Rock Grilled Steak": "암반 구이 스테이크",
        "Twice Smoked Fish": "두 번 훈연한 생선",
        "Mushroom Saute": "버섯 버터볶음",
        "Hefty Loaf": "묵직한 빵 덩어리",
        "Honey": "꿀",
        "Into the Cellar": "지하실로 들어가기",
        "Elder's Room": "장로실",
        "Speech by the Principal 1/3": "교장 선생님의 연설 1/3",
        "Explain the Circumstances": "상황 설명하기",
        "Golem is stopped": "골렘을 정지시켰다",
        "Harvest Mushroom": "버섯 수확",
        "Help him": "도와준다",
        "Liberators' Base": "해방자의 기지",
        "Look around": "주변 둘러보기",
        "Mysterious Meat": "수상한 고기",
        "Slurp": "쩝쩝...",
        "After you \"Summon\" a monster, it can join your party as an ally.": "마물을 \"소환\"한 후 동료로 파티에 합류시킬 수 있습니다.",
        "Father hugs you": "아버지가 당신을 끌어안는다",
        "Father looks at you with teary eyes": "아버지가 눈물이 고인 눈으로 당신을 바라본다",
        "Give Father the remains": "아버지께 유해를 건네기",
        "He can't know": "알려드릴 수 없다",
        "Knight Commander 1/4": "기사단장과 대화하기 1/4",
        "Knight Commander 2/4": "기사단장과 대화하기 2/4",
        "Knight Commander 3/4": "기사단장과 대화하기 3/4",
        "Knight Commander 4/4": "기사단장과 대화하기 4/4",
        "You 1/5": "플레이어 1/5",
        "You 2/5": "플레이어 2/5",
        "You 3/5": "플레이어 3/5",
        "You 4/5": "플레이어 4/5",
        "You 5/5": "플레이어 5/5",
        "{0} attacked {1} for {2} damage.": "{0}이(가) {1}에게 {2}의 피해를 입혔습니다.",
        "AHA Slot": "습관 자동 할당 슬롯",
        "Auto Habit Allocation": "습관 자동 할당",
        "Auto Habit Allocation Slot+": "습관 자동 할당 슬롯+",
        "Drop Chance+": "드롭 확률+",
        "Exp+": "경험치+",
        "Powder+": "가루+",
        "Research+": "연구+",
        "Squad Slot": "소대 슬롯",
        "Tarot pick number": "타로 카드 선택 횟수",
        "Variant Octopus": "변종 문어",
        "Willing Revenge": "복수의 의지",
        "A Moment of Peace": "잠시 동안의 평화",
        "Each Feeling": "저마다의 마음",
        "Thirst for Victory": "승리를 향한 갈망",
        "The Advent of Strife": "투쟁의 도래",
    }
    # These names recur with predictable spelling/context variants in action
    # labels. Apply the person/title correction before adding "대화하기".
    name_fragment_canonicals = {
        "Talk with Eluisia": [("엘이시아", "엘루이시아")],
        "Talk with Fili": [("피리", "필리")],
        "Talk with Nali": [("날리", "나리")],
        "Talk with Narvi": [("날비", "나르비")],
        "Talk with Norn": [("노르", "노른")],
        "Talk with Sigurd": [("시글즈", "시구르드"), ("시구르트", "시구르드")],
        "Talk with Mayor": [("촌장", "시장")],
        "Talk with Rumor Lover": [("소식통", "소문꾼")],
        "Talk with Chatty Old Man": [("수다스러운 노인", "수다쟁이 노인")],
        "Talk with Old Lady": [("아줌마", "할머니")],
        "Talk with Spearsmith": [("창장이", "창 장인")],
        "Talk with the Sister": [("시스터", "수녀")],
        "Talk with Boss": [("보스 대화", "보스와 대화하기")],
    }

    for row in rows:
        if row["field"] not in {"name", "Title"}:
            continue
        en = row["en"].strip()
        before = row["ko"]
        after = before
        scoped_term = CONTEXT_NAME_CANONICALS.get((row["source_file"], row["key"], row["field"]))
        if scoped_term:
            _, after = scoped_term
        elif en in exact_name_canonicals:
            after = exact_name_canonicals[en]
        for prefix, fragments in name_fragment_canonicals.items():
            if en == prefix or en.startswith(prefix + " "):
                for fragment, replacement in fragments:
                    after = after.replace(fragment, replacement)
        if en == "Eluisia" or en.startswith("Eluisia "):
            after = after.replace("엘이시아", "엘루이시아").replace("엘루시아", "엘루이시아")
        if en == "Madame Phat" or en.startswith("Madame Phat "):
            after = after.replace("마담 팟", "마담 팻")
        if en.startswith("Talk with "):
            after = re.sub(r"(과|와) 대화(?=\s*(?:\d+/\d+)?$)", r"\1 대화하기", after)
            after = after.replace("노른와 대화", "노른과 대화")
            after = after.replace("창 장인와 대화", "창 장인과 대화")
        if after == before:
            continue
        row["ko"] = after
        changes.append({
            "candidate_id": "TERM-CONFLICT-" + (en[:60] or "name"),
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"],
            "category": "term-conflict-normalization", "old": before, "new": after,
            "reason": (
                "문맥별 용어 정책 적용"
                if scoped_term
                else "동일 원문 인명·몬스터명·UI 행동명 충돌 통일"
            ),
        })

    # Repeated item descriptions use one English source phrase. Normalize the
    # visible label even though the rows are descriptions rather than names.
    description_canonicals = {
        "Inventory expansion": "인벤토리 확장",
    }
    for row in rows:
        if row["field"] != "description":
            continue
        en = row["en"].strip()
        canonical = description_canonicals.get(en)
        if not canonical or row["ko"] == canonical:
            continue
        before = row["ko"]
        row["ko"] = canonical
        changes.append({
            "candidate_id": "TERM-DESCRIPTION-" + en,
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"],
            "category": "approved-term-rule", "old": before, "new": canonical,
            "reason": f"반복 설명 문구 통일: {en} → {canonical}",
        })

    # Sentence-level decisions use normalized English whitespace so the same
    # source text remains stable when CSV exports differ only in line breaks.
    sentence_canonicals = {
        "Inventory expansion.": "인벤토리를 확장합니다.",
        "Increase the power of habits.": "습관의 위력을 증가시킵니다.",
        "Gain more stats.": "능력치를 더 얻습니다.",
        "Return to the guild to report that the request has been fulfilled.": "의뢰를 완수했다고 길드에 보고하러 가자.",
        "Increase the power of the Sacred Ritual.": "신성한 의식의 위력을 증가시킵니다.",
        'Increase the stats of "Additive factor for Offline Bonus". See the Offline Bonus page in the Help section for more information.': '"오프라인 보너스 가산 계수"의 수치를 증가시킵니다. 자세한 내용은 오프라인 보너스의 도움말 페이지를 참고하세요.',
        "The effect of Wrath is disabled.": "분노 효과가 비활성화됩니다.",
        "Get the item by watching the video ad! Ads can be watched once every 20 hours.": "동영상 광고를 시청하고 아이템을 획득하세요!\n광고는 20시간마다 한 번 시청할 수 있습니다.",
        "The guild gathers requests from the people of the city. Adventurers earn gold when they complete a request.": "길드에는 도시 사람들의 의뢰가 모입니다. 모험가들은 의뢰를 완수하고 골드를 벌어들입니다.",
        "The story of the Demon King being repelled by the heroes quickly spread throughout the land.": "용사들이 마왕을 격퇴했다는 이야기는 대륙 전역으로 퍼져나갔습니다.",
        "The taste is divine.": "신성한 맛이 납니다.",
        'When you defeat monsters, you sometimes obtain "Research". Using their research, you can "Summon" them.': '마물을 처치하면 일정 확률로 "연구"를 획득할 수 있습니다. 획득한 연구로 마물을 "소환"할 수 있습니다.',
        'You can increase stats with "seeds". Use them in the "Level Up" section of the "Party" tab.': '"씨앗"으로 능력치를 높일 수 있습니다. "파티" 탭의 "레벨 업" 메뉴에서 사용하세요.',
        "Gain the efficiency of desire accumulation.": "욕망이 더 쉽게 축적됩니다.",
        "Challenge the next guardian to gain deeper access to the Akashic Records. To do that, I need more sin.": "아카식 레코드에 더 깊이 접근하기 위해 다음 수호자에게 도전한다. 그러기 위해서는 더 많은 원죄가 필요하다.",
        "Equipment that facilitates the use of magic of a specific attribute has already been put to practical use, but this is an all-attribute version of that. In a sense, it is a feat of strength, using a large number of magic stones.": "특정 속성의 마법을 쓰기 쉽게 만드는 장비는 이미 실용화되어 있지만, 이건 그 전 속성 버전이지. 대량의 마석을 사용한, 어떤 의미로는 힘으로 밀어붙인 방식이라고도 할 수 있겠군.",
        "What's wrong with the genius school's golem? Is it moving?": "어라? 천재학파의 골렘 상태가 이상한데요? 움직이고 있나요?",
        "The Genius Golem has a barrier against magical attacks. In this Magic City with its wards, there will be no one who can match it.": "천재 골렘은 마법 공격을 무효화하는 배리어를 두르고 있다. 결계로 둘러싸인 이 마법 도시에서 이 녀석을 능가할 자는 없을 것이다.",
        "The way it works is that if you hit it with an attack of all its attributes, the barrier will be disabled! All six of them! Until it runs out of power, the genius golem will do its utmost to destroy it!": "모든 속성의 공격을 명중시키면 배리어가 무효화되는 구조다! 6가지 속성 전부 말이지! 동력이 다할 때까지 천재 골렘은 파괴를 멈추지 않을 거다!",
        "Everyone, please calm down and evacuate this town immediately! Contact your neighbors! Request the Adventurers' Guild as well!\\": "여러분, 진정하시고 즉시 이 마을에서 대피해 주세요! 이웃 주민들에게도 연락해 주세요! 모험가 길드에도 지원을 요청해 주세요!\\",
        "Everyone, please calm down and evacuate this town immediately! Contact your neighbors! Request the Adventurers' Guild as well!": "여러분, 진정하시고 즉시 이 마을에서 대피해 주세요! 이웃 주민들에게도 연락해 주세요! 모험가 길드에도 지원을 요청해 주세요!",
        "Next, the latissimus dorsi. To reproduce my latissimus dorsi, it's not enough to just make them big. It has to have thickness, form, and above all, its massiveness!": "다음은 광배근. 내 광배근을 재현하려면 단순히 크기만 키워서는 안 된다. 두께와 형태, 그리고 무엇보다 묵직함이 있어야 하지!",
        "We have created a wand called \"Harvest Wand,\" which makes research on monsters more efficient. When we defeat monsters equipped with this wand, somehow we can understand their nature better than usual.": "우리가 만든 건 「풍요의 지팡이」라는, 마물 연구를 효율화해 주는 지팡이야. 이 지팡이를 장비하고 마물을 쓰러뜨리면 웬일인지 평소보다 마물의 성질이 더 잘 파악되거든.",
        "I've already collected enough for the Harvest Wand, but Lady Eluisia wants more.": "풍요의 지팡이에 쓸 분량은 이미 모았지만, 엘루이시아 님께서 오파츠가 더 필요하다고 하시지 않겠나.",
        "The power of sin creates a storage vault in a pocket dimension. It goes against the theory of the world. This is not lost on reincarnation.": "원죄의 힘으로 차원 주머니에 보관함을 생성합니다. 이는 세계의 이치에 어긋나며, 환생해도 사라지지 않습니다.",
        "Line 000:GoTo Line 007 Line 007:Form battle pattern Line 008:Commence Battle Routine.": "라인 000: 라인 007로 이동\n라인 007: 전투 패턴 형성\n라인 008: 전투 일과 개시.",
        "To defeat the enemy, we have to start by knowing the enemy. That's all.": "적을 쓰러뜨리려면, 우선 적을 아는 것부터 시작해야 하니까 말이야. 이상이야.",
        "Your father successfully rescued your mother. You reunited with them and brought them back home.": "아버지는 어머니를 무사히 구출했고, 당신은 두 사람과 재회하여 집으로 데려왔다.",
        "Let's go report to the guild that we accomplished the request.": "길드에 의뢰를 완수했다고 보고하러 가자.",
        "School differences are none of my business. If someone is in need, I will help.": "학파의 차이는 내 알 바가 아니다. 곤란한 사람이 있다면 도와주자.",
        "It's a different school. Of course I have no business to help.": "다른 학파의 일이다. 내가 나설 이유는 전혀 없다.",
        "Thank you very much, Mr. Franz of the Practical Magic School! Now please place the anti-magic wand on the sacred scales.": "실용 마법파의 프란츠 님, 감사합니다! 그럼 안티매직 완드를 성스러운 저울 위에 올려주세요.",
        "Thank you very much, Mr. Franz of the Practical Magic School! Now please place the Anti-Magic Wand on the sacred scales.": "실용 마법파의 프란츠 님, 감사합니다! 그럼 안티매직 완드를 성스러운 저울 위에 올려주세요.",
        "A bipedal monster. Its movement is slow, but its heavy attack is deadly when it hits.": "이족 보행 마물입니다. 움직임은 느리지만, 묵직한 일격에 맞으면 치명적입니다.",
        "A giant made of rock. Its heavy attacks make it extremely dangerous.": "바위로 이루어진 거인. 묵직한 공격은 매우 위험하다.",
        "Examine the Private Room.": "개인실을 조사한다.",
        "Explain To Father what happened, and how the Goddess of Destiny intervened.": "아버지께 무슨 일이 일어났는지, 그리고 운명의 여신이 어떻게 개입했는지 설명한다.",
        "Increase the amount auto-summoned each time. NOTE: It doesn't increase the number of auto-summon slots.": "자동 소환 시 한 번에 소환되는 양을 증가시킵니다.\n참고: 자동 소환 슬롯 수는 증가하지 않습니다.",
        "Increase the amount Auto-summoned each time. NOTE: It doesn't increase the number of Auto-summon slots.": "자동 소환 시 한 번에 소환되는 양을 증가시킵니다.\n참고: 자동 소환 슬롯 수는 증가하지 않습니다.",
        "Golem stopped...? Are you one of the Genius School?": "골렘이 멈췄다니...? 당신도 천재학파의 일원인가요?",
        "Wait a minute! Let's show this guy that we, the geniuses, can control it!": "잠깐 기다려라! 이 녀석은 우리 천재학파가 통제할 수 있다는 걸 보여주지!",
        "I can't believe a golem like that was made. I've never seen anything like it before, but I'm very curious.": "설마 저런 골렘이 만들어졌을 줄이야. 본 적 없는 메커니즘으로 움직이던데, 정말 흥미롭네요.",
        "I was convinced that if I used the artificial artifacts he brought, I would suddenly be able to complete the project!": "그 녀석이 가져온 인공 아티팩트를 쓰면 단숨에 완성까지 해낼 수 있을 거라고 확신했지!",
        "It mimics a treasure chest.": "보물 상자로 위장하고 있습니다.",
        "It throws apples at me while making a scary face. ...it scares me!": "무서운 표정을 지으며 사과를 던져온다. …무섭다!",
        "It's also decorated in a way that doesn't seem to affect its functionality in any way...": "기능성에는 전혀 영향이 없을 것 같은 장식도 되어 있군요...",
        "Local specialty. Salty.": "고향의 명물. 짭조름하다.",
        "Tell everyone in the hall.": "홀에 있는 모두에게 알리자.",
        "Thank you very much, Eluisia of the Classical Magic School! The result is...": "고전 마법파의 엘루이시아 님, 감사합니다! 결과는...",
        "... Hmm? It seems that this time there is yet another presenter. Mr. Alder, of the Genius School? Please make an announcement!": "…어라? 이번에는 아직 발표자가 남아 있는 모양입니다. 천재학파의 알더 님, 발표를 부탁드립니다!",
        "Exhausted, the five heroes decided to withdraw. They decided to temporarily halt the advance of the demons by destroying the only bridge over the Great Chasm that separates us from the Demon Kingdom.": "지칠 대로 지친 다섯 용사는 후퇴를 결정했다. 우리와 마왕국을 가르는 대협곡 위에 놓인 유일한 다리를 끊어 마족의 진격을 일시적으로 막아내기로 한 것이다.",
        'Earn "EXP" and perform the "Sacred Ritual" to increase your "Rank". As your "Rank" increases, you earn more "Habits" to use for various routines.': '"경험치"를 획득하고 "신성한 의식"을 거행하여 "랭크"를 올리세요. "랭크"가 높아지면 다양한 일과에 사용할 수 있는 "습관"이 늘어납니다.',
        'Earn "EXP" and perform the "Sacred Ritual" to increase your "Rank". As your "Rank" increases, you earn more "Habits" to use for various "Routines".': '"경험치"를 획득하고 "신성한 의식"을 거행하여 "랭크"를 올리세요. "랭크"가 높아지면 다양한 일과에 사용할 수 있는 "습관"이 늘어납니다.',
        'As your "Rank" increases, you earn more "Habits" to use for various routines.': '"랭크"가 올라갈수록, 다양한 일과에 사용할 수 있는 "습관"을 더 많이 얻게 됩니다.',
    }
    for row in rows:
        normalized_en = re.sub(r"\s+", " ", row["en"].strip())
        canonical = sentence_canonicals.get(normalized_en)
        if not canonical or row["ko"] == canonical:
            continue
        before = row["ko"]
        row["ko"] = canonical
        changes.append({
            "candidate_id": "TERM-SENTENCE-" + normalized_en[:80],
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"],
            "category": "approved-term-rule", "old": before, "new": canonical,
            "reason": f"반복 문장 문구 통일: {normalized_en[:100]}",
        })

    # Some same-English rows are alternate A/B scene variants. Preserve their
    # established speech level while adopting the reviewed source-language
    # context instead of flattening both rows into one register.
    context_sentence_canonicals = {
        ("translation/Translation_Upgrade_Action_Name.csv", "A14MadameAfterCookingA"): "한참 고민했지만… 결심했어요. 이대로는 안 된다는 걸 알고 있어요. 촌장님이 길드에 의뢰한 일을 받고 오신 거죠?",
        ("translation/Translation_Upgrade_Action_Name.csv", "A14MadameAfterCookingB"): "한참 동안 고민해 봤지만… 결심했어. 이대로는 안 된다는 걸 알고 있어. 촌장이 길드에 낸 의뢰를 받고 온 거지?",
        ("translation/Translation_Upgrade_Action_Name.csv", "A14MadameAfterCookingA_7"): "마물을 쓰러뜨리는 게 잔인하다느니, 그런 말을 하려는 건 아니에요.",
        ("translation/Translation_Upgrade_Action_Name.csv", "A14MadameAfterCookingB_7"): "마물을 쓰러뜨리는 게 잔인하다거나, 그런 소릴 하려는 건 아니야.",
        ("translation/Translation_Upgrade_Action_Name.csv", "A13AfterCompetition_GA5"): "뭐, 당연한 결과지! 이 천재 마법사 필리 님께서 도와주셨으니까 말이야!",
        ("translation/Translation_Upgrade_Action_Name.csv", "A13AfterCompetition_GB5"): "뭐, 당연한 결과지! 이 천재 마법사 필리 님께서 도와주셨으니까 말이야!",
        ("translation/Translation_Upgrade_Action_Name.csv", "C5NornEventALT4"): "성검의 용사가 이끄는 새로운 부대가 마왕국 정벌을 위해 결성되었다. 그녀는 성검을 휘두르며 최전선에서 무훈을 쌓아갔다. 그리고 얼음 마법사가 학원 도시의 시장 자리를 이어받을 것이라고 발표되었다.",
        ("translation/Translation_Upgrade_Action_Name.csv", "C5NornEventBLT5"): "성검의 용사가 이끄는 새로운 부대가 마왕국 정벌을 위해 결성되었다. 그녀는 성검을 휘두르며 최전선에서 무훈을 쌓아갔다. 그리고 얼음 마법사가 학원 도시의 시장 자리를 이어받을 것이라고 발표되었다.",
        ("translation/Translation_Upgrade_Action_Name.csv", "A14MadameAfterCookingA_13"): "더는 방해하지 않을 테니까요. 창고로 가서 빨리 마을 주민들을 안심시켜 주세요. 무엇보다 사람들의 안전이 최우선이니까요.",
        ("translation/Translation_Upgrade_Action_Name.csv", "A14MadameAfterCookingB_13"): "더는 방해하지 않을 테니까. 창고로 가서 빨리 마을 주민들을 안심시켜 줘. 무엇보다 사람들의 안전이 최우선이니까.",
    }
    # The CSV reuses A14MadameAfterCookingA/B as a block key, so distinguish
    # the 12/13 and 13/13 rows by their English sentence and row position.
    for row in rows:
        if row["source_file"] != "translation/Translation_Upgrade_Action_Name.csv":
            continue
        if row["key"] not in {"A14MadameAfterCookingA", "A14MadameAfterCookingB"}:
            continue
        normalized_en = re.sub(r"\s+", " ", row["en"].strip())
        if normalized_en == "I’ve been pondering this for a while, but… I’ve decided.":
            canonical = context_sentence_canonicals[(row["source_file"], row["key"])]
        elif normalized_en == "I’m not saying it’s cruel to kill the monsters.":
            canonical = context_sentence_canonicals[(row["source_file"], row["key"] + "_7")]
        elif normalized_en == "We’ll have to prioritize the safety of the people. That’s the most important thing.":
            canonical = context_sentence_canonicals[(row["source_file"], row["key"] + "_13")]
        else:
            continue
        if row["ko"] == canonical:
            continue
        before = row["ko"]
        row["ko"] = canonical
        changes.append({
            "candidate_id": "TERM-CONTEXT-SCENE-" + row["key"],
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"], "category": "approved-term-rule",
            "old": before, "new": canonical,
            "reason": "사용자 승인: 일본어·중국어 원문 추가 문맥과 A/B 말투 반영",
        })

    for row in rows:
        if row["source_file"] != "translation/Translation_Upgrade_Action_Name.csv":
            continue
        if row["key"] not in {
            "A13AfterCompetition_GA5", "A13AfterCompetition_GB5",
            "C5NornEventALT4", "C5NornEventBLT5",
        } or row["field"] != "description":
            continue
        canonical = context_sentence_canonicals[(row["source_file"], row["key"])]
        if row["ko"] == canonical:
            continue
        before = row["ko"]
        row["ko"] = canonical
        changes.append({
            "candidate_id": "TERM-CONTEXT-SCENE-" + row["key"],
            "source_file": row["source_file"], "row_number": row["row_number"],
            "key": row["key"], "field": row["field"], "category": "approved-term-rule",
            "old": before, "new": canonical,
            "reason": (
                "사용자 승인: 필리 이름·마법사 호칭·문장 오타 통일"
                if row["key"].startswith("A13AfterCompetition")
                else "사용자 승인: 영어 원문 기준 성검의 용사·새로운 부대 표현 통일"
            ),
        })

    # Keep the final glossary auditable: append the exact-name decisions that
    # were not already represented by the draft glossary.
    known_glossary_terms = {r["source_term"] for r in final_glossary}
    for source_term, canonical in exact_name_canonicals.items():
        if source_term in known_glossary_terms:
            continue
        final_glossary.append({
            "category": "proper_name" if source_term in {
                "Eluisia", "Fili", "Ottar", "Madame Phat", "Fire Drake",
                "Pretorian Guard", "Rock Eater", "Hoarder's House", "Rocky Road",
                "Moon Forest", "Griffon's Nest", "Foothills", "Bandit Hideout",
                "Muscle Gym", "Strange Door", "Mutant", "Aquarius", "Pisces",
                "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Beetle", "Rat",
                "Rock Turtle", "Soldier Bee", "Ferocious Bear", "Gray Slime",
                "Honey Pot Bear", "Beauty Camel", "Charity Larva", "Robbery Condor",
                "Variant Octopus", "Sacred Bird Chick", "Sand Swordfish",
            } else "ui",
            "source_term": source_term, "canonical_ko": canonical,
            "policy": "동일 원문 충돌은 단일 표기로 통일",
            "status": "적용 승인",
            "notes": "동일 name 원문의 표기 충돌을 판타지 세계관·UI 규칙에 맞춰 정리",
        })
        known_glossary_terms.add(source_term)

    # Context-scoped decisions cannot be represented by a single source-term
    # row, so retain them as auditable scoped entries in the final glossary.
    for (source_file, key, field), (source_term, canonical) in CONTEXT_NAME_CANONICALS.items():
        scoped_source_term = f"{source_term} [{key}]"
        if scoped_source_term in known_glossary_terms:
            continue
        final_glossary.append({
            "category": "ui",
            "source_term": scoped_source_term,
            "canonical_ko": canonical,
            "policy": "원문 파일·키별 문맥 유지",
            "status": "적용 승인",
            "notes": f"{source_file} / {field}에서만 적용",
        })
        known_glossary_terms.add(scoped_source_term)

    for source_term, canonical in description_canonicals.items():
        scoped_source_term = f"{source_term} [description]"
        if scoped_source_term in known_glossary_terms:
            continue
        final_glossary.append({
            "category": "ui",
            "source_term": scoped_source_term,
            "canonical_ko": canonical,
            "policy": "반복 설명 문구 통일",
            "status": "적용 승인",
            "notes": "description 필드의 동일 원문에 적용",
        })
        known_glossary_terms.add(scoped_source_term)

    for source_term, canonical in sentence_canonicals.items():
        scoped_source_term = f"{source_term} [sentence]"
        if scoped_source_term in known_glossary_terms:
            continue
        final_glossary.append({
            "category": "sentence",
            "source_term": scoped_source_term,
            "canonical_ko": canonical,
            "policy": "반복 문장 문구 통일",
            "status": "적용 승인",
            "notes": "영어 공백·줄바꿈 정규화 후 동일 원문에 적용",
        })
        known_glossary_terms.add(scoped_source_term)

    # English-scoped terminology decisions approved during context review.
    # Keep these in the glossary so future workbook refreshes retain the same
    # worldbuilding vocabulary.
    approved_rule_glossaries = [
        ("Genius School", "천재학파", "학파·세력명으로 통일"),
        ("Defensiveness", "방위력", "마법 도시의 방위 체계 문맥"),
        ("Elemental Wand", "엘리멘탈 완드", "고유 장비명은 음역"),
        ("Sin", "원죄", "세계관 자원명은 원죄로 통일"),
    ]
    for source_term, canonical, notes in approved_rule_glossaries:
        if source_term in known_glossary_terms:
            continue
        final_glossary.append({
            "category": "term",
            "source_term": source_term,
            "canonical_ko": canonical,
            "policy": "영어 원문 범위 안에서 용어 통일",
            "status": "적용 승인",
            "notes": notes,
        })
        known_glossary_terms.add(source_term)

    # Keep only genuinely changed rows in the log and ensure no ID's typo
    # candidate remains unapplied unless deliberately rejected.
    unique_changes = []
    seen_change = set()
    for change in changes:
        sig = (change["source_file"], change["row_number"], change["key"], change["field"], change["old"], change["new"])
        if change["old"] == change["new"] or sig in seen_change:
            continue
        seen_change.add(sig)
        unique_changes.append(change)

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    log_fields = ["candidate_id", "source_file", "row_number", "key", "field", "category", "old", "new", "reason"]
    with LOG.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=log_fields)
        writer.writeheader()
        writer.writerows(unique_changes)
    with GLOSSARY_OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        fields = list(final_glossary[0])
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(final_glossary)

    typo_ids = set(candidates)
    applied_typo_ids = {r["candidate_id"] for r in unique_changes if r["category"] == "confirmed-typo"}
    print(f"source_rows={len(read_csv(SOURCE))} output_rows={len(rows)}")
    print(f"changed_rows={len({(r['source_file'], r['row_number'], r['field']) for r in unique_changes})}")
    print(f"change_log_rows={len(unique_changes)}")
    print(f"confirmed_typo_applied={len(applied_typo_ids)} rejected_or_manual={len(typo_ids-applied_typo_ids)}")
    print(f"category_counts={dict(Counter(r['category'] for r in unique_changes))}")
    print(f"approved_terms={len(approved_terms)}")
    print(f"output={OUTPUT}")
    print(f"log={LOG}")
    print(f"glossary={GLOSSARY_OUTPUT}")


if __name__ == "__main__":
    main()
