#!/usr/bin/env python3
"""Repair literal angle-bracket labels and formula rows in the Korean draft."""

from __future__ import annotations

import csv
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[2]
INPUT = WORKSPACE / "work/translation/translation_workbook.draft-ko.csv"
OUTPUT = WORKSPACE / "work/translation/translation_workbook.draft-ko.repaired.csv"


LABELS = {
    "costLabel": "<< 비용 >>",
    "progressCost": "<< 진행 비용/s >>",
    "require_label": "<< 조건 >>",
    "level_up_cost_label": "<< 레벨 업 비용 >>",
    "unlock_cost_label": "<< 해금 비용 >>",
    "first_clear_bonus_label": "<< 최초 클리어 보너스 >>",
    "each_clear_bonus_label": "<< 클리어 보너스(최대 5회) >>",
    "complete_bonus_label": "<< 완료 보너스 >>",
    "forge_cost_label": "<< 제련 비용 >>",
    "cost_per_hour_label": "<< 시간당 비용 >>",
    "bonus_per_hour_label": "<< 시간당 보너스 >>",
    "SummonCostAlly": "<< 소환 비용 >>",
    "SummonCostAllyNotCompleted": "<< 소환 비용(+{0}) >>",
    "PhysicalCostAlly": "<< 물리 레벨 업 비용 >>",
    "PhysicalCostAllyNotCompleted": "<< 물리 레벨 업 비용(+{0}) >>",
    "MagicalCostAlly": "<< 마법 레벨 업 비용 >>",
    "MagicalCostAllyNotCompleted": "<< 마법 레벨 업 비용(+{0}) >>",
    "SpecialCostAlly": "<< 특수 레벨 업 비용 >>",
    "SpecialCostAllyNotCompleted": "<< 특수 레벨 업 비용(+{0}) >>",
    "LevelUpCost_Label": "<< 레벨 업 비용 (+{0}) >>",
}


FORMULAS = {
    "gluttony_formula": (
        "[ 어둠의 의식 배율 공식 ]\n\n"
        "0.1 * [ Min(현재 포만감, 최대 포만감) + √(현재 포만감 - 최대 포만감) ]\n\n"
        "[ 어둠의 의식 배율이 1000 이하일 때의 죄악 배율 공식 ]\n\n"
        "1 + (([어둠의 의식 배율] * 0.25) / 100)\n\n"
        "[ 어둠의 의식 배율이 1000을 초과할 때의 죄악 배율 ]\n\n"
        "1 + (0.5 * [어둠의 의식 배율] ^ 0.233)"
    ),
    "greed_formula": (
        "[ 어둠의 의식 배율 ]\n\n"
        "0.001 * (현재 갈망) * (최대 갈망)\n\n"
        "[ 어둠의 의식 배율이 1000 이하일 때의 죄악 배율 ]\n\n"
        "1 + {[(어둠의 의식 배율) * 0.25] / 100}\n\n\n"
        "[ 어둠의 의식 배율이 1000을 초과할 때의 죄악 배율 ]\n\n"
        "1 + [0.5 * (어둠의 의식 배율) ^ 0.233]"
    ),
    "envy_formula": (
        "[ 죄악 드랍 확률 배율 ]\n\n\n"
        "(경험치 계수) * (시간 계수)\n\n\n"
        "[ 경험치 계수 ]\n\n"
        "Log[(총 경험치 / 10000000), 2]\n\n\n"
        "[ 시간 계수 ]\n"
        "10 * (마지막 환생 이후 경과 시간(초)) / 864000) "
        "(마지막 환생 이후 경과 시간(초) < 864000)\n"
        "10 + Log(마지막 환생 이후 경과 시간(초) / 864000, 3) "
        "(마지막 환생 이후 경과 시간(초) >= 864000)\n\n"
        "[ 질투 레벨 업 비용 ]\n"
        "불만 = 1, 1.1, 1.2, 1.3 ....\n"
        "(2회차 이후 루틴은 처음에 불만 10이 필요합니다)\n\n"
        "[ 속도에 대한 질투 레벨 배율 ]\n"
        "210%, 441%, 926.1%, 1944.81% ....\n\n"
        "[ 전략 속도 배율 ]\n"
        "(속도 배율) = \n"
        "1 + (마지막 어둠의 의식 이후 경과 시간(초) / 3600) "
        "(마지막 어둠의 의식 이후 경과 시간(초) <= 36000)\n"
        "10 + (((마지막 어둠의 의식 이후 경과 시간(초) - 32400) / 3600)^0.4) "
        "(마지막 어둠의 의식 이후 경과 시간(초) > 36000)"
    ),
}


def main() -> None:
    with INPUT.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        headers = list(reader.fieldnames or [])

    changed = 0
    changed_keys: set[str] = set()
    for row in rows:
        key = row.get("key", "")
        if key in LABELS and row.get("field") == "name":
            row["ko"] = LABELS[key]
            changed += 1
            changed_keys.add(key)
        elif key in FORMULAS and row.get("field") == "Explanation":
            row["ko"] = FORMULAS[key]
            changed += 1
            changed_keys.add(key)

    expected = set(LABELS) | set(FORMULAS)
    missing = expected - changed_keys
    if missing:
        raise SystemExit(f"repair targets not found: {', '.join(sorted(missing))}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    print(f"repaired={changed} output={OUTPUT}")


if __name__ == "__main__":
    main()
