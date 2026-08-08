#!/usr/bin/env python3
"""Patch fixed m_Name labels embedded in level0 and level1 Unity scenes."""

from __future__ import annotations

import struct
import os
import shutil
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
DATA_ROOT = Path(os.environ.get(
    "YC_DATA_ROOT",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data"),
))
ANALYSIS_ROOT = Path(os.environ.get(
    "YC_ANALYSIS_ROOT",
    str(WORKSPACE / "work/your-chronicle-analysis"),
))
OUTPUT_ROOT = Path(os.environ.get(
    "YC_LEVEL_SCENE_OUTPUT_ROOT",
    str(WORKSPACE / "work/translation/level-scene-patched/data"),
))
IL2CPP_PATH = Path(os.environ.get(
    "YC_IL2CPP_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"),
))
METADATA_PATH = Path(os.environ.get(
    "YC_METADATA_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"),
))


# These are fixed UI labels in the scenes. Text populated from the translation
# TextAssets is patched by patch_translation_textassets.py instead.
KO = {
    "Cloud load": "클라우드 불러오기",
    "Update log": "업데이트 기록",
    "Import save": "저장 불러오기",
    "Something is wrong:(": "문제가 발생했습니다:(",
    "Load Manual": "수동 불러오기",
    "New game": "새 게임",
    "Show": "표시",
    "New backup": "새 백업",
    "Longest": "최장 기록",
    "click (tap) to start": "클릭(탭)하여 시작",
    # Keep the game title in its original English on the main title screen.
    "Your Chronicle": "Your Chronicle",
    "유어 크로니클": "Your Chronicle",
    '<link="https://discord.gg/wkD59z4">Discord link</link>': '<link="https://discord.gg/wkD59z4">디스코드 링크</link>',
    "Beta": "베타",
    "Layout": "레이아웃",
    "Language": "언어",
    "current version : 1.0.0": "현재 버전 : 1.0.0",
    "Now Loading...": "불러오는 중...",
    "everything starts from here.": "모든 것은 여기서 시작됩니다.",
    "Dungeon": "던전",
    "Main Menu": "메인 메뉴",
    "Log": "기록",
    "Other": "기타",
    "Click to Start": "클릭하여 시작",
    "Shortcut": "단축키",
    "Loop Action Queue": "반복 행동 대기열",
    "Close": "닫기",
    "Statistics": "통계",
    "Loop": "반복",
    "First Town": "첫 마을",
    "Sloth Overlay": "게으름 오버레이",
    "Sloth(D)": "게으름(D)",
    "Sloth\n(x<u>o</u>o)": "게으름\n(x<u>o</u>o)",
    "XI. Yellow Orb": "XI. 노란 오브",
    "Off": "꺼짐",
    "On": "켜짐",
    "Talk with Father": "아버지와 대화하기",
    "IV. Attack:+12.5%\nIV. Defense:+100%\nIII. Defense:+100%": "IV. 공격:+12.5%\nIV. 방어:+100%\nIII. 방어:+100%",
    "[ Effect ]\nAttack: +1 (100% => 101%)\n\n< Cost >\nRed dust : -400M\nBlue dust : -400M\nYellow dust : -400M\nGreen dust : -400M": "[ 효과 ]\n공격: +1 (100% => 101%)\n\n< 비용 >\n붉은 가루 : -400M\n푸른 가루 : -400M\n노란 가루 : -400M\n초록 가루 : -400M",
    "Basement Room": "지하실",
    "Pick": "선택",
    "Effect Summary": "효과 요약",
    "Demon Kingdom": "마왕국",
    "Root Magic": "근원 마법",
    "Tips": "팁",
    "Sorcerer Talent": "마법사 재능",
    "Final Blow": "필살의 일격",
    "Replace": "교체",
    "Coastal City": "해안 도시",
    "Get treasure": "보물 획득",
    "Energy": "에너지",
    "<u>Effect Summary</u>": "<u>효과 요약</u>",
    "Remaining time : 19:59": "남은 시간 : 19:59",
    "Level": "레벨",
    "New Passive Skill List": "새 패시브 스킬 목록",
    "Talk with Fenia": "페니아와 대화하기",
    "Flip Tier3": "티어 3 전환",
    "Cooltime :": "재사용 대기시간 :",
    "Use Will": "의지 사용",
    "Will :": "의지 :",
    "Will Gain": "의지 획득",
    "All": "전체",
    "Use Elixir": "영약 사용",
    "Talk with Iari": "이아리와 대화하기",
    "Forest": "숲",
    "I don't play": "플레이하지 않음",
    "Pick Opposite": "반대 선택",
    "Let's play": "플레이하자",
    "Point (Exp)": "포인트 (경험치)",
    "Assign automatically": "자동 배정",
    "Available Habit\t\t: 20/30\nWhole habit\t\t\t: 15/35\nAutomatically used\t: 10\nManually used\t\t: 5": "사용 가능 습관\t\t: 20/30\n전체 습관\t\t\t: 15/35\n자동 사용\t: 10\n수동 사용\t\t: 5",
    "Assign manually": "수동 배정",
    "Talk with Lorem": "로렘과 대화하기",
    "Fallen Sister": "타락한 자매",
    "Statue of Muscle": "근육의 신상",
    "Upgrade Action": "업그레이드 행동",
    "Loop Action": "반복 행동",
    "Next Action": "다음 행동",
    "Instant Action": "즉시 행동",
    "Back": "뒤로",
    "Area": "지역",
    "Skill List": "스킬 목록",
    "Wrath Menu": "분노 메뉴",
    "Enter the Hermit Houset": "은둔자의 집에 들어가기",
    "Suppress the mark of the Goddess": "여신의 낙인 억누르기",
    "Current research : 6.77K  /  Total research : 1.15K": "현재 연구량 : 6.77K  /  전체 연구량 : 1.15K",
    "Total research drops : 1.15K": "전체 연구 획득량 : 1.15K",
    "Drop\n...\n...\n...": "드롭\n...\n...\n...",
    " No.001": " No.001",
    "Description\n...\n...\n2\n...\n...": "설명\n...\n...\n2\n...\n...",
    "Total defeats : 6.77K": "전체 처치 수 : 6.77K",
    "Import": "불러오기",
    "Habitat : Lostlorn Forest": "서식지 : 로스트론 숲",
    "Description": "설명",
    "Picture Menu": "그림 메뉴",
    "Silver Scale Dragon": "은비늘 용",
    "Delete": "삭제",
    "Export": "내보내기",
    "Thank you": "고마워",
    "Buy": "구매",
    "Fly away": "날아가기",
    "Show Mithril": "미스릴 표시",
    "HP": "HP",
    "Akashic Records": "아카식 레코드",
    "PDEF": "물리 방어",
    "MDEF": "마법 방어",
    "Hear her will": "그녀의 의지 듣기",
    "Hop": "이동",
    "Emerald": "에메랄드",
    "MATK": "마법 공격",
    "Sacred Ritual": "성스러운 의식",
    "To Pride": "오만으로",
    "You can reincarnate by resetting actions, rewards from actions, resources (except for inspiration and sin), rank, talent and routine.\n(Allies can be carried over.)\nReincarnation gives you some sins based on exp sum.\nSin has effects about multiplier of dark ritual and inspiration. You can buy some upgrades for sin.": "행동, 행동 보상, 자원(영감과 죄악 제외), 랭크, 재능, 루틴을 초기화하여 환생할 수 있습니다.\n(동료는 이어받을 수 있습니다.)\n환생하면 경험치 합계에 따라 죄악을 얻습니다.\n죄악은 어둠의 의식과 영감의 배율에 영향을 줍니다. 죄악으로 일부 강화를 구매할 수 있습니다.",
    "Reincarnation": "환생",
    "Total Exp : 152,649,378": "전체 경험치 : 152,649,378",
    "Exp : 3B\nYou'll get 2 sin.": "경험치 : 3B\n죄악 2개를 얻습니다.",
    "You'll get 6 sin.": "죄악 6개를 얻습니다.",
    "Willing to revenge": "복수의 의지",
    "Dark Ritual": "어둠의 의식",
    "Auto": "자동",
    "The Exp you have acquired can be used to raise your Rank in the Sacred Ritual.\nHigher Ranks will give you Inspiration to spend on new skills in Astral World, and extra Habit to raise skills in Routine.\nThe exp may be negative temporarily.": "획득한 경험치는 성스러운 의식의 랭크를 올리는 데 사용할 수 있습니다.\n높은 랭크에서는 아스트랄계의 새 스킬에 사용할 영감과 루틴 스킬을 올릴 추가 습관을 얻습니다.\n경험치는 일시적으로 음수가 될 수 있습니다.",
    "You can get some guide to show what choice is good for this chronicle.": "이 연대기에 어떤 선택이 좋은지 안내를 받을 수 있습니다.",
    "Total Exp : ": "전체 경험치 : ",
    "Detail": "상세",
    "You haven't chosen next chronicle.\nYou can't get any guide about the choice.\nBut you can do everything.\nFor core players.": "다음 연대기를 선택하지 않았습니다.\n선택에 대한 안내를 받을 수 없습니다.\n하지만 무엇이든 할 수 있습니다.\n숙련자를 위한 선택입니다.",
    "PATK": "물리 공격",
    "Aff": "속성",
    "Option A": "선택지 A",
    "Spirit Spring": "정령의 샘",
    "Current Template": "현재 템플릿",
    "Choose to go": "가기로 한다",
    "Refuse Payment": "지불을 거절한다",
    "Fix": "고정",
    "Enter mail address...": "이메일 주소 입력...",
    "Remember me": "로그인 정보 저장",
    "Remember me!": "로그인 정보 저장",
    "Are you really ok?": "정말 진행하시겠습니까?",
    "Equipment": "장비",
    "Add": "추가",
    "Remove": "제거",
    "Cook": "요리",
    "[ addtional effects ]": "[ 추가 효과 ]",
    "[ additional effects ]": "[ 추가 효과 ]",
    "[ additive effects ]": "[ 가산 효과 ]",
    "[ additional level up bonus ]": "[ 추가 레벨업 보너스 ]",
    "[ random addtional effects ]": "[ 무작위 추가 효과 ]",
    "<< unlock cost >>": "<< 해금 비용 >>",
    "<< quest information >>": "<< 퀘스트 정보 >>",
    "<< additional level up cost >>": "<< 보너스 레벨업 비용 >>",
    "Clearing that action locks this dungeon.": "해당 행동을 완료하면 이 던전이 잠깁니다.",
    "Privacy Policy": "개인정보 처리방침",
    "I have read and agreed to the Privacy Policy": "개인정보 처리방침을 읽었으며 이에 동의합니다",
    "View Privacy Policy": "개인정보 처리방침 보기",
    "Logout": "로그아웃",
    "中文": "한국어",
    "Sapphire Jewelry": "사파이어 장신구",
    "OK": "확인",
    "Hear her words": "그녀의 말을 듣기",
    "Pick flowers": "꽃 따기",
    "Spirit Mark": "정령의 표식",
    "Dev": "개발",
    "Enroll in the dormitories": "기숙사에 등록하기",
    "Hero of the Holy Sword": "성검의 영웅",
    "Not enough blood\nNot enough blood\nNot enough blood": "피가 부족합니다\n피가 부족합니다\n피가 부족합니다",
    "Liberators' base": "해방자의 거점",
    "Ruby": "루비",
    "Shortcut Template": "단축키 템플릿",
    "Effect": "효과",
    "Norn jumps between you": "노른이 당신들 사이를 뛰어다닙니다",
    "Report to the knights": "기사단에 보고하기",
    "For Justice": "정의를 위해",
    "- Plate -": "- 플레이트 -",
    "The Coming of the Godess": "여신의 강림",
    "[ Condition ]\nClear chronicle A\n\n[ Restriction ]\nStats x1/1000\n\n[ Reward ]\nBronze chest": "[ 조건 ]\n연대기 A 클리어\n\n[ 제한 ]\n능력치 x1/1000\n\n[ 보상 ]\n청동 상자",
    "Reserve": "예약",
    "Pride Menu": "오만 메뉴",
    "To Reincarnation": "환생으로",
    "Destiny hardmode #2": "운명 하드 모드 #2",
    "Selected": "선택됨",
    "Cancel": "취소",
    "Reserved": "예약됨",
    "Pride level effect :": "오만 레벨 효과 :",
    "Boat is attacked": "배가 공격받습니다",
    "Locket": "로켓",
    "Entrust the Holy Sword": "성검을 맡기기",
    "Talk with Norn": "노른과 대화하기",
    "Reset": "초기화",
    "Toppaz": "토파즈",
    "Thirst for Victory": "승리에 대한 갈망",
    "Default Skill": "기본 스킬",
    "Talk with Narvi": "나르비와 대화하기",
    "Father's Wishes": "아버지의 소망",
    "Choose a present": "선물 선택",
    "The Hanged Man": "매달린 사람",
    "A Group of Monsters": "몬스터 무리",
    "Item Request": "아이템 요청",
    "This can be purchased only once.": "한 번만 구매할 수 있습니다.",
    "Action": "행동력",
    "Envy Level": "질투 레벨",
    "Next strategy : ": "다음 전략 : ",
    "Total level multiplier : 100%": "전체 레벨 배율 : 100%",
    "Village": "마을",
    "Decide to help": "돕기로 한다",
    "Talk with Spearman": "창술사와 대화하기",
    "Thank you very much": "정말 고마워",
    "Demons are my enemies": "마족은 나의 적이다",
    "General": "일반",
    "Stats": "능력치",
    "Decide to stay": "남기로 한다",
    "Squad": "부대",
    "Add all": "모두 추가",
    " Hero": " 영웅",
    "Name": "이름",
    "Quest": "퀘스트",
    "Refresh": "새로고침",
    "Enter name...": "이름 입력...",
    "Name Edit": "이름 편집",
    "Cleared": "클리어됨",
    "Shop Menu": "상점 메뉴",
    "Crimson necklace": "진홍 목걸이",
    "Starter Pack!": "스타터 팩!",
    "Graduate": "졸업",
    "Leave the village together": "마을을 함께 떠나기",
    "Stop Norn": "노른을 막기",
    "Talk with Demon King": "마왕과 대화하기",
    "A girl is crying": "소녀가 울고 있습니다",
    "Filter": "필터",
    "Cost": "비용",
    "Tarot": "타로",
    "Stress :": "스트레스 :",
    "Additional Effect": "추가 효과",
    "List of Backers": "후원자 목록",
    "The Advent of Strife": "분쟁의 도래",
    "Willing Revenge": "복수의 의지",
    "Flip Tier2": "티어 2 전환",
    "Menia's Diary": "메니아의 일기",
    "Root Magic": "근원 마법",
    "Forge / Bonus Lv": "제련 / 보너스 레벨",
    "Add Effects": "효과 추가",
    "Mana Crystal :": "마나 결정 :",
    "Mana Shard :": "마나 조각 :",
    "Current Gold : ": "현재 골드 : ",
    "Lv ( ExpLv + BonusLv )": "레벨 ( 경험치 레벨 + 보너스 레벨 )",
    "Put in": "넣기",
    "Forge": "제련",
    "Automation slot : 3 / 5": "자동화 슬롯 : 3 / 5",
    "Quit Game": "게임 종료",
    "Ratio": "비율",
    "Remember me!": "기억해줘!",
    "Accept training": "훈련을 받아들인다",
    "Report to authorities": "당국에 신고하기",
    "Investigate with the knights": "기사단과 조사하기",
    "Teddy bear": "곰 인형",
    "Each Feeling": "각각의 감정",
    "Father's Grave": "아버지의 무덤",
    "Smith's Village": "대장장이의 마을",
    "Elemental Master": "원소의 달인",
    "Talk with Sister": "자매와 대화하기",
    "Family Photo": "가족사진",
    "Request Payment": "대금 요구하기",
    "Personality": "성격",
    "- Ingredients setting -": "- 재료 설정 -",
    "Auto (99/99)": "자동 (99/99)",
    "Hidden Island": "숨겨진 섬",
    "Clear": "지우기",
    "Input passive skill...": "패시브 스킬 입력...",
    "Disabled in options": "옵션에서 비활성화됨",
    "Input name or effects...": "이름 또는 효과 입력...",
    "Party": "파티",
    "Edit filtering": "필터 편집",
    "Character Name": "캐릭터 이름",
    "Equipment Name": "장비 이름",
    "You\'ll replace \"IV. Yellow Orb\".\nYou\'ll obtain \"Yelllow dust\" : 30.": "\"IV. 노란 오브\"를 교체합니다.\n\"노란 가루\" 30개를 획득합니다.",
    "Academic City": "학원 도시",
    "Go to smith's village": "대장장이의 마을로 가기",
    "Final blow": "필살의 일격",
    "Low cpu mode": "저사양 모드",
    "Spirit Shrine": "정령의 신전",
    "Use Potion": "물약 사용",
    "Dusts": "가루",
    "Destroy the hideout": "은신처 파괴하기",
    "Auto Deal": "자동 거래",
    "Announce": "공지",
    "Interval": "간격",
    "Avatar of Strife": "분쟁의 화신",
    "Wrath Point (exp)": "분노 포인트 (경험치)",
    "Multiplier :": "배율 :",
    "Desire :": "욕망 :",
    "Slime": "슬라임",
    "Ruby :": "루비 :",
    "Set off": "출발",
    "Skill Filter": "스킬 필터",
    "For the sake of the world": "세상을 위해",
    "Ruins": "폐허",
    "The Sister died": "자매가 죽었습니다",
    "Envy": "질투",
    "Powder Inventory": "가루 인벤토리",
    "Upgrade each Passive Skills.": "모든 패시브 스킬 강화.",
    "Secondary Equipment Generator :": "보조 장비 생성기 :",
    "Use Powder+": "가루+ 사용",
    "Upgrade (use powder)": "강화 (가루 사용)",
    "Inventory": "인벤토리",
    "Factors for a new story": "새로운 이야기의 요소",
    "Finished Searching": "검색 완료",
    "Hint": "힌트",
    "Avatar of the Goddess": "여신의 화신",
    "Preferred Skill": "선호 스킬",
    "Decline training": "훈련을 거절한다",
    "Title": "칭호",
    "Title List": "칭호 목록",
    "Holy Sword": "성검",
    "Quit": "종료",
    "Wrath Point+": "분노 포인트+",
    "Orphanage": "고아원",
    "Reset password": "비밀번호 재설정",
    "Start Screen": "시작 화면",
    "Cloud Save": "클라우드 저장",
    "Announcements": "공지사항",
    "Verify account": "계정 인증",
    "Login to save": "로그인하여 저장",
    "Local Save": "로컬 저장",
    "Cache Save": "캐시 저장",
    "Delete account": "계정 삭제",
    "Exp": "경험치",
    "Go to the Spirit Spring": "정령의 샘으로 가기",
    "Skip": "건너뛰기",
    "Sloth Start :": "게으름 시작 :",
    "Other Queue": "기타 대기열",
    "The Sister went to sleep": "자매가 잠들었습니다",
    "Execute": "실행",
    "Destroyed": "파괴됨",
    "Skill Type": "스킬 유형",
    "Talk with Girl": "소녀와 대화하기",
    "Auto Level Up : 3 / 5": "자동 레벨업 : 3 / 5",
    "Summon": "소환",
    "Auto Summon : 3 / 5": "자동 소환 : 3 / 5",
    "Ally Level Up": "동료 레벨업",
    "Tarot Deck (0/10)": "타로 덱 (0/10)",
    "Announce section": "공지 섹션",
    "Talk with the Mayor": "시장과 대화하기",
    "Filled with Emptiness": "공허로 가득 참",
    "Click to exit Low cpu mode": "클릭하여 저사양 모드 종료",
    "Seal the Mark": "표식 봉인",
    "Artificial Arm": "의수",
    "Arrived in the cave": "동굴에 도착했습니다",
    "Smash": "분쇄",
    "Attack Formation": "공격 진형",
    "Bandit note 2": "도적의 쪽지 2",
    "Satiety :": "포만도 :",
    "- List of Backers -": "- 후원자 목록 -",
    "Wait for the Knights": "기사단을 기다리기",
    "Element": "원소",
    "Awards Ceremony": "시상식",
    "Ask him to accompany you": "동행을 부탁하기",
    "Talk with Sigurd": "시구르드와 대화하기",
    "Rusty sword": "녹슨 검",
    "The power of light spirits": "빛의 정령의 힘",
    "Gluttony": "폭식",
    "Punish the bullies": "괴롭히는 자들을 벌하기",
    "Story Menu": "스토리 메뉴",
    "Escape": "탈출",
    "Leave the village alone": "마을을 혼자 떠나기",
    "Kraken is defeated": "크라켄이 쓰러졌습니다",
    "It's Destiny": "운명입니다",
    "Give up": "포기",
    "Take over the hideout": "은신처를 접수하기",
    "A Moment of Peace": "잠깐의 평화",
    "Lakeside ruins": "호숫가 폐허",
    "The End of Revenge": "복수의 끝",
    "Talk with Swift Spearman": "신속의 창술사와 대화하기",
    "Reward Code": "보상 코드",
    "-Alchemical Pot -": "- 연금 솥 -",
    "Talk with Spirit King": "정령왕과 대화하기",
    "Demon King is Dead": "마왕이 죽었습니다",
    "Change Title": "칭호 변경",
    "Title : Hero of Godnyan": "칭호 : 갓냥의 영웅",
    "PassiveSkill": "패시브 스킬",
    "Party Menu": "파티 메뉴",
    "[Base Status]": "[기본 능력치]",
    "Routine Menu": "일과 메뉴",
    "Get out of my way!!!": "내 앞에서 비켜!!!",
}


def patch_m_name(raw: bytes, replacement: str) -> bytes:
    # MonoBehaviour has the common m_Name string at this fixed location for
    # this Unity version. The string is 4-byte aligned before custom fields.
    if len(raw) < 92:
        return raw
    length = struct.unpack_from("<I", raw, 88)[0]
    end = 92 + length
    if length > 4096 or end > len(raw):
        return raw
    try:
        current = raw[92:end].decode("utf-8")
    except UnicodeDecodeError:
        return raw
    if current != replacement:
        encoded = replacement.encode("utf-8")
        padding = b"\0" * ((-len(encoded)) % 4)
        raw = raw[:88] + struct.pack("<I", len(encoded)) + encoded + padding + raw[(end + 3) & ~3 :]
    return raw


def patch_file(environment, output: Path, save: bool = True) -> tuple[int, list[str]]:
    changed = 0
    missing: list[str] = []
    for assets_file in environment.files.values():
        for reader in assets_file.objects.values():
            if reader.type.name != "MonoBehaviour":
                continue
            raw = reader.get_raw_data()
            if len(raw) < 92:
                continue
            length = struct.unpack_from("<I", raw, 88)[0]
            end = 92 + length
            if length > 4096 or end > len(raw):
                continue
            try:
                current = raw[92:end].decode("utf-8")
            except UnicodeDecodeError:
                continue
            replacement = KO.get(current)
            if replacement is None or replacement == current:
                continue
            reader.set_raw_data(patch_m_name(raw, replacement))
            changed += 1
    if save:
        output.parent.mkdir(parents=True, exist_ok=True)
        environment.save(out_path=str(output.parent))
        generated = output.parent / next(iter(environment.files)).split("/")[-1]
        if generated != output and generated.exists():
            generated.replace(output)
    return changed, missing


def patch_party_header_layout(environment) -> int:
    """Keep the mobile party stat headers compact and on one line."""
    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TextMeshProUGUI")
    node = TypeTreeNode.from_list(
        [{**item.__dict__, "m_ByteSize": 0, "m_Version": 0} for item in nodes]
    )

    # These are the PartyLabelCanvas headers in level1. The row prefab and all
    # other screens are intentionally left untouched.
    header_objects = {
        1745: "이름",
        2420: "레벨",
        2639: "HP",
        2827: "물·공",
        2570: "물·방",
        2630: "마·공",
        2916: "마·방",
    }
    changed = 0
    objects = {reader.path_id: reader for reader in environment.objects}
    for game_object_id in header_objects:
        game_object = objects[game_object_id].read()
        for pair in game_object.m_Component:
            component = objects.get(pair.component.path_id)
            if component is None or component.type.name != "MonoBehaviour":
                continue
            try:
                data = component.parse_as_dict(node=node, check_read=False)
            except Exception:
                continue
            if data.get("m_text") not in {
                "HP", "체력",
                "이름", "레벨",
                "PATK", "PDEF", "MATK", "MDEF",
                "물리 공격", "물리 방어", "마법 공격", "마법 방어",
                "물리\n공격", "물리\n방어", "마법\n공격", "마법\n방어",
                "물·공", "물·방", "마·공", "마·방",
            }:
                continue
            data["m_text"] = header_objects[game_object_id]
            data["m_enableAutoSizing"] = 0
            # Match the established Name/Level/HP header size across the
            # complete mobile status-header row.
            data["m_fontSize"] = 12.0
            data["m_fontSizeBase"] = 12.0
            data["m_lineSpacing"] = -2.0
            data["m_TextWrappingMode"] = 1
            component.save_typetree(data, nodes=node)
            changed += 1
            break
    return changed


def patch_party_header_positions(environment) -> int:
    """Align static headers with the mobile party-row cell centers."""
    # The mobile headers use the current mobile row geometry. Name and Level
    # share one background, so Level is placed from
    # the virtual boundary immediately before the rendered level value. The
    # header parent is offset from the row parent; these are header-local
    # positions, not screenshot pixels.
    mobile_status_headers = {
        7763: -100.0,  # Name
        8860: 28.0,    # Level, measured against the rendered level-value cell
        # Mobile status cells are 47 units wide. Use equal 47-unit steps so
        # each header is centered in its cell, rather than following the
        # right-aligned numeric value inside that cell. The final +2-unit
        # offset removes the measured r8 residual of 4-6 rendered pixels.
        8364: 58.0,    # HP
        9024: 105.0,   # PATK / 물·공
        7064: 152.0,   # PDEF / 물·방
        8615: 199.0,   # MATK / 마·공
        8778: 246.0,   # MDEF / 마·방
    }
    # Skill headers use a separate level1 parent and must not share the
    # general-stat header positions. These mobile values place DefaultSkill
    # and PreferredSkill over the corresponding runtime cells.
    mobile_skill_headers = {
        6170: -100.0,  # Name
        8832: 98.0,    # Default Skill
        6293: 214.0,   # Preferred Skill
    }
    target_positions = {**mobile_status_headers, **mobile_skill_headers}
    objects = {reader.path_id: reader for reader in environment.objects}
    changed = 0
    for path_id, x_position in target_positions.items():
        reader = objects[path_id]
        data = reader.read()
        data.m_AnchoredPosition.x = x_position
        reader.save_typetree(data)
        changed += 1
    return changed


def main() -> None:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    level0_env = UnityPy.load(str(DATA_ROOT / "level0"))
    level0_source = DATA_ROOT / "level0"
    level0_output = OUTPUT_ROOT / "level0"
    count0, _ = patch_file(level0_env, level0_output)
    # The latest release may already contain the fixed level0 strings. UnityPy
    # does not emit an output file when no object changed, but the assembler
    # still needs level0 in the fresh scene-patch directory.
    if not level0_output.exists():
        shutil.copy2(level0_source, level0_output)

    level1_env = UnityPy.load(str(ANALYSIS_ROOT / "level1.assets"))
    level1_full = OUTPUT_ROOT / "level1.assets"
    count1, _ = patch_file(level1_env, level1_full, save=False)
    header_count = patch_party_header_layout(level1_env)
    position_count = patch_party_header_positions(level1_env)
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    level1_env.save(out_path=str(OUTPUT_ROOT))
    generated = OUTPUT_ROOT / next(iter(level1_env.files)).split("/")[-1]
    if generated != level1_full and generated.exists():
        generated.replace(level1_full)

    sizes = [
        (DATA_ROOT / "level1.split0").stat().st_size,
        (DATA_ROOT / "level1.split1").stat().st_size,
    ]
    data = level1_full.read_bytes()
    start = 0
    for index, size in enumerate(sizes):
        (OUTPUT_ROOT / f"level1.split{index}").write_bytes(data[start : start + size])
        start += size
    (OUTPUT_ROOT / "level1.split2").write_bytes(data[start:])
    level1_full.unlink()
    print(f"patched level0 m_Name fields: {count0}")
    print(f"patched level1 m_Name fields: {count1}")
    print(f"patched party header layouts: {header_count}")
    print(f"aligned party header positions: {position_count}")
    print(f"level1 output bytes: {len(data)}")


if __name__ == "__main__":
    main()
