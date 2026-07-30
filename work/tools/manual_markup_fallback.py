#!/usr/bin/env python3
"""Manually restore markup for the small set of rows the model could not mark."""

from __future__ import annotations

import csv
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[2]
MACHINE = WORKSPACE / "work/translation/markup-translation-machine.csv"


FALLBACKS = {
    "movement|description": (
        '<i>"어디로 갈지는 당신의 자유"</i>\n'
        "'이동력'은 학술 도시의 시설을 해제하는 데 필요한 자원입니다. "
        "이동력을 얻을 수 있는 방법은 한정되어 있습니다. 현명하게 사용하여 시설을 해제하세요."
    ),
    "shortcutTemplate|description": (
        "단축키 슬롯을 저장할 수 있는 템플릿입니다.\n"
        "<color=#FF4646>[참고]\n"
        "- 단축키 슬롯 자체가 아닙니다.\n"
        "- 단축키 템플릿 불러오기 기능은 등록된 모든 단축키를 한 번에 실행하는 기능이 아니라, "
        "저장된 단축키 슬롯을 현재 단축키 슬롯에 불러오는 기능입니다. </color>"
    ),
    "LastLoginOther_SaveAvailable|name": (
        "플레이어 이름: {0}\n총 플레이 시간: {1}\n마지막 플레이: {2}\n"
        "<color=#FF4646>* 자동 저장 데이터가 덮어씌워집니다.</color>"
    ),
    "NewGameConfirmationAfterSecond_Save|name": (
        "정말 처음부터 시작하시겠습니까?\n<color=#FF4646>* 자동 저장 데이터가 덮어씌워집니다.</color>"
    ),
    "OtherLoadConfirmation_Save|name": "게임을 불러오시겠습니까?\n<color=#FF4646>* 자동 저장이 덮어씌워집니다.</color>",
    "LoadFromFilePopUp_Save|name": "세이브 파일에서 불러오기\n<color=#FF4646>* 자동 저장 데이터가 덮어씌워집니다.</color>",
    "LastLoginBackup_SaveInavailable|name": (
        "백업은 게임 크래시 등 자동 저장이 실패하는 상황에 대비하기 위한 기능입니다.\n"
        "문제가 없다면 화면 중앙의 '클릭하여 시작'을 선택하여 자동 저장된 지점에서 게임을 시작하세요.\n"
        "백업은 게임 실행 중 10분마다 자동으로 이루어집니다.\n\n"
        "플레이어 이름: {0}\n총 플레이 시간: {1}\n마지막 플레이: {2}\n"
        "<color=#FF4646>* 자동 저장이 덮어씌워집니다.</color>"
    ),
    "LongestBackup|name": (
        "백업은 게임 크래시 등 자동 저장이 실패하는 상황에 대비하기 위한 기능입니다.\n"
        "문제가 없다면 화면 중앙의 '클릭하여 시작'을 선택하여 자동 저장된 지점에서 게임을 시작하세요.\n"
        "백업은 게임 실행 중 10분마다 자동으로 이루어집니다.\n"
        "가장 긴 백업은 총 플레이 시간이 가장 긴 경우에만 갱신됩니다.\n\n"
        "플레이어 이름: {0}\n총 플레이 시간: {1}\n마지막 플레이: {2}\n"
        "<color=#FF4646>* 자동 저장이 덮어씌워집니다.</color>"
    ),
    "introduction_instant|name": (
        '<i>"즉시 행동"</i>란에서 <i>"동기 부여!"</i>를 클릭(또는 탭)하여 '
        '<i>"행동"</i> 점수를 소모하고 <i>"운명"</i>을 획득하세요.'
    ),
    "introduction_loop|name": (
        '<i>"순환 행동"</i>란의 <i>"휴식"</i>을 클릭(또는 탭)하여 행동 점수를 지속해서 회복하세요. '
        '<i>"동기 부여!"</i>를 다시 클릭해도 <i>"휴식"</i>은 선택된 상태로 유지됩니다.'
    ),
    "introduction_instant2|name": '좋습니다! 계속해서 <i>"동기 부여!"</i>를 사용해 봅시다.',
    "introduction_upgrade|name": (
        '<i>"업그레이드 행동"</i>란에서 <i>"아버지와 대화"</i>를 선택하세요.\n\n'
        "업그레이드 행동은 스토리를 진행하기 위한 열쇠입니다."
    ),
    "introduction_next|name": (
        '<i>"다음 행동"</i>은 스토리라인에 특히 큰 영향을 미치는 일종의 업그레이드 행동입니다.\n\n'
        '막히는 부분이 있다면 클리어하지 않은 <i>"업그레이드 행동"</i>이나 '
        '<i>"다음 행동"</i>이 있는지 확인해 보세요.'
    ),
    "writingAboutDarkRitual|description": (
        '<i>"강해지고 싶다면 가능한 한 이 의식을 거행하도록 해라. 의식 직후의 무력감은 일시적일 뿐이다."</i>\n'
        "어둠의 마법진을 발견한 동굴 벽면에는 마치 무언가로 악착같이 파낸 듯한 글귀가 남아 있었다."
    ),
    "A1EventE3|description": (
        '사람들은 마족이 작은 마을을 습격해 사람들을 납치하는 것에 공포를 느낍니다. '
        '<i>"말 안 들으면 마족이 잡아간다!"</i> 부모님께 이런 말을 들어본 적이 있겠지요?'
    ),
}


def main() -> None:
    with MACHINE.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        headers = list(reader.fieldnames or [])
    changed = 0
    for row in rows:
        key = f"{row.get('key', '')}|{row.get('field', '')}"
        value = FALLBACKS.get(key)
        if value is not None and not row.get("ko", "").strip():
            row["ko"] = value
            changed += 1
    missing = sorted(key for key in FALLBACKS if not any(f"{r.get('key', '')}|{r.get('field', '')}" == key and r.get("ko", "").strip() for r in rows))
    if missing:
        raise SystemExit(f"fallback targets missing: {', '.join(missing)}")
    with MACHINE.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    print(f"manual_markup_fallbacks={changed} output={MACHINE}")


if __name__ == "__main__":
    main()
