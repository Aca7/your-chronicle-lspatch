#!/usr/bin/env python3
"""Apply only reviewed, row-scoped typo/residue corrections to the workbook."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "work/translation/translation_workbook.apply-ko.csv"
OUTPUT = ROOT / "work/translation/translation_workbook.apply-ko.corrected.csv"
LOG = ROOT / "work/translation/confirmed_text_corrections.csv"


# Every replacement is scoped to a source row and field. This prevents a
# Korean word such as "장기" (which is valid in "장기말" and queue names)
# from being replaced globally.
TARGETS = [
    ("other/YC_HelpSection.csv", "7", "dungeon", "Explanation", "아동료", "동료", "명백한 오탈자"),
    ("translation/Translation_Other_Name.csv", "364", "Sneak", "name", "은신", "잠입", "원문의 잠입 기능을 살린 모바일 던전 진입 버튼"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3774", "talkNornC7", "name", "노르n과 대화 1/3", "노른과 대화하기 1/3", "혼합 문자 오염 및 액션명 표기 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3218", "A13AfterCompetition_GB1", "name", "와이즈그ローブ와 대화하기", "와이즈그로브와 대화하기", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3228", "A13ThankYou_T", "name", "와이즈그ローブ와 대화하기 1/2", "와이즈그로브와 대화하기 1/2", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3229", "A13ThankYou_T", "name", "와이즈그ローブ와 대화하기 2/2", "와이즈그로브와 대화하기 2/2", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3235", "A13CreatePlate2", "name", "와이즈그ローブ", "와이즈그로브", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3239", "A13CreatePlate4", "name", "와이즈그ローブ", "와이즈그로브", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3232", "A13ThankYou_C", "name", "엘이シア와 대화하기 1/2", "엘이시아와 대화하기 1/2", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3233", "A13ThankYou_C", "name", "엘이シア와 대화하기 2/2", "엘이시아와 대화하기 2/2", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2253", "A11EventU1", "name", "시장の日記 8/8", "시장의 일기 8/8", "일본어 문자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1026", "tournament1win4", "name", "エギルと話す 4/4", "에길과 대화하기 4/4", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2630", "C6TalkSigurdB5", "name", "シグルズと話す 2/6", "시구르드와 대화하기 2/6", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2631", "C6TalkSigurdB5", "name", "シグルズと話す 3/6", "시구르드와 대화하기 3/6", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2632", "C6TalkSigurdB5", "name", "シグルズと話す 4/6", "시구르드와 대화하기 4/6", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2633", "C6TalkSigurdB5", "name", "シグルズと話す 5/6", "시구르드와 대화하기 5/6", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2634", "C6TalkSigurdB5", "name", "シグルズと話す 6/6", "시구르드와 대화하기 6/6", "일본어 문장 잔류"),
    ("translation/Translation_Title_Name.csv", "10", "desertGuardian", "name", "사막의 守護者", "사막의 수호자", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3837", "collectorRewardD", "name", "來世でも覚えていられるほど頑張って訓練しろ", "다음 생에도 기억할 수 있을 만큼 열심히 훈련해라", "한자 문장 잔류"),
    ("translation/Translation_Dungeon_BattleLog.csv", "55", "BreakMiasmaWall_sentence", "name", "성스러운 공격으로 인해 瘴氣(장기)의 벽이 흩어졌습니다!", "성스러운 공격으로 인해 마기의 벽이 흩어졌습니다!", "Miasma 용어 및 한자 잔류"),
    ("translation/Translation_Dungeon_BattleLog.csv", "56", "DoomCount3_sentence", "name", "타락한 거대 새의 주위로 瘴氣의 소용돌이가 모여들기 시작했다...", "타락한 거대 새의 주위로 마기의 소용돌이가 모여들기 시작했다...", "Miasma 용어 및 한자 잔류"),
    ("translation/Translation_Dungeon_BattleLog.csv", "58", "DoomCount1_sentence", "name", "타락한 거대 새가 힘차게 날개를 퍼덕이며 모든 장기를 뿜어냈다.", "타락한 거대 새가 힘차게 날개를 퍼덕이며 모든 마기를 뿜어냈다.", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_BattleLog.csv", "60", "MiasmaOfDeath_sentence", "name", "여신의 축복이 치명적인 장기를 무효화하며 증발해 버렸다!", "여신의 축복이 치명적인 마기를 무효화하며 증발해 버렸다!", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_DungeonName.csv", "31", "A11Dungeon2", "description", "늪지대의 깊은 곳은 독과 瘴気(장기)로 가득 차 있습니다. 장기 너머에서 당신을 갈구하는 거대한 존재의 기운이 느껴집니다.", "늪지대의 깊은 곳은 독과 마기로 가득 차 있습니다. 마기 너머에서 당신을 갈구하는 거대한 존재의 기운이 느껴집니다.", "Miasma 용어 및 한자 잔류"),
    ("translation/Translation_Dungeon_EnemyName.csv", "174", "corruptedGreatBird", "description", "장기를 뿜어내는 치명적인 새. 상황을 가리지 않고 모든 생명체를 공격한다. 계속해서 마물을 삼키며 힘을 불려나가고 있다.", "마기를 뿜어내는 치명적인 새. 상황을 가리지 않고 모든 생명체를 공격한다. 계속해서 마물을 삼키며 힘을 불려나가고 있다.", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_EnemyName.csv", "175", "corruptedGreatBirdB", "description", "장기를 뿜어내는 치명적인 새. 상황을 가리지 않고 모든 생명체를 공격한다. 계속해서 마물을 삼키며 힘을 불려나가고 있다.", "마기를 뿜어내는 치명적인 새. 상황을 가리지 않고 모든 생명체를 공격한다. 계속해서 마물을 삼키며 힘을 불려나가고 있다.", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_EnemySkillName.csv", "181", "MiasmaWall", "name", "장기의 장벽", "마기의 장벽", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_EnemySkillName.csv", "185", "MiasmaBullet", "name", "장기 탄환", "마기 탄환", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_EnemySkillName.csv", "187", "MiasmaOfDeath", "name", "죽음의 장기", "죽음의 마기", "Miasma 오역 용어 보정"),
    ("translation/Translation_Dungeon_SentenceOnUnlock.csv", "30", "A11Dungeon3_Unlock", "description", "독기와 장마가 감돌고 있다. 둥지의 주인이 아직 하늘을 날다 돌아오지 않은 모양이다.", "마기가 감돌고 있다. 둥지의 주인이 아직 하늘을 날다 돌아오지 않은 모양이다.", "Miasma 오역 용어 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2166", "A11EventCommonL1", "description", "독늪의 새는 장기를 뿜어내고 있다. 장기를 두른 공격은 인간에게 맹독이다. 공격을 받은 조사원이 사망했다.", "독늪의 새는 마기를 뿜어내고 있다. 마기를 두른 공격은 인간에게 맹독이다. 공격을 받은 조사원이 사망했다.", "Miasma 오역 용어 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2168", "A11EventCommonL1", "description", "치료원의 의사에게 부탁해 장기 연구를 진행했다. 한 가지 결과를 알아냈다. '여신의 축복'이라 불리는 약이라면 치료가 가능하다고 한다.", "치료원의 의사에게 부탁해 마기 연구를 진행했다. 한 가지 결과를 알아냈다. '여신의 축복'이라 불리는 약이라면 치료가 가능하다고 한다.", "Miasma 오역 용어 보정"),
    ("other/YC_AnnounceSection.csv", "5", "version2", "Explanation", "클라우드 저장 (베ータ) [모든 플랫폼]", "클라우드 저장 (베타) [모든 플랫폼]", "가타카나 잔류"),
    ("other/yc_version_list.csv", "87", "1.9.0.4", "name", "- [ 수정 ] 傲慢 \"付加効果なんていらない\" 관련 수정", "- [ 수정 ] 오만 \"추가 효과 따위는 필요 없어\" 관련 수정", "일본어 문장 잔류"),
    ("translation/Translation_Dungeon_AllyName.csv", "39", "blackInsect", "name", "블랙 인세クト", "블랙 인섹트", "가타카나 잔류"),
    ("translation/Translation_Dungeon_AllyName.csv", "93", "treeGolem", "description", "그리폰의 서식지 근처에 사는 마물들은 왠지 의상(擬態)에 능숙한 것 같다. 거목 골렘과 트런트, 그리고 평범한 나무를 나란히 두고 봐도... 도무지 어느 게 뭔지 알 수가 없다!", "그리폰의 서식지 근처에 사는 마물들은 왠지 의태에 능숙한 것 같다. 거목 골렘과 트런트, 그리고 평범한 나무를 나란히 두고 봐도... 도무지 어느 게 뭔지 알 수가 없다!", "한자 잔류 및 용어 보정"),
    ("translation/Translation_Dungeon_EnemyName.csv", "128", "scarletDragonB", "description", "심홍색 신체에서 열기를 내뿜어 모든 공격에 灼熱(작열) 효과를 부여합니다.", "심홍색 신체에서 열기를 내뿜어 모든 공격에 작열 효과를 부여합니다.", "한자 잔류"),
    ("translation/Translation_Dungeon_EnemySkillName.csv", "242", "GigantPress", "name", "기가ント 프레스", "기간트 프레스", "가타카나 잔류"),
    ("translation/Translation_Instant_Action_Name.csv", "157", "virtue", "name", "선(善) 최대치+", "선 최대치+", "한자 주석 잔류"),
    ("translation/Translation_Instant_Action_Name.csv", "158", "evil", "name", "악(惡) 최대치+", "악 최대치+", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "22", "ill_get_you_for_this", "name", "고소(苦笑)와 다짐", "날 기억해!", "원문과 무관한 잔류·오역 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "205", "speechPrincipalTamerB", "description", "여러분은 마물을 어떻게 생각하십니까? 사악한 敵입니까? 아니면 좋은 이웃입니까? 세간의 인식은 사람을 습격하는 끔찍한 존재라고들 하지만...", "여러분은 마물을 어떻게 생각하십니까? 사악한 적입니까? 아니면 좋은 이웃입니까? 세간의 인식은 사람을 습격하는 끔찍한 존재라고들 하지만...", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "767", "A6EventD3", "description", "사념이 됨으로써 타인은 우리를 관측할 수 없게 된다. 그,それでいいじゃないか (그것으로 된 것이 아닌가). 그 누구도 우리의 마음의 평온을 빼앗아 갈 수 없다.", "사념이 됨으로써 타인은 우리를 관측할 수 없게 된다. 그, 그것으로 된 것이 아닌가. 그 누구도 우리의 마음의 평온을 빼앗아 갈 수 없다.", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "813", "A8EventR8", "description", "성수를 복용하면 독안개에 대항할 수 있다고 합니다. 그리고 마침 그 대蛇에 도전했던 파티가 여관에 머물고 있으니, 그들에게 이야기를 들어보면 공략의 실마리가 될지도 모릅니다. 부디 조심하십시오.", "성수를 복용하면 독안개에 대항할 수 있다고 합니다. 그리고 마침 그 뱀에 도전했던 파티가 여관에 머물고 있으니, 그들에게 이야기를 들어보면 공략의 실마리가 될지도 모릅니다. 부디 조심하십시오.", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "857", "A8EventM4", "description", "오ぉ! 고대 문명의 희귀 금속이잖아! 이렇게 가슴 뛰는 물건을 보는 건 정말 오랜만이군.", "오! 고대 문명의 희귀 금속이잖아! 이렇게 가슴 뛰는 물건을 보는 건 정말 오랜만이군.", "가타카나 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1046", "tournament6win4", "description", "당신의 얼굴은 기억해 뒀습니다. 기사단에 들어오지 않으시겠어요? 제 특訓(특훈) 상대를 해주지 않겠습니까? 분명 서로에게 큰 도움이 될 겁니다! 어떠신가요?", "당신의 얼굴은 기억해 뒀습니다. 기사단에 들어오지 않으시겠어요? 제 훈련 상대를 해주지 않겠습니까? 분명 서로에게 큰 도움이 될 겁니다! 어떠신가요?", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1214", "meniasDiary2", "description", "근원 마법은 이치(理)를 빚어내는 마법으로 여겨진다. 이 마법을 다룰 수만 있다면 부활의 보주 따위 무력화할 수 있지 않을까.", "근원 마법은 이치를 빚어내는 마법으로 여겨진다. 이 마법을 다룰 수만 있다면 부활의 보주 따위 무력화할 수 있지 않을까.", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1391", "inventoryCreation1", "description", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이리(理)에 반하는 일이며, 환생해도 사라지지 않습니다.", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이치에 반하는 일이며, 환생해도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1393", "inventoryCreation2", "description", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이리(理)에 반하는 일이며, 환생해도 사라지지 않습니다.", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이치에 반하는 일이며, 환생해도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1395", "inventoryCreation3", "description", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이리(理)에 반하는 일이며, 환생해도 사라지지 않습니다.", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이치에 반하는 일이며, 환생해도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1397", "inventoryCreation4", "description", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이리(理)에 반하는 일이며, 환생해도 사라지지 않습니다.", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이치에 반하는 일이며, 환생해도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1399", "inventoryCreation5", "description", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이리(理)에 반하는 일이며, 환생해도 사라지지 않습니다.", "죄악의 힘으로 초차원에 보관함을 생성합니다. 이는 세계의 이치에 반하는 일이며, 환생해도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1454", "A9EventH3", "description", "부탁드려요. 신獣이 있는 곳으로 안내할 테니, 저를 호위해 주실 수 있나요?", "부탁드려요. 신수가 있는 곳으로 안내할 테니, 저를 호위해 주실 수 있나요?", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1455", "A9EventH4", "description", "신獣은 이 마을을 지켜줘요. 하지만 제물로 바쳐질 뻔한 저를 살려 도망치게 해줬죠. 그곳에선 지성이 느껴졌어요.", "신수는 이 마을을 지켜줘요. 하지만 제물로 바쳐질 뻔한 저를 살려 도망치게 해줬죠. 그곳에선 지성이 느껴졌어요.", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1457", "A9EventT1", "description", "신獣님은 여기에 안 계신 것 같네요.", "신수님은 여기에 안 계신 것 같네요.", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1458", "A9EventT2", "description", "정말 감사합니다. 저는 여기서 신獣님을 기다릴게요. 당신은 마을로 돌아가서 상황을 살펴봐 주시겠어요?", "정말 감사합니다. 저는 여기서 신수님을 기다릴게요. 당신은 마을로 돌아가서 상황을 살펴봐 주시겠어요?", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1461", "A9EventI3", "description", "너한테 부탁이 있어. 신獣이 있는 곳으로 안내할 테니까, 그 녀석을 처치해 주지 않을래?", "너한테 부탁이 있어. 신수가 있는 곳으로 안내할 테니까, 그 녀석을 처치해 주지 않을래?", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1462", "A9EventI4", "description", "밖에서 온 네가 신獣보다 더 강하다면 어떨까? 마을 놈들도 더는 신獣한테 의존하지 못할 거야!", "밖에서 온 네가 신수보다 더 강하다면 어떨까? 마을 놈들도 더는 신수한테 의존하지 못할 거야!", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1463", "A9EventI5", "description", "더 이상 신獣에게 의존할 수 없단 걸 깨달으면 풍습도 분명 바꿀 수 있을 거야. 다들 소중한 사람을 더 잃지 않도록... 부탁해!", "더 이상 신수에게 의존할 수 없단 걸 깨달으면 풍습도 분명 바꿀 수 있을 거야. 다들 소중한 사람을 더 잃지 않도록... 부탁해!", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1464", "A9EventJ1", "description", "신獣의 둥지에 도착했다.", "신수의 둥지에 도착했다.", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1470", "A9EventK1", "description", "뭐라고? 신獣과 대화했다고? 제물 바치는 걸 그만두라니?", "뭐라고? 신수와 대화했다고? 제물 바치는 걸 그만두라니?", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1472", "A9EventK3", "description", "잘 듣거라. 이 마을을 세운 조상님들은 신獣과 함께 이 땅을 지켰고, 지금도 신獣은 우리를 지켜주고 계신다.", "잘 듣거라. 이 마을을 세운 조상님들은 신수와 함께 이 땅을 지켰고, 지금도 신수는 우리를 지켜주고 계신다.", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1583", "defeatedTheDemonKingD", "description", "이번こそ魔王を確実に倒そう。", "이번에는 마왕을 확실히 쓰러뜨리자.", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1684", "kindWomanStatus3", "description", "근섬유를 酷使(혹사)해서 일부러 부수고, 그 근섬유를 재생시켜 육체를 강화한다. 그걸 지상 최고의 방법으로 여기는 종파도 있지만……. 뭐, 일반적으로는 마력을 받아들여서 강해진다고 생각하면 된단다.", "근섬유를 혹사해서 일부러 부수고, 그 근섬유를 재생시켜 육체를 강화한다. 그걸 지상 최고의 방법으로 여기는 종파도 있지만……. 뭐, 일반적으로는 마력을 받아들여서 강해진다고 생각하면 된단다.", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1785", "A10EventH8", "description", "에? 叡智의 서라니! 대단해요! 지식을 더 쌓을 수 있도록... 이런 귀한 선물을 받을 줄이야, 정말 감동입니다.", "에? 지혜의 서라니! 대단해요! 지식을 더 쌓을 수 있도록... 이런 귀한 선물을 받을 줄이야, 정말 감동입니다.", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1860", "A10EventL_Reply3", "description", "그렇다면... 더 가르칠 게 없군! 너에게 사범대(師範代)의 칭호를 주마!", "그렇다면... 더 가르칠 게 없군! 너에게 사범의 칭호를 주마!", "한자 주석 잔류 및 오역 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1862", "A10EventL_Reply5", "description", "내게는... 더 이상 너에게 해줄 말이 없다...! 면허개전(免許皆伝)이다!!", "내게는... 더 이상 너에게 해줄 말이 없다...! 면허개전이다!!", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2408", "A12TalkBHG3", "description", "아직도 竜種様(용종님)과의 유대감이 느껴져요... 어렴풋이 증오 같은 감정과 슬픔 같은 감정이 느껴집니다.", "아직도 용종님과의 유대감이 느껴져요... 어렴풋이 증오 같은 감정과 슬픔 같은 감정이 느껴집니다.", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2893", "A13Chore_G2", "description", "일단 마석부터 모아줬으면 해! 천사(天才)한테는 설명이 따로 필요 없겠지?", "일단 마석부터 모아줬으면 해! 천재한테는 설명이 따로 필요 없겠지?", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2896", "A13Chore_G2", "description", "잘 들어, 범인(凡人)들이나 천재는 무(無)에서 유(有)를 창조할 수 있다고 망상하지. 천재적인 발상은 오직 경험에서만 나오는 법이다.", "잘 들어, 평범한 사람이나 천재는 무에서 유를 창조할 수 있다고 망상하지. 천재적인 발상은 오직 경험에서만 나오는 법이다.", "한자 주석 잔류 및 문장 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2964", "A13Fili_CompositeMagicA2", "description", "이래도 이해가 안 가? 흥, 역시 천재와 범인(凡人)은 격이 다르다니까!", "이래도 이해가 안 가? 흥, 역시 천재와 평범한 사람은 격이 다르다니까!", "한자 주석 잔류 및 문장 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2968", "A13BookEarthWater", "description", "속성 마법에 있어 '토'와 '수'는 서로 간섭하기 容易한 경향이 있다. 토와 수의 복합 마법은 비교적 쉽다고 여겨진다.\n저자: 메니아", "속성 마법에 있어 '토'와 '수'는 서로 간섭하기 쉬운 경향이 있다. 토와 수의 복합 마법은 비교적 쉽다고 여겨진다.\n저자: 메니아", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2969", "A13BookWaterWind", "description", "속성 마법에 있어 '수'와 '풍'은 서로 간섭하기 容易한 경향이 있습니다. 수와 풍의 복합 마법은 비교적 쉽다고 여겨집니다.\n저자: 유밀", "속성 마법에 있어 '수'와 '풍'은 서로 간섭하기 쉬운 경향이 있습니다. 수와 풍의 복합 마법은 비교적 쉽다고 여겨집니다.\n저자: 유밀", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "2970", "A13BookWindFire", "description", "속성 마법에 있어 '풍'과 '화'는 서로 간섭하기 容易한 경향이 있습니다. 풍과 화의 복합 마법은 비교적 쉽다고 여겨집니다.\n저자: 유밀", "속성 마법에 있어 '풍'과 '화'는 서로 간섭하기 쉬운 경향이 있습니다. 풍과 화의 복합 마법은 비교적 쉽다고 여겨집니다.\n저자: 유밀", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3064", "A13Competition_P15", "description", "실용마법파의 \"반마법 완드\"입니다! 모든 파閥의 성과가 훌륭했지만, 사상 최초의 S랭크라는 점과 그에 걸맞은 완성도로 당당히 1위를 차지했습니다!", "실용마법파의 \"반마법 완드\"입니다! 모든 파벌의 성과가 훌륭했지만, 사상 최초의 S랭크라는 점과 그에 걸맞은 완성도로 당당히 1위를 차지했습니다!", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3191", "A13Competition_GB7", "description", "이로써三大파벌의 결과가 모두 나왔습니다! 놀랍게도 전 파벌 A랭크라는 경이로운 결과가 되어, 최종 판단은 심사위원들의 손에 맡겨지겠군요!", "이로써 세 파벌의 결과가 모두 나왔습니다! 놀랍게도 전 파벌 A랭크라는 경이로운 결과가 되어, 최종 판단은 심사위원들의 손에 맡겨지겠군요!", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3471", "A14MadameMansion", "description", "또 貯蔵庫(볼트) 일 때문에 온 건가요? 몇 번이나 말했을 텐데요, 소용없어요. 당장 떠나세요.", "또 금고 일 때문에 온 건가요? 몇 번이나 말했을 텐데요, 소용없어요. 당장 떠나세요.", "한자 잔류 및 용어 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3621", "A14EvilWitch1A", "description", "내 블루ベリー(블루베리) 파이 레시피를 전수해 줬으니 꼬마는 이제 내 제자나 다름없지, 안 그래?", "내 블루베리 파이 레시피를 전수해 줬으니 꼬마는 이제 내 제자나 다름없지, 안 그래?", "가타카나 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3717", "A14_inventoryCreation", "description", "원죄의 힘으로 아차원의 수납고를 생성합니다. 이는 세계의 이리(理理)에 반하는 것으로, 환생하더라도 사라지지 않습니다.", "원죄의 힘으로 아차원의 수납고를 생성합니다. 이는 세계의 이치에 반하는 것으로, 환생하더라도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "3825", "talkCollectorC", "description", "내 눈을 믿을 수가 없군. 진짜 성검이라니, 대장장이 마을에서 다시 鍛え直え直(단조)된 것인가?", "내 눈을 믿을 수가 없군. 진짜 성검이라니, 대장장이 마을에서 다시 단조된 것인가?", "일본어 문장 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "4048", "talkYB", "description", "뭐야? 네 힘의 파편이 벌써 여기에 와 있다고? 아, 그게 성剣의 현재 형태라는 거구나...", "뭐야? 네 힘의 파편이 벌써 여기에 와 있다고? 아, 그게 성검의 현재 형태라는 거구나...", "한자 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "4270", "A15_inventoryCreation", "description", "죄악의 힘으로 아차차원의 보관함을 생성합니다. 이는 세계의 이리(理)를 거스르는 것으로, 환생하더라도 사라지지 않습니다.", "죄악의 힘으로 아차차원의 보관함을 생성합니다. 이는 세계의 이치를 거스르는 것으로, 환생하더라도 사라지지 않습니다.", "오타 및 한자 주석 보정"),
    ("translation/Translation_Upgrade_Action_Name.csv", "4273", "A15_OttarBattleInsteadOfTournament1", "description", "뇌추(雷鎚)를 상대로 실력을 시험해 보겠다고? 좋습니다, 덤벼보세요!", "뇌추를 상대로 실력을 시험해 보겠다고? 좋습니다, 덤벼보세요!", "한자 주석 잔류"),
    ("translation/Translation_Upgrade_Action_Name.csv", "26", "talkFatherLeave", "description", "어머니를 구하는 일은 너에게 맡마마.", "어머니를 구하는 일은 너에게 맡기마.", "명백한 오탈자"),
    ("translation/Translation_Upgrade_Action_Name.csv", "1972", "A8EventS8", "description", "철수해야 할 때를 오판하지 마라. 목숨만 붙어 있다면 몇 번이든 다시 도전할 수 있으니... 자, 우리 몫까지 저 킹 코브라를 쓰러뜨려 주길 바라네. 맡마마마! (맡기마!)", "철수해야 할 때를 오판하지 마라. 목숨만 붙어 있다면 몇 번이든 다시 도전할 수 있으니... 자, 우리 몫까지 저 킹 코브라를 쓰러뜨려 주길 바라네. 맡기마!", "명백한 오탈자 및 잔류 괄호 제거"),
    ("translation/Translation_Dungeon_AllyName.csv", "39", "blackInsect", "description", "호기심이 매우 많다. \"이봐 이봐, 저게 뭐야?!\"라고 외치며 이 이것저것에 덤벼든다.", "호기심이 매우 많다. \"이봐 이봐, 저게 뭐야?!\"라고 외치며 이것저것에 덤벼든다.", "명백한 중복 오탈자"),
    ("translation/Translation_Upgrade_Action_Name.csv", "211", "talkTeacherA3", "description", "입학하기 전부터 '붉은 머리 검사'에 대한 소문이 자by하더군요. 곧 '칭호'를 받게 될 거라 들었습니다. 실력과 인성 모두 흠잡을 데가 없어요. 기사단에 추천해도 좋을 정도지요.", "입학하기 전부터 '붉은 머리 검사'에 대한 소문이 자자하더군요. 곧 '칭호'를 받게 될 거라 들었습니다. 실력과 인성 모두 흠잡을 데가 없어요. 기사단에 추천해도 좋을 정도지요.", "명백한 영문자 혼입 오탈자"),
]


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames
        rows = list(reader)
    if not fieldnames or "ko" not in fieldnames:
        raise SystemExit("translation workbook has no ko column")

    index = {(r["source_file"], r["row_number"], r["field"]): r for r in rows}
    if len(index) != len(rows):
        raise SystemExit("row identity is not unique; refusing to patch")

    log_rows: list[dict[str, str]] = []
    for source_file, row_number, key, field, old, new, reason in TARGETS:
        identity = (source_file, row_number, field)
        row = index.get(identity)
        if row is None:
            raise SystemExit(f"target row not found: {identity}")
        if row["key"] != key:
            raise SystemExit(f"key mismatch at {identity}: expected {key!r}, got {row['key']!r}")
        if old not in row["ko"]:
            raise SystemExit(f"expected text not found at {identity}: {old!r}")
        before = row["ko"]
        row["ko"] = row["ko"].replace(old, new)
        log_rows.append(
            {
                "source_file": source_file,
                "row_number": row_number,
                "key": key,
                "field": field,
                "reason": reason,
                "old": old,
                "new": new,
                "before": before,
                "after": row["ko"],
            }
        )

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    with LOG.open("w", encoding="utf-8", newline="") as handle:
        log_fields = ["source_file", "row_number", "key", "field", "reason", "old", "new", "before", "after"]
        writer = csv.DictWriter(handle, fieldnames=log_fields)
        writer.writeheader()
        writer.writerows(log_rows)

    print(f"source_rows={len(rows)} corrected_rows={len(log_rows)}")
    print(f"output={OUTPUT}")
    print(f"log={LOG}")


if __name__ == "__main__":
    main()
