#!/usr/bin/env python3
"""Apply the user-approved, English-scoped terminology rules to the current workbook."""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKBOOK = ROOT / "work/translation/translation_workbook.final.csv"
LOG = ROOT / "work/translation/consistency_applied_20260804.csv"
GLOSSARY = ROOT / "work/translation/fantasy_glossary.final.csv"


RULES: list[tuple[str, list[str], str, str]] = [
    (r"\bElder Treants?\b", ["엘더 트런트", "엘더 트렌트"], "고대 트렌트", "Elder Treant"),
    (r"\bFire Drake\b", ["파이어 드레이크", "화염 드레이크", "화염의 드레이크", "화이어 드레이크"], "화염 드레이크", "Fire Drake"),
    (r"\bSwift Spearman\b", ["신속한 창술사", "신속의 창병", "신속의 창술사", "신속의 창사"], "신속의 창술사", "Swift Spearman"),
    (r"\bSpearman(?:'s)?\b", ["창병", "창술사", "창사"], "창술사", "Spearman"),
    (r"\bSquads?\b", ["부대", "분대", "소대"], "소대", "Squad"),
    (r"\bStamina\b", ["스태미나", "스테미나", "체력", "기력"], "스테미나", "Stamina"),
    (r"\bWines?\b", ["와인", "포도주", "술"], "포도주", "Wine"),
    (r"\bGlowing Mana Shards?\b", ["빛나는 마나 조각", "빛나는 마나 파편"], "빛나는 마나 파편", "Glowing Mana Shard"),
    (r"\bMana Shards?\b", ["마나 조각", "마나 파편"], "마나 파편", "Mana Shard"),
    (r"\bBaked Potato(?:es)?\b", ["통감자구이", "군고구마", "군감자"], "군감자", "Baked Potato"),
    (r"\bBean Soup\b", ["콩 스프", "콩 수프", "콩수프"], "콩수프", "Bean Soup"),
    (r"\bGrilled Fish\b", ["생선 소금구이", "생선구이"], "생선구이", "Grilled Fish"),
    (r"\bTarot pick number\b", ["타롯 선택 횟수", "타로 선택 횟수", "타로 카드 선택 횟수"], "타로 카드 선택 횟수", "Tarot pick number"),
    (r"\bPowder\+\b", ["파우더+", "가루+"], "가루+", "Powder+"),
    (r"\bMark of the Goddess\b", ["여신의 낙인", "여신의 각인"], "여신의 각인", "Mark of the Goddess"),
    (r"\bAuto Habit Allocation\b", ["자동 습관 할당", "습관 자동 할당", "자동 습관 배분", "습관 자동 배분"], "습관 자동 할당", "Auto Habit Allocation"),
    (r"\bMadame Phat\b", ["마담 패트", "마담 팻", "팻 부인"], "마담 팻", "Madame Phat"),
    (r"\bFili\b", ["피리", "필리"], "필리", "Fili"),
    (r"\bOttar\b", ["오탈", "오타르"], "오타르", "Ottar"),
    (r"^Food$", ["식량"], "식료품", "Food resource category"),
    (r"^Food Max\+$", ["식품 최대치+"], "식료품 최대치+", "Food Max+"),
    (r"^Food Director(?: \d+/\d+)?$", ["푸드 디렉터"], "미식 디렉터", "Food Director"),
    (r"\bFood Vault\b", ["식료품 저장고", "식량 저장소", "식량 창고"], "식량 저장고", "Food Vault facility"),
    (r"^Enter the Food Vault$", ["식료품 저장고로 들어가기"], "식량 저장고로 들어가기", "Enter the Food Vault"),
    (r"^Food Vault Keeper \d+/\d+$", ["식료품 저장고 관리인", "식량 저장고 문지기"], "식량 저장고 관리인", "Food Vault Keeper"),
    (r"^Use Powder\+$", ["파우더+ 사용"], "가루+ 사용", "Use Powder+"),
    (r"^Powder Inventory$", ["파우더 인벤토리"], "가루 인벤토리", "Powder Inventory"),
    (r"\bSacred Ritual\b", ["신성 의식"], "신성한 의식", "Sacred Ritual"),
    (r"\bLoop Actions?\b", ["루프 행동", "루프 액션", "순환 행동", "반복 액션"], "반복 행동", "Loop Action"),
    (r"^Loop\+$", ["루프 행동+", "루프 액션+"], "반복 행동+", "Loop+"),
    (r"^Ran away$", ["도망치다", "도주"], "도망침", "Ran away"),
    (r"^You have changed the setting of Powder\+\.$", ["파우더+ 설정이 변경되었습니다."], "가루+ 설정이 변경되었습니다.", "Powder+ setting"),
]

EXACT_FIXES = [
    (('translation/Translation_Sentence_All.csv', '240', 'AllyManualFilterAnnounceOn', 'name'), '현재 필터링을 편집 중입니다.', '현재 {0} 필터링을 편집 중입니다.', '필터 이름 placeholder 복원'),
    (("translation/Translation_Upgrade_Action_Name.csv", "2823", "A13Chore_G1", "description"), "필이고", "필리이고", "Fili 이름 오탈자"),
    (("translation/Translation_Upgrade_Action_Name.csv", "4273", "A15_OttarBattleInsteadOfTournament1", "name"), "오타와", "오타르와", "Ottar 이름 오탈자"),
    (("translation/Translation_Upgrade_Action_Name.csv", "4274", "A15_OttarBattleInsteadOfTournament2", "name"), "오타와", "오타르와", "Ottar 이름 오탈자"),
    (("translation/Translation_Upgrade_Action_Name.csv", "4274", "A15_OttarBattleInsteadOfTournament2", "description"), "뇌추의 오타,", "뇌추의 오타르,", "Ottar 이름 오탈자"),
    (("translation/Translation_Permanent_Resource_Name.csv", "20", "powderAmountUp", "description"), "획득하는 파우더 양을", "획득하는 가루의 양을", "Powder 용어 통일"),
    (("translation/Translation_Ruby_Item_Name.csv", "11", "expAmountUp", "description"), "신성 의식", "신성한 의식", "Sacred Ritual 용어 통일"),
    (("translation/Translation_Dungeon_EnemyName.csv", "55", "student5", "description"), "프라이드 높은", "자존심이 강한", "proud 표현 자연화"),
    (("translation/Translation_Other_Name.csv", "296", "All_loop_action_effect", "name"), "모든 루프 행동 효과", "모든 반복 행동 효과", "Loop Action 용어 통일"),
    (("translation/Translation_Sentence_All.csv", "4", "GreedPopup", "name"), "욕망 : {0} / {1}\n\n'조사'", "욕망 : {0} / {1}\n자동 사용 슬롯 : {2}\n\n'조사'", "GreedPopup 슬롯 placeholder 복원"),
]

TEXT_FIXES = [
    ("마물으로부터", "마물로부터", "조사 결합 오탈자"),
    ("일과은", "일과는", "조사 결합 오탈자"),
    ("일과을", "일과를", "조사 결합 오탈자"),
    ("일과이", "일과가", "조사 결합 오탈자"),
    ("신속의 창술사가여", "신속의 창술사여", "호격 조사 오탈자"),
    ("1미리", "1밀리", "단위 표기 오탈자"),
    ("기롭고", "기대고", "철자 오탈자"),
    ("속전에 따르면", "속설에 따르면", "철자 오탈자"),
    ("스켈레톤 워라이언", "스켈레톤 워리어", "고유명 표기 오탈자"),
    ("스켈레톤 워리어은", "스켈레톤 워리어는", "조사 결합 오탈자"),
    ("실  뽑기", "실 뽑기", "중복 공백"),
    ("먼투성이", "먼지투성이", "철자 오탈자"),
    ("입맛다기", "입맛다시기", "철자 오탈자"),
    ("관니의 촉수", "관통하는 촉수", "철자·의미 오탈자"),
    ("혼자하는", "혼자 하는", "띄어쓰기 오탈자"),
    ("곰팡이슨 일기", "곰팡이 핀 일기", "활용 오탈자"),
    ("직후라기기 양양해져", "직후라 의기양양해져", "문자 혼입·띄어쓰기 오탈자"),
    ("책, 조상 등", "책, 조각상 등", "의미 오탈자"),
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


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


def replace_terms(text: str, old_terms: list[str], replacement: str) -> str:
    old_pattern = "|".join(sorted((re.escape(term) for term in old_terms), key=len, reverse=True))
    pattern = re.compile(r"(?:" + old_pattern + r")(이|가|을|를|은|는|과|와|도|으로|로)?")

    def repl(match: re.Match[str]) -> str:
        particle = match.group(1) or ""
        return replacement + repaired_particle(particle, replacement)

    return pattern.sub(repl, text)


def main() -> None:
    rows = read_csv(WORKBOOK)
    index = {(r["source_file"], r["row_number"], r["key"], r["field"]): r for r in rows}
    changes: list[dict[str, str]] = []

    for en_pattern, old_terms, replacement, label in RULES:
        en_re = re.compile(en_pattern, re.IGNORECASE)
        for row in rows:
            if not en_re.search(row["en"]):
                continue
            before = row["ko"]
            after = replace_terms(before, old_terms, replacement)
            if after == before:
                continue
            row["ko"] = after
            changes.append(
                {
                    "source_file": row["source_file"],
                    "row_number": row["row_number"],
                    "key": row["key"],
                    "field": row["field"],
                    "label": label,
                    "old": before,
                    "new": after,
                    "reason": f"사용자 승인·고확실 원문 용어 통일: {label}",
                }
            )

    for identity, old, new, label in EXACT_FIXES:
        row = index.get(identity)
        if row is None:
            raise SystemExit(f"exact-fix row missing: {identity}")
        if old not in row["ko"]:
            continue
        before = row["ko"]
        row["ko"] = before.replace(old, new)
        changes.append(
            {
                "source_file": row["source_file"],
                "row_number": row["row_number"],
                "key": row["key"],
                "field": row["field"],
                "label": label,
                "old": before,
                "new": row["ko"],
                "reason": "사용자 승인·고확실 인명 오탈자 수정",
            }
        )

    for old, new, label in TEXT_FIXES:
        for row in rows:
            if old not in row["ko"]:
                continue
            before = row["ko"]
            row["ko"] = before.replace(old, new)
            changes.append(
                {
                    "source_file": row["source_file"],
                    "row_number": row["row_number"],
                    "key": row["key"],
                    "field": row["field"],
                    "label": label,
                    "old": before,
                    "new": row["ko"],
                    "reason": "현재 최종본 직접 검증에서 확인한 고확실 문장 오탈자 수정",
                }
            )

    fieldnames = list(rows[0])
    with WORKBOOK.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with LOG.open("w", encoding="utf-8", newline="") as handle:
        log_fields = ["source_file", "row_number", "key", "field", "label", "old", "new", "reason"]
        writer = csv.DictWriter(handle, fieldnames=log_fields)
        writer.writeheader()
        writer.writerows(changes)

    glossary = read_csv(GLOSSARY)
    canonical = {
        "Food": "식료품",
        "Food Max+": "식료품 최대치+",
        "Food Director": "미식 디렉터",
        "Food Vault": "식량 저장고",
        "Enter the Food Vault": "식량 저장고로 들어가기",
        "Food Vault Keeper": "식량 저장고 관리인",
        "Use Powder+": "가루+ 사용",
        "Powder Inventory": "가루 인벤토리",
        "Sacred Ritual": "신성한 의식",
        "Loop Action": "반복 행동",
        "Loop+": "반복 행동+",
        "Ran away": "도망침",
        "Fire Drake": "화염 드레이크",
        "Spearman": "창술사",
        "Swift Spearman": "신속의 창술사",
        "Squad": "소대",
        "Stamina": "스테미나",
        "Wine": "포도주",
        "Mana Shard": "마나 파편",
        "Glowing Mana Shard": "빛나는 마나 파편",
        "Baked Potato": "군감자",
        "Bean Soup": "콩수프",
        "Grilled Fish": "생선구이",
        "Tarot pick number": "타로 카드 선택 횟수",
        "Powder+": "가루+",
        "Mark of the Goddess": "여신의 각인",
        "Auto Habit Allocation": "습관 자동 할당",
        "Madame Phat": "마담 팻",
        "Fili": "필리",
        "Ottar": "오타르",
    }
    for term in glossary:
        if term["source_term"] in canonical:
            term["canonical_ko"] = canonical[term["source_term"]]
            term["status"] = "적용 승인"
    known_terms = {term["source_term"] for term in glossary}
    for source_term, canonical_ko in canonical.items():
        if source_term in known_terms:
            continue
        glossary.append(
            {
                "category": "term",
                "source_term": source_term,
                "canonical_ko": canonical_ko,
                "policy": "영어 원문 범위 안에서 용어 통일",
                "status": "적용 승인",
                "notes": "사용자 승인·고확실 용어 통일",
            }
        )
        known_terms.add(source_term)
    with GLOSSARY.open("w", encoding="utf-8", newline="") as handle:
        fields = list(glossary[0])
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(glossary)

    print(f"rows={len(rows)} changed_rows={len({(r['source_file'], r['row_number'], r['field']) for r in changes})}")
    print(f"changes={len(changes)} categories={dict(Counter(r['label'] for r in changes))}")
    print(f"workbook={WORKBOOK}")
    print(f"log={LOG}")
    print(f"glossary={GLOSSARY}")


if __name__ == "__main__":
    main()
