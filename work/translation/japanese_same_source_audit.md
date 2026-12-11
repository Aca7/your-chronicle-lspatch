# 동일 일본어 원문 / 한국어 번역 불일치 검사

검사일: 2026-12-11. 번역은 수정하지 않았습니다.

현재 설치 게임의 번역표 74개, 전체 언어 필드 15,612개를 읽었습니다. 일본어가 있는 14,088개 필드를 일본어 원문이 완전히 같은 경우끼리 묶었습니다.

- 서로 다른 한국어가 있는 일본어 원문: **184그룹 / 984개 필드**.
- 그중 영어까지 같은데 한국어가 다른 경우도 82그룹 있습니다. 영어의 차이만으로 모든 불일치가 설명되지는 않습니다.
- 이름·UI 라벨·설명·대사·도움말·공지·전투 로그·후원자·버전 기록을 모두 포함합니다.
- 일본어의 공백·문장부호·태그·변수·숫자를 제거하여 억지로 같은 원문으로 취급하지 않았습니다.
- 차이가 있다는 사실과 번역 오류 판정은 다릅니다. 단계 번호·임시 효과·문맥 차이는 별도로 표시합니다.
- 번역 원장 15,053행은 별도로 검사하여 181그룹을 기록했습니다. 버전이 다른 원장을 현행 게임 결과와 합산하지 않습니다.
- 원장 결과의 기호만 있는 원문 1그룹은 실제 일본어 문장과 구분하여 표시했습니다.
- 원본 자산 3개와 번역 원장의 검사 전후 SHA-256 동일: PASS.

## 직접 대조에서 확인한 우선 검토 항목

P1은 일본어와 의미·정보가 달라진 사례, P2는 명칭·용어·내용 통일 검토, P3는 표현·표기 차이입니다. 번호·임시 표시·UI 역할만으로 자동 오류 판정을 내리지 않았습니다. 수정은 적용하지 않았습니다.

| 우선순위 | 그룹 | 직접 대조 결과 |
|---|---|---|
| P1 | [JA-f61233dba1a3](#ja-f61233dba1a3) | 일본어는 고전 마법파의 エルイシア를 소개합니다. A13Competition_GB3만 실용 마법파의 프란츠로 번역되어 인물과 소속이 모두 다릅니다. 이 셀의 영어도 프란츠로 되어 있으나 판단 기준인 일본어는 동일합니다. |
| P1 | [JA-a80e935966dc](#ja-a80e935966dc) | 동일한 エルダートレント 설명인데 elderTreantB에만 '액체로 된 트렌트'가 등장합니다. 일본어에는 액체라는 수식이 없고 트렌트를 조종하고 숙성된 과즙을 뿌린다는 내용입니다. 영어의 'of liquid'가 한국어에 반영된 사례입니다. |
| P1 | [JA-397422ad9ff5](#ja-397422ad9ff5) | 일본어는 자동 레벨업으로 한 번에 레벨업할 수 있는 양을 늘린다는 설명입니다. 한국어는 '소모되는 씨앗의 양', '사용하는 씨앗의 양', '오르는 양'으로 갈라집니다. 슬롯 수는 증가하지 않는다는 공통 조건은 보존되어 있습니다. 영어의 차이가 한국어 설명 대상으로 이어졌습니다. |
| P1 | [JA-af3df91477da](#ja-af3df91477da) | 일본어는 그 인물이 스스로 解放者라 이름 댔다고만 합니다. A13AfterCompetition_Three4의 한국어에는 '집단 소속'이라는 설명이 추가되었습니다. 나머지 두 분기는 자신을 해방자라 칭했다고 번역합니다. 영어의 집단 설정을 일본어보다 우선한 사례입니다. |
| P2 | [JA-d9750b976bed](#ja-d9750b976bed) | 같은 エルイシア를 엘이시아/엘루이시아로 달리 표기합니다. 다른 소개문 JA-f61233dba1a3에는 엘루시아라는 세 번째 표기도 있습니다. 인물의 모든 등장 위치를 함께 확인할 필요가 있습니다. |
| P2 | [JA-6d77dea3e9af](#ja-6d77dea3e9af) | 그림힐트와 대화하기 1/4~3/4 다음의 4/4에서만 그림힐드로 바뀝니다. 단순 대화 단계 차이에 더해 인물명 표기 차이가 있습니다. |
| P2 | [JA-56e08cc73070](#ja-56e08cc73070) | 같은 グリムヒルト를 대사 본문에서도 그림힐트/그림힐드로 달리 표기합니다. 대화 제목의 표기 충돌과 함께 확인할 대상입니다. |
| P2 | [JA-321ec2ca44d4](#ja-321ec2ca44d4) | 같은 イルザ와의 대화인데 첫 단계만 '일사(이)와', 나머지는 '일사와'입니다. 한국어 이름에 붙은 '(이)'가 제목에 남아 있습니다. 단계 번호 차이만으로 설명되지 않습니다. |
| P2 | [JA-bf303ca5dfca](#ja-bf303ca5dfca) | 같은 剛腕の剣士가 강완의 검사/근육질 검사로 갈립니다. 기존 확정 용어는 강완의 검사입니다. 뒤 문장도 일반적으로 네 용사로 여겨진다는 일본어가 한쪽에서는 '마침내 ... 칭송받게 되었다'로 바뀝니다. |
| P2 | [JA-9aa588992500](#ja-9aa588992500) | 동일한 オートやる気使用 기능명이 의지 자동 투자/자동 의지 공헌/자동 헌신(의지)로 갈라집니다. 기능 해금 항목과 실제 UI 라벨을 같은 용어로 정리할 후보입니다. |
| P2 | [JA-4e2706e72a49](#ja-4e2706e72a49) | 陣形のクールダウン에서 재사용 대기시간/쿨다운이 혼용됩니다. 임시 효과 표시는 실제 효과의 종류이므로, 용어를 맞추더라도 임시 표시를 삭제해서는 안 됩니다. |
| P2 | [JA-0773bcc52287](#ja-0773bcc52287) | 같은 聖なる秤가 성스러운 저울/신성한 저울로 갈립니다. 같은 포럼의 반복 문장에서 어투뿐 아니라 고유 장치명도 달라집니다. |
| P2 | [JA-15bf8cafbb4b](#ja-15bf8cafbb4b) | 같은 オフラインボーナス加算倍率가 오프라인 보너스 가산 계수/가산 배율로 갈립니다. 도움말과 실제 효과의 명칭을 함께 대조할 대상입니다. |
| P3 | [JA-5e5b9536c4bd](#ja-5e5b9536c4bd) | 後日談이 에필로그/후일담으로 혼용됩니다. 각각 붙은 1/3, 1/7, 1/4 등 대화 단계는 보존하고 이름만 별도로 검토할 수 있습니다. |
| P3 | [JA-e5abe3ee0e41](#ja-e5abe3ee0e41) | 동일한 ピン이 고정/핀으로 달라집니다. 핀 기능의 옵션·필터·도움말에서 쓰는 용어를 대조할 후보입니다. |
| P3 | [JA-cd9fde110070](#ja-cd9fde110070) | レベルアップ의 한국어가 레벨 업/레벨업으로 다릅니다. 의미 차이는 없는 띄어쓰기 사례입니다. |
| P3 | [JA-7ffb62e919a3](#ja-7ffb62e919a3) | 기본 불 마도서와 상급 불 마도서의 일본어 설명이 완전히 같지만 한국어는 '-배웁니다/-필요합니다'와 '-익힌다/-것 같다'로 다릅니다. 물·바람·땅 마도서에도 같은 패턴이 있습니다. |
| context | [JA-ad2478b45226](#ja-ad2478b45226) | 같은 일본어 공통 패시브 설명이지만 대상은 블레이징 오라/사안으로 다릅니다. 각기 다른 영어 추가 묘사가 한국어에 반영되어 있습니다. 원문에 없는 묘사를 허용할지의 검토와 별개로, 서로 다른 개체의 설명을 같은 이름으로 자동 합쳐서는 안 됩니다. |

## 현재 게임 분류

| 분류 | 그룹 수 |
|---|---:|
| context-review | 20 |
| name-variant | 28 |
| sentence-variant | 103 |
| spacing-only | 1 |
| stage-only | 25 |
| temporary-label | 7 |

## 현재 게임 전체 발견 목록

<a id="ja-32dd7fa40672"></a>

### JA-32dd7fa40672 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> "強くなりたければ、可能な限りこの儀式を執り行うべきだ。儀式の直後は弱くなったと感じるが、それは一時的なものだ。"
> 闇の魔法陣を発見した洞窟には、硬い何かで懸命に刻まれたような、そんな言葉が残されていた。 

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| "강해지고 싶다면 가능한 한 이 의식을 거행하도록 해라. 나약해지는 감각은 잠시뿐이다."<br>어둠의 마법진을 발견한 동굴 벽면에는 무언가로 거칠게 파낸 듯한 글귀가 남아 있었다. | [Translation]Announcement_All / a_writingAboutDarkRitual / name / 3 |
| <i>"강해지고 싶다면 가능한 한 이 의식을 거행하도록 해라. 의식 직후의 무력감은 일시적일 뿐이다."</i><br>어둠의 마법진을 발견한 동굴 벽면에는 마치 무언가로 악착같이 파낸 듯한 글귀가 남아 있었다. | [Translation]Upgrade_Action_Name / writingAboutDarkRitual / description / 17 |

<a id="ja-b0b8c9d20210"></a>

### JA-b0b8c9d20210 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> - バグの修正

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| - 버그가 수정되었습니다. | yc_version_list / 1.0.2 / name / 132 |
| - 일부 버그가 수정되었습니다. | yc_version_list / 1.4.1 / name / 119 |

<a id="ja-f2beaab25e02"></a>

### JA-f2beaab25e02 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 6属性！？4属性ならまだしも、6属性？ 氷や雷まで？ そんなことができる人間がいるわけがないでしょう！エレメンタルマスターにだってそんなものが可能かどうか...。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 6속성이라구요!? 4속성이라면 또 몰라도 6속성이요? 얼음이나 번개까지? 그런 걸 할 수 있는 사람이 있을 리가 없잖아요! 정령술의 대가조차 그런 게 가능할지…. | [Translation]Upgrade_Action_Name / A13Competition_T13 / description / 3016 |
| 6속성이라니!? 4속성도 아니고 6속성이요? 얼음과 번개까지? 그런 걸 할 수 있는 사람이 있을 리가 없잖아! 정령술의 대가라도 그런 게 가능할지... | [Translation]Upgrade_Action_Name / A13Competition_P13 / description / 3059 |
| 6속성이라니!? 4속성이라면 또 몰라도 6속성이라니? 얼음이나 번개까지? 그런 짓을 할 수 있는 사람이 있을 리 없잖아! 정령술의 대가라 한들 그런 게 가능할지 원…. | [Translation]Upgrade_Action_Name / A13Competition_GA13 / description / 3154 |
| 6속성이라니!? 4속성이라면 몰라도 6속성이라니? 얼음이랑 번개까지? 그런 짓을 할 수 있는 사람이 있을 리가 없잖아! 정령술의 대가조차 그런 게 가능할지... | [Translation]Upgrade_Action_Name / A13Competition_C13 / description / 3102 |
| 여섯 가지 속성이오!? 네 가지 속성도 힘든데 여섯 가지라니요? 얼음과 번개까지? 그런 짓을 할 수 있는 사람이 있을 리가 없잖습니까! 정령술의 대가라 할지라도 그런 게 가능할지... | [Translation]Upgrade_Action_Name / A13Competition_GB13 / description / 3209 |

<a id="ja-08b041935798"></a>

### JA-08b041935798 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> You

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 나 1/5 | [Translation]Upgrade_Action_Name / C1EventA1 / name / 990 |
| 나 2/5 | [Translation]Upgrade_Action_Name / C1EventA2 / name / 991 |
| 나 3/5 | [Translation]Upgrade_Action_Name / C1EventA3 / name / 992 |
| 나 4/5 | [Translation]Upgrade_Action_Name / C1EventA4 / name / 993 |
| 나 5/5 | [Translation]Upgrade_Action_Name / C1EventA5 / name / 994 |
| 나 7/7 | [Translation]Upgrade_Action_Name / A7EventD7 / name / 983 |
| 당신 | [Translation]Dungeon_AllyName / You / name / 3<br>[Translation]Upgrade_Action_Name / youC9 / name / 4394 |
| 주인공 1/7 | [Translation]Upgrade_Action_Name / A7EventD1 / name / 977 |
| 주인공 2/7 | [Translation]Upgrade_Action_Name / A7EventD2 / name / 978 |
| 주인공 3/7 | [Translation]Upgrade_Action_Name / A7EventD3 / name / 979 |
| 주인공 4/7 | [Translation]Upgrade_Action_Name / A7EventD4 / name / 980 |
| 주인공 5/7 | [Translation]Upgrade_Action_Name / A7EventD5 / name / 981 |
| 주인공 6/7 | [Translation]Upgrade_Action_Name / A7EventD6 / name / 982 |

<a id="ja-6ac6d163f7c8"></a>

### JA-6ac6d163f7c8 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> [ 概要 ]

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| [ 상세 정보 ] | [Translation]Other_Name / Description_label / name / 43 |
| [ 설명 ] | [Translation]Other_Name / description_label / name / 339 |

<a id="ja-7a0b82bfa54d"></a>

### JA-7a0b82bfa54d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> {0}のドロップ率

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| {0} 드롭 확률 | [Translation]Sentence_All / XXX_drop_chance / name / 35 |
| {0} 획득 확률 | [Translation]Effect_Multiple / m_resource_drop_chance / description / 5 |

<a id="ja-d4615a82ec63"></a>

### JA-d4615a82ec63 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> {0}のドロップ量

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| {0} 드롭량 | [Translation]Sentence_All / XXX_drop_amount / name / 34 |
| {0} 획득량 | [Translation]Effect_Multiple / m_resource_drop_amount / description / 4 |

<a id="ja-f06f21224cea"></a>

### JA-f06f21224cea — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> {0}の最大値

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| {0} 상한 | [Translation]Sentence_All / XXX_Cap / name / 26 |
| {0} 최대치 | [Translation]Effect_Multiple / m_resource_max / description / 6<br>[Translation]Sentence_All / XXX_Max / name / 25 |

<a id="ja-616c35b58a8f"></a>

### JA-616c35b58a8f — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ……ちょいとお待ち。これを持っていきなさい。冒険者なら邪魔にはならないでしょう。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| ……잠깐 기다려. 이걸 가지고 가. 모험가라면 짐이 되진 않겠지. | [Translation]Upgrade_Action_Name / A14MadameGetB / description / 3531 |
| ……잠깐 기다려요. 이걸 가지고 가세요. 모험가라면 짐이 되진 않을 테니. | [Translation]Upgrade_Action_Name / A14MadameGetA / description / 3515 |

<a id="ja-da539038f476"></a>

### JA-da539038f476 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 「Bランク」です！防衛力の向上に直接は影響しませんが、聖なる秤は高い評価をしたようです！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| "B랭크"입니다! 방위력 향상에 직접적인 영향은 주지 않지만, 성스러운 저울이 높게 평가해 준 모양입니다! | [Translation]Upgrade_Action_Name / A13Competition_P5 / description / 3035 |
| 「B랭크」입니다! 방위력 향상에 직접적인 영향은 없지만, 성스러운 저울은 높게 평가해 준 모양입니다! | [Translation]Upgrade_Action_Name / A13Competition_T5 / description / 2992 |
| 「B랭크」입니다! 방위력 향상에 직접적인 영향은 주지 않지만, 성스러운 저울이 높게 평가해 준 모양입니다! | [Translation]Upgrade_Action_Name / A13Competition_GA7 / description / 3135 |

<a id="ja-86e14f6aff25"></a>

### JA-86e14f6aff25 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> あのゴーレムは規格外じゃの。お主がおらなんだらどうなっていたことか。それにしてもあの馬鹿と来たら...。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 저 골렘은 정말 규격 외군그래. 네가 없었다면 어떻게 되었을지... 하지만 그 바보 녀석은 원참.... | [Translation]Upgrade_Action_Name / A13AfterCompetition_GB1 / description / 3218 |
| 저 골렘은 정말 규격 외란 말이지. 네가 없었더라면 어떻게 되었을지. 그래도 그 바보 녀석은 참……. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA1 / description / 3163 |

<a id="ja-93f0c7af7cf0"></a>

### JA-93f0c7af7cf0 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> あるいはただの偶然だったのかもしれないけれど。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어쩌면 그저 우연이었을지도 모르지만 말이야. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3527 |
| 어쩌면 그저 우연이었을지도 모르지만요. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3511 |

<a id="ja-914c17fe981d"></a>

### JA-914c17fe981d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> あれが本当に暴れていたら、私達でも太刀打ちできたかどうか...。 念のため騎士団に報告する必要がありそうですね。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 만약 저게 정말로 폭주했다면 우리 힘으로라도 상대할 수 있었을지…. 만약을 위해 기사단에 보고해야 할 것 같군요. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA2 / description / 3164 |
| 저것이 정말로 폭주했다면 우리 힘으로 상대할 수 있었을지... 만약을 위해 기사단에 보고해야 할 것 같네요. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GB2 / description / 3219 |

<a id="ja-32c135aa4f5c"></a>

### JA-32c135aa4f5c — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> いつまでもこのままというわけにいかないのは理解しているわ。あなたは町長がギルドに出した依頼を受けて来たんでしょう？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 한참 고민했지만… 결심했어요. 이대로는 안 된다는 걸 알고 있어요. 촌장님이 길드에 의뢰한 일을 받고 오신 거죠? | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3513 |
| 한참 동안 고민해 봤지만… 결심했어. 이대로는 안 된다는 걸 알고 있어. 촌장이 길드에 낸 의뢰를 받고 온 거지? | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3529 |

<a id="ja-889fb7d45697"></a>

### JA-889fb7d45697 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> いてーな！どきやがれ！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 비켜! | [Translation]Upgrade_Action_Name / getOutOfMyWayB / name / 230 |
| 비켜라!! | [Translation]Upgrade_Action_Name / getOutOfMyWayC / name / 244 |
| 비켜라!!!! | [Translation]Upgrade_Action_Name / getOutOfMyWayD / name / 252 |

<a id="ja-b4ce4e310d7d"></a>

### JA-b4ce4e310d7d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> いや、ありがとう。その答えで充分だ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 됐어, 고마워. 그 대답이면 충분해. | [Translation]Upgrade_Action_Name / C6TalkSigurdB4Father / description / 2594 |
| 아냐, 고맙다. 그 대답만으로도 충분해. | [Translation]Upgrade_Action_Name / C6TalkSigurdB4Destiny / description / 2588 |

<a id="ja-92a25af0121d"></a>

### JA-92a25af0121d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> おそらくこの世の自然な生命体ではない。その見た目を一言で形容することは不可能だ。便宜的に、「それ」のことを「記憶喰らい」と呼称する。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아마도 이 세상의 자연스러운 생명체는 아닐 것이다. 그 생김새를 한마디로 표현하기란 불가능하다. 편의상 '그것'을 '기억 포식자'라고 부르겠다. | [Translation]Dungeon_EnemyName / memoryEaterB / description / 166 |
| 아마도 이 세상의 자연스러운 생명체는 아닐 것이다. 그 생김새를 한마디로 표현하는 것은 불가능하다. 편의상 '그것'을 '기억 포식자'라 칭한다. | [Translation]Dungeon_EnemyName / memoryEater / description / 165 |

<a id="ja-c48dd77b0c16"></a>

### JA-c48dd77b0c16 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> おや？天才派のゴーレムの様子がおかしいぞ？動いている？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어? 천재학파 골렘의 상태가 이상한데요? 움직이고 있나요? | [Translation]Upgrade_Action_Name / A13Competition_C9 / description / 3097 |
| 어? 천재학파의 골렘 상태가 이상한데요? 움직이고 있나요? | [Translation]Upgrade_Action_Name / A13Competition_P9 / description / 3054 |
| 어라? 천재학파의 골렘 상태가 이상한데요? 움직이고 있나요? | [Translation]Upgrade_Action_Name / A13Competition_T9 / description / 3011<br>[Translation]Upgrade_Action_Name / A13Competition_GB9 / description / 3204 |
| 음? 천재학파의 골렘이 뭔가 이상한데요? 움직이고 있나요? | [Translation]Upgrade_Action_Name / A13Competition_GA9 / description / 3149 |

<a id="ja-45ed69b54057"></a>

### JA-45ed69b54057 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> お前を誇りに思う。たとえ最悪の事態が起こっても、お前はずっと上を行った。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 네가 자랑스럽다. 설령 최악의 결과가 닥쳤더라도, 너는 최선을 다해 주었다. | [Translation]Upgrade_Action_Name / talkWithFatherC7E / description / 4001 |
| 네가 자랑스럽다. 설령 최악의 결과가 닥쳤더라도, 넌 최선을 다해 주었으니까. | [Translation]Upgrade_Action_Name / talkWithFatherC7 / description / 3979 |

<a id="ja-ae8e2fe2dad4"></a>

### JA-ae8e2fe2dad4 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> お母さんを助けることができなかった。ごめんなさい。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어머니를 구하지 못했어요, 아버지. 죄송합니다. | [Translation]Upgrade_Action_Name / talkWithFatherC7E / description / 3999 |
| 어머니를 구하지 못했어요, 아버지… 죄송해요. | [Translation]Upgrade_Action_Name / talkWithFatherC7 / description / 3977 |

<a id="ja-012e74d04b5b"></a>

### JA-012e74d04b5b — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> このアイテムを一つ消費することで、憤怒レベルをリセットした際に得られる憤怒ポイントの量を2倍にします。憤怒画面からこのアイテムを使用するかどうかを変更することができます。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이 아이템을 1개 소모하여 분노 레벨을 초기화할 때 획득하는 분노 포인트가 2배가 됩니다. 분노 화면에서 이 아이템의 사용 여부를 변경할 수 있습니다. | [Translation]Ruby_Item_Name / wrathRedeemAmountUp / description / 47 |
| 이 아이템을 1개 소모하여 분노 레벨을 초기화할 때 획득하는 분노 포인트의 양을 2배로 늘립니다. 분노 화면에서 이 아이템의 사용 여부를 변경할 수 있습니다. | [Translation]Permanent_Resource_Name / wrathRedeemAmountUp / description / 28 |

<a id="ja-bac7dd84f15f"></a>

### JA-bac7dd84f15f — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> このアイテムを一つ消費することで、第二装備を削除した際に得られるパウダーの量を2倍にします。装備一覧画面からこのアイテムを使用するかどうかを変更することができます。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이 아이템을 1개 소모하여 보조 장비를 삭제할 때 획득하는 가루의 양을 2배로 늘립니다. 장비 목록 화면에서 이 아이템의 사용 여부를 변경할 수 있습니다. | [Translation]Permanent_Resource_Name / powderAmountUp / description / 20 |
| 이 아이템을 소모하여 보조 장비를 삭제할 때 얻는 가루의 양을 2배로 늘립니다. 장비 목록 화면에서 이 아이템의 사용 여부를 변경할 수 있습니다. | [Translation]Ruby_Item_Name / powderAmountUp / description / 15 |

<a id="ja-039fe8926221"></a>

### JA-039fe8926221 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> このアンチマジック・ワンドが「魔法都市の防衛力向上」に対する直接的な解になると信じています。以上で発表を終わります。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이 안티매직 완드가 "마법 도시의 방위력 향상"이라는 과제에 대한 직접적인 해답이 될 것이라 믿습니다. 이상으로 발표를 마칩니다. | [Translation]Upgrade_Action_Name / A13Competition_P6 / description / 3039 |
| 이 안티매직 완드가 '마법 도시의 방위력 향상'에 대한 직접적인 해결책이 될 것이라 믿습니다. 이상으로 발표를 마칩니다. | [Translation]Upgrade_Action_Name / A13Competition_C4 / description / 3076 |
| 이 안티매직 완드가 「마법 도시의 방위력 향상」에 대한 직접적인 해결책이 될 것이라 믿습니다. 이상으로 발표를 마칩니다. | [Translation]Upgrade_Action_Name / A13Competition_GB4 / description / 3182 |
| 이 안티매직 완드가 「마법 도시의 방위력 향상」에 대한 직접적인 해답이 될 것이라 믿습니다. 이상으로 발표를 마칩니다. | [Translation]Upgrade_Action_Name / A13Competition_T2 / description / 2984 |
| 이 안티매직 완드가 「마법 도시의 방위력 향상」을 위한 직접적인 해결책이 될 것이라 믿습니다. 이상으로 발표를 마칩니다. | [Translation]Upgrade_Action_Name / A13Competition_GA4 / description / 3127 |

<a id="ja-0773bcc52287"></a>

### JA-0773bcc52287 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P2):** 같은 聖なる秤가 성스러운 저울/신성한 저울로 갈립니다. 같은 포럼의 반복 문장에서 어투뿐 아니라 고유 장치명도 달라집니다.

**일본어**

> これはこれは... 大きすぎて聖なる秤では測れないですが... 言っていることはまともに聞こえます。これはいかがしましょうか？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이거 참… 너무 거대해서 성스러운 저울로는 측정할 수도 없지만… 하시는 말씀은 제법 그럴듯하게 들리네요. 이거 어떻게 해야 할까요? | [Translation]Upgrade_Action_Name / A13Competition_T9 / description / 3010 |
| 이런 이런... 너무 커서 신성한 저울로도 측정할 수 없지만... 하시는 말씀은 제법 그럴듯하군요. 이건 어떻게 해야 할까요? | [Translation]Upgrade_Action_Name / A13Competition_P9 / description / 3053 |
| 저기, 저기... 너무 커서 성스러운 저울로는 측정할 수 없지만... 하시는 말씀은 그럴듯하네요. 이걸 어떻게 해야 할까요? | [Translation]Upgrade_Action_Name / A13Competition_GA9 / description / 3147 |
| 저기... 너무 거대해서 신성한 저울로도 잴 수가 없군요... 하지만 하시는 말씀은 그럴듯하게 들리네요. 이걸 어떻게 해야 할까요? | [Translation]Upgrade_Action_Name / A13Competition_GB9 / description / 3202 |
| 저기요... 너무 커서 성스러운 저울로도 잴 수 없지만... 하시는 말씀은 그럴듯하네요. 이건 어떻게 해야 할까요? | [Translation]Upgrade_Action_Name / A13Competition_C9 / description / 3096 |

<a id="ja-589103ae2269"></a>

### JA-589103ae2269 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ごほん、一時会場は騒然となりましたが、一応天才派が制御に成功したということで、審査を続けさせていただきます！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 크흠, 잠시 장내가 소란스러웠습니다만, 천재학파가 제어에 성공한 것으로 간주하여 심사를 계속 진행하겠습니다! | [Translation]Upgrade_Action_Name / A13Competition_GB16 / description / 3214 |
| 크흠, 잠시 행사장이 소란스러워졌습니다만, 일단 천재학파가 통제에 성공했다고 하니 심사를 계속 진행하겠습니다! | [Translation]Upgrade_Action_Name / A13Competition_GA16 / description / 3159 |

<a id="ja-ee95d191d63b"></a>

### JA-ee95d191d63b — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ごほん、奇跡的に建物への被害もなかったので、アルカナフォーラムを再開して、結果発表といきましょう。今回のアルカナフォーラムで一番の結果を出したのは...

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어흠, 기적으로 건물에 피해가 없었으니 아르카나 포럼을 재개하여 결과를 발표하겠습니다. 이번 아르카나 포럼에서 최고의 성과를 거둔 것은... | [Translation]Upgrade_Action_Name / A13Competition_T15 / description / 3020 |
| 어흠, 기적적으로 건물 피해도 없었으니 아르카나 포럼을 재개하고 결과를 발표하겠습니다. 이번 아르카나 포럼에서 최고의 성과를 낸 것은... | [Translation]Upgrade_Action_Name / A13Competition_P15 / description / 3063 |
| 어흠, 기적적으로 건물에 피해도 없었으니 아르카나 포럼을 재개하고 결과 발표를 하도록 하겠습니다. 이번 아르카나 포럼에서 최고의 성과를 거둔 것은... | [Translation]Upgrade_Action_Name / A13Competition_C15 / description / 3106 |

<a id="ja-9d64acf37683"></a>

### JA-9d64acf37683 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> しかし、今回の暴走は俺が原因じゃないな。今回のゴーレムには外部から供与されたパーツを使ったんだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 하지만 이번 폭주는 내 탓이 아니야. 이번 골렘에는 외부에서 제공받은 부품을 썼거든. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GB4 / description / 3222 |
| 하지만 이번 폭주는 내 탓이 아니야. 이번 골렘에는 외부에서 조달한 부품을 썼거든. | [Translation]Upgrade_Action_Name / A13AfterCompetition_Three4 / description / 3114 |
| 하지만 이번 폭주는 내가 원인이 아니야. 이번 골렘에는 외부에서 조달한 부품을 썼거든. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA4 / description / 3167 |

<a id="ja-062c94641402"></a>

### JA-062c94641402 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> そいつの持ってきた人造アーティファクトを使えば、急に完成までこぎつけると確信したね！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 그 녀석이 가져온 인공 아티팩트를 쓰면 단숨에 완성까지 해낼 수 있을 거라고 확신했지! | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA4 / description / 3169<br>[Translation]Upgrade_Action_Name / A13AfterCompetition_GB4 / description / 3224 |
| 그 녀석이 가져온 인조 부품을 쓰면 단숨에 완성시킬 수 있을 거라고 확신했다고! | [Translation]Upgrade_Action_Name / A13AfterCompetition_Three4 / description / 3116 |

<a id="ja-d9750b976bed"></a>

### JA-d9750b976bed — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P2):** 같은 エルイシア를 엘이시아/엘루이시아로 달리 표기합니다. 다른 소개문 JA-f61233dba1a3에는 엘루시아라는 세 번째 표기도 있습니다. 인물의 모든 등장 위치를 함께 확인할 필요가 있습니다.

**일본어**

> それでは続きまして、古典魔法派エルイシア様です！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 그럼 계속해서, 고전 마법파의 엘루이시아 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_GB5 / description / 3185 |
| 그럼 계속해서, 고전 마법파의 엘이시아 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_T3 / description / 2987 |
| 그럼 이어서, 고전 마법파의 엘루이시아 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_GA5 / description / 3130 |
| 이어서 고전 마법파의 엘루이시아님입니다! | [Translation]Upgrade_Action_Name / A13Competition_C5 / description / 3079 |

<a id="ja-7287590ee330"></a>

### JA-7287590ee330 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> だから俺は、俺のように完璧で天才的な分身を作った。それがこのゴーレムだ！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 그래서 나만큼이나 완벽하고 천재적인 분신을 만들었다. 그게 바로 이 골렘이다! | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3196 |
| 그래서 나만큼이나 완벽하고 천재적인 분신을 만들었다. 바로 이 골렘이다! | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3047 |
| 그래서 난 나처럼 완벽하고 천재적인 분신을 만들었다. 그것이 바로 이 골렘이다! | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3141 |
| 그래서 난 나처럼 완벽하고 천재적인 분신을 만들었다. 그게 바로 이 골렘이다! | [Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3090 |
| 그래서 난 나처럼 완벽하고 천재적인 분신을 만들었다. 바로 이 골렘이다! | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3004 |

<a id="ja-972d675a0e2c"></a>

### JA-972d675a0e2c — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> でも少なくともあの魔物達は、町に入ってもそのまま人を襲うようなことにはならなかった。無人の食料貯蔵庫に忍び込んだのよ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 하지만 적어도 그 마물들은 마을에 들어와서도 무작정 사람을 공격하진 않았어요. 텅 빈 식량 저장고에 숨어들었을 뿐이죠. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3509 |
| 하지만 적어도 그 마물들은 마을에 들어왔다고 해서 바로 사람을 습격하진 않았어. 사람이 없는 식량 저장고에 숨어들었을 뿐이지. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3525 |

<a id="ja-9bf7120097cb"></a>

### JA-9bf7120097cb — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> と言いたいところだが、それでは俺がいないときには住民が困ってしまう。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| ...라고 말하고 싶지만, 그러면 내가 없을 때 주민들이 곤란해지겠지. | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3046<br>[Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3089 |
| ……라고 말하고 싶지만, 그러면 내가 없을 때 주민들이 곤란해지겠지. | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3140 |
| …라고 말하고 싶지만, 그럼 내가 없을 때 주민들이 곤란해지겠지. | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3003 |
| 라고 말하고 싶지만, 그럼 내가 없을 때 주민들이 곤란해지겠지. | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3195 |

<a id="ja-1e56f8ed04c8"></a>

### JA-1e56f8ed04c8 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> どうしてだろうな！なぜか俺の命令なしに動いている！分からん！これは面白いな！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어째서지! 왜 내 명령도 없이 움직이는 거냐? 모르겠군! 이거 재미있는데! | [Translation]Upgrade_Action_Name / A13Competition_P10 / description / 3056 |
| 어째서지! 왜 내 명령도 없이 움직이는 거야? 모르겠어! 이거 재밌는데! | [Translation]Upgrade_Action_Name / A13Competition_GA10 / description / 3151 |
| 어째서지! 왜 내 명령도 없이 움직이는 거야? 모르겠어! 이거 재밌어졌는데! | [Translation]Upgrade_Action_Name / A13Competition_C10 / description / 3099 |
| 어째서지! 왜 내 명령도 없이 움직이는 거지? 모르겠군! 이거 아주 흥미로운데! | [Translation]Upgrade_Action_Name / A13Competition_GB10 / description / 3206 |
| 어째서지! 웬일인지 내 명령도 없이 움직이고 있어! 모르겠군! 이거 재밌는데! | [Translation]Upgrade_Action_Name / A13Competition_T10 / description / 3013 |

<a id="ja-af3df91477da"></a>

### JA-af3df91477da — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P1):** 일본어는 그 인물이 스스로 解放者라 이름 댔다고만 합니다. A13AfterCompetition_Three4의 한국어에는 '집단 소속'이라는 설명이 추가되었습니다. 나머지 두 분기는 자신을 해방자라 칭했다고 번역합니다. 영어의 집단 설정을 일본어보다 우선한 사례입니다.

**일본어**

> どうしてもうまく動かない部分があってな、そこにちょうどアイツが現れたんだ。自分のことを「解放者」とは名乗っていたが。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 도무지 제대로 작동하지 않는 부분이 있었는데, 마침 그때 그 녀석이 나타났지. 자신을 '해방자'라고 부르는 집단 소속이라고 하더군. | [Translation]Upgrade_Action_Name / A13AfterCompetition_Three4 / description / 3115 |
| 도저히 제대로 안 움직이는 부분이 있었는데, 마침 그때 그 녀석이 나타났지. 스스로를 '해방자'라고 부르더라고. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GB4 / description / 3223 |
| 도저히 제대로 작동하지 않는 부분이 있었는데, 마침 그때 녀석이 나타났어. 스스로를 "해방자"라고 부르더군. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA4 / description / 3168 |

<a id="ja-9aee3ca220be"></a>

### JA-9aee3ca220be — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> はっはっは！やはり俺の目に狂いはなかったな！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 하하하! 역시 내 눈은 틀리지 않았어! | [Translation]Upgrade_Action_Name / A13AfterCompetition_GB4 / description / 3221 |
| 하하하! 역시 내 안목은 틀리지 않았어! | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA4 / description / 3166 |

<a id="ja-0d63d79bf564"></a>

### JA-0d63d79bf564 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> ひとときのやすらぎ

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 잠시 동안의 평화 | [Translation]Chronicle_Name / chronicleB / name / 4<br>[Translation]Upgrade_Action_Name / chronicleB / name / 904 |
| 평화의 순간 | [Translation]History_Name / momentOfPeace / name / 25 |

<a id="ja-73f5dab1c881"></a>

### JA-73f5dab1c881 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ふと思っただけよ。魔物にもそれぞれの事情があるかのかも、なんてね。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 그냥 문득 그런 생각이 들었어요. 마물들에게도 저마다의 사정이 있는 건 아닐까 하고요. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3512 |
| 그냥 문득 그런 생각이 들었을 뿐이야. 마물에게도 저마다의 사정이 있는 게 아닐까 하고. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3528 |

<a id="ja-f85058c3c724"></a>

### JA-f85058c3c724 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> まあ結果オーライだ。ありがとな！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 뭐, 결과가 좋았으니 됐지. 고마워! | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA4 / description / 3171 |
| 뭐, 결과가 좋았으니 된 거지. 고마워! | [Translation]Upgrade_Action_Name / A13AfterCompetition_GB4 / description / 3226 |

<a id="ja-e446783bbf63"></a>

### JA-e446783bbf63 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> まさか、あなたそこまでの実力を持っていたの？情報と齟齬が多すぎる。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 설마 그 정도로 강할 줄이야? 너에 대한 정보가 완전히 빗나갔잖아. | [Translation]Upgrade_Action_Name / talkNarviB / description / 3742 |
| 설마, 네가 그 정도 실력을 숨기고 있었을 줄이야? 입수했던 정보와 너무 다르잖아. | [Translation]Upgrade_Action_Name / tournament8win1 / description / 1051 |

<a id="ja-96e118662abb"></a>

### JA-96e118662abb — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> まず最初に発表していただくのは、魔法理論派のワイズグローブ様です！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 가장 먼저 발표하실 분은 마법 이론파의 와이즈그로브 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_P1 / description / 3024 |
| 가장 먼저 발표할 분은 마법 이론파의 와이즈그로브 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_C1 / description / 3067 |
| 가장 먼저 발표해 주실 분은 마법 이론파의 와이즈그로브 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_GB1 / description / 3173 |
| 첫 번째 발표자는 마법 이론파의 와이즈그로브 님입니다! | [Translation]Upgrade_Action_Name / A13Competition_GA1 / description / 3118 |

<a id="ja-68b8534faca6"></a>

### JA-68b8534faca6 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> む？客人か？ふむ...。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 뭐지? 손님인가? 흠... | [Translation]Upgrade_Action_Name / talkSpearsmithA / description / 2304 |
| 음? 손님인가? 흠... | [Translation]Upgrade_Action_Name / talkSpearsmithB / description / 3728 |

<a id="ja-a127f918aeb6"></a>

### JA-a127f918aeb6 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> もうできることは無いし、助けてくれる人もいない… もし自分がもっと強くて、母を救えていたら...

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 내가 할 수 있는 일은 없고, 나를 도와줄 이도 없어… 내가 조금만 더 강해서 어머니를 구할 수 있었다면. | [Translation]Upgrade_Action_Name / saveNornC7B / description / 3966<br>[Translation]Upgrade_Action_Name / saveNornC7C / description / 3967 |
| 내가 할 수 있는 일은 없고, 나를 도와줄 이도 없어… 내가 조금만 더 강해서 어머니를 구할 수 있었다면… | [Translation]Upgrade_Action_Name / saveNornC7A / description / 3963 |

<a id="ja-e8048ee05554"></a>

### JA-e8048ee05554 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> もう邪魔はしないから。貯蔵庫に行って早く町民を安心させてあげて。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 더는 방해하지 않을 테니까. 창고로 가서 빨리 마을 주민들을 안심시켜 줘. 무엇보다 사람들의 안전이 최우선이니까. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3530 |
| 더는 방해하지 않을 테니까요. 창고로 가서 빨리 마을 주민들을 안심시켜 주세요. 무엇보다 사람들의 안전이 최우선이니까요. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3514 |

<a id="ja-3c9103f02bbd"></a>

### JA-3c9103f02bbd — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> もしエナジーが足らなければ、デフォルトスキルを使うことになる。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| "할당된 스킬"을 사용할 에너지가 부족한 경우, 기본 스킬이 사용됩니다. | [Translation]Dungeon_BattleLog / FatherD_dunC / name / 22 |
| 스킬을 사용할 에너지가 부족하면 기본 스킬이 사용됩니다. | [Translation]Dungeon_BattleLog / FatherD_senB / name / 11 |
| 스킬을 사용할 에너지가 부족한 경우, 기본 스킬이 사용됩니다. | [Translation]Announcement_All / fatherD2 / name / 10 |

<a id="ja-0fbf9228497e"></a>

### JA-0fbf9228497e — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> わかっているわよ。人間と魔物、どちらを優先するべきかなんて。そして、魔物の危険性もね。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 알겠어. 인간과 마물 중 무엇을 우선해야 하는지… 그리고 마물이 지닌 위험성도 말이지. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3523 |
| 알고 있어요. 인간과 마물 중 무엇을 우선해야 하는지. 그리고 마물이 얼마나 위험한지도요. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3507 |

<a id="ja-d579b2e4b2f2"></a>

### JA-d579b2e4b2f2 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> アクション

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 행동 | [Translation]Other_Name / Action / name / 107<br>[Translation]Statistics_Label / action / name / 5 |
| 행동력 | [Translation]Resource_Name / action / name / 4 |

<a id="ja-5d67686fa78e"></a>

### JA-5d67686fa78e — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> アジトを制圧する

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아지트 제압하기 | [Translation]Upgrade_Action_Name / suppressTheHideoutB / name / 1125 |
| 은신처 소탕하기 | [Translation]Upgrade_Action_Name / suppressTheHideoutA / name / 512 |

<a id="ja-67fa930c043b"></a>

### JA-67fa930c043b — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> アルダー様、ゴーレムが動き出していて、少々危険かと思うのですがいかがしょうか？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 알더 님, 골렘이 움직이기 시작했는데 이거 좀 위험하지 않나요? | [Translation]Upgrade_Action_Name / A13Competition_GB9 / description / 3205 |
| 알더 님, 골렘이 움직이기 시작했는데 좀 위험한 것 같지 않습니까? | [Translation]Upgrade_Action_Name / A13Competition_P9 / description / 3055<br>[Translation]Upgrade_Action_Name / A13Competition_C9 / description / 3098<br>[Translation]Upgrade_Action_Name / A13Competition_GA9 / description / 3150 |

<a id="ja-9af2f0eb4da0"></a>

### JA-9af2f0eb4da0 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> イアリと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이아리와 대화하기 | [Translation]Upgrade_Action_Name / A7EventK13 / name / 920<br>[Translation]Upgrade_Action_Name / A7EventL1 / name / 922<br>[Translation]Upgrade_Action_Name / A7EventL2 / name / 923<br>[Translation]Upgrade_Action_Name / talkIariA / name / 1137<br>[Translation]Upgrade_Action_Name / talkIariB / name / 1140 |
| 이아리와 대화하기 1/2 | [Translation]Upgrade_Action_Name / A7EventK1 / name / 908 |
| 이아리와 대화하기 1/3 | [Translation]Upgrade_Action_Name / C5IariEventA9 / name / 1632 |
| 이아리와 대화하기 1/4 | [Translation]Upgrade_Action_Name / A7EventL13 / name / 934<br>[Translation]Upgrade_Action_Name / tournament6win1 / name / 1043 |
| 이아리와 대화하기 2/2 | [Translation]Upgrade_Action_Name / A7EventK2 / name / 909 |
| 이아리와 대화하기 2/3 | [Translation]Upgrade_Action_Name / C5IariEventA10 / name / 1633 |
| 이아리와 대화하기 2/4 | [Translation]Upgrade_Action_Name / A7EventL14 / name / 935<br>[Translation]Upgrade_Action_Name / tournament6win2 / name / 1044 |
| 이아리와 대화하기 3/3 | [Translation]Upgrade_Action_Name / C5IariEventA11 / name / 1634 |
| 이아리와 대화하기 3/4 | [Translation]Upgrade_Action_Name / A7EventL15 / name / 936<br>[Translation]Upgrade_Action_Name / tournament6win3 / name / 1045 |
| 이아리와 대화하기 4/4 | [Translation]Upgrade_Action_Name / A7EventL16 / name / 937<br>[Translation]Upgrade_Action_Name / tournament6win4 / name / 1046 |

<a id="ja-321ec2ca44d4"></a>

### JA-321ec2ca44d4 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**직접 대조 (P2):** 같은 イルザ와의 대화인데 첫 단계만 '일사(이)와', 나머지는 '일사와'입니다. 한국어 이름에 붙은 '(이)'가 제목에 남아 있습니다. 단계 번호 차이만으로 설명되지 않습니다.

**일본어**

> イルザと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 일사(이)와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament3win1 / name / 1031 |
| 일사와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament3win2 / name / 1032 |
| 일사와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament3win3 / name / 1033 |
| 일사와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament3win4 / name / 1034 |

<a id="ja-f183aea095f3"></a>

### JA-f183aea095f3 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> インスタントアクションの効果

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 모든 즉시 행동 효과 | [Translation]Effect_Single / instant_effect / name / 23 |
| 임시 즉시 행동 효과 | [Translation]Quest_CompleteEffectTitle / instant_effect_mul / name / 17 |
| 즉시 행동 효과 | [Translation]Effect_Multiple / m_instant_effect / name / 8 |
| 즉시 행동 효과 (임시) | [Translation]Quest_CompleteEffect / instant_effect_mul / name / 17 |

<a id="ja-ad9ee7ee0b9b"></a>

### JA-ad9ee7ee0b9b — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> インターバル

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 간격 | [Translation]Other_Name / interval / name / 31 |
| 간격 :  | [Translation]Other_Name / interval_colon / name / 25 |
| 공격 속도 | [Translation]Status_Name / interval / name / 11 |

<a id="ja-0ef8eeaa9bd2"></a>

### JA-0ef8eeaa9bd2 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> インベントリ拡張

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 인벤토리 확장 | [Translation]Instant_Action_Name / weed / description / 65<br>[Translation]Instant_Action_Name / herb / description / 66<br>[Translation]Instant_Action_Name / mandragora / description / 67<br>[Translation]Instant_Action_Name / flower / description / 68<br>[Translation]Instant_Action_Name / wreath / description / 69<br>[Translation]Instant_Action_Name / medicine / description / 70<br>[Translation]Instant_Action_Name / spiritWater / description / 71<br>[Translation]Instant_Action_Name / wood / description / 72<br>[Translation]Instant_Action_Name / firewood / description / 73<br>[Translation]Instant_Action_Name / stone / description / 74<br>[Translation]Instant_Action_Name / scrapMetal / description / 75<br>[Translation]Instant_Action_Name / rareMetal / description / 76<br>[Translation]Instant_Action_Name / steel / description / 77<br>[Translation]Instant_Action_Name / mithril / description / 78<br>[Translation]Instant_Action_Name / pelt / description / 79<br>[Translation]Instant_Action_Name / leather / description / 80<br>[Translation]Instant_Action_Name / durableLeather / description / 81<br>[Translation]Instant_Action_Name / muddy_mucus / description / 82<br>[Translation]Instant_Action_Name / dung / description / 83<br>[Translation]Instant_Action_Name / manure / description / 84<br>[Translation]Instant_Action_Name / stench / description / 85<br>[Translation]Instant_Action_Name / smellySachet / description / 86<br>[Translation]Instant_Action_Name / magicFiber / description / 87<br>[Translation]Instant_Action_Name / dragonClaw / description / 88<br>[Translation]Instant_Action_Name / dragonLiver / description / 89<br>[Translation]Instant_Action_Name / wheat / description / 90<br>[Translation]Instant_Action_Name / bread / description / 91<br>[Translation]Instant_Action_Name / mushroom / description / 92<br>[Translation]Instant_Action_Name / apple / description / 93<br>[Translation]Instant_Action_Name / slimeJelly / description / 94<br>[Translation]Instant_Action_Name / wine / description / 95<br>[Translation]Instant_Action_Name / fish / description / 96<br>[Translation]Instant_Action_Name / salt / description / 97<br>[Translation]Instant_Action_Name / olive / description / 98<br>[Translation]Instant_Action_Name / honey / description / 99<br>[Translation]Instant_Action_Name / milk / description / 100<br>[Translation]Instant_Action_Name / butter / description / 101<br>[Translation]Instant_Action_Name / egg / description / 102<br>[Translation]Instant_Action_Name / beef / description / 103<br>[Translation]Instant_Action_Name / pork / description / 104<br>[Translation]Instant_Action_Name / chicken / description / 105<br>[Translation]Instant_Action_Name / mysteriousMeat / description / 106<br>[Translation]Instant_Action_Name / bakedApple / description / 107<br>[Translation]Instant_Action_Name / beefSteak / description / 108<br>[Translation]Instant_Action_Name / porkSteak / description / 109<br>[Translation]Instant_Action_Name / chickenSteak / description / 110<br>[Translation]Instant_Action_Name / meatFestival / description / 111<br>[Translation]Instant_Action_Name / grilledFish / description / 112<br>[Translation]Instant_Action_Name / anchovySandwich / description / 113<br>[Translation]Instant_Action_Name / honeyToast / description / 114<br>[Translation]Instant_Action_Name / honeyApple / description / 115<br>[Translation]Instant_Action_Name / butterToast / description / 116<br>[Translation]Instant_Action_Name / mushroomSaute / description / 117<br>[Translation]Instant_Action_Name / creamStew / description / 118<br>[Translation]Instant_Action_Name / meunier / description / 119<br>[Translation]Instant_Action_Name / baconEgg / description / 120<br>[Translation]Instant_Action_Name / iceCream / description / 121<br>[Translation]Instant_Action_Name / dessertCarnival / description / 122<br>[Translation]Instant_Action_Name / cactus / description / 123<br>[Translation]Instant_Action_Name / palm / description / 124<br>[Translation]Instant_Action_Name / elasticLeather / description / 125<br>[Translation]Instant_Action_Name / desertSaute / description / 126<br>[Translation]Instant_Action_Name / cactusSteak / description / 127<br>[Translation]Instant_Action_Name / driedFruit / description / 128<br>[Translation]Instant_Action_Name / potato / description / 134<br>[Translation]Instant_Action_Name / corn / description / 135<br>[Translation]Instant_Action_Name / griffonFeather / description / 136<br>[Translation]Instant_Action_Name / paper / description / 137<br>[Translation]Instant_Action_Name / book / description / 138<br>[Translation]Instant_Action_Name / bakedPotato / description / 139<br>[Translation]Instant_Action_Name / cornSoup / description / 140<br>[Translation]Instant_Action_Name / bean / description / 146<br>[Translation]Instant_Action_Name / ink / description / 147<br>[Translation]Instant_Action_Name / beer / description / 148<br>[Translation]Instant_Action_Name / beanSoup / description / 149<br>[Translation]Instant_Action_Name / royalHerb / description / 150<br>[Translation]Instant_Action_Name / virtue / description / 157<br>[Translation]Instant_Action_Name / evil / description / 158<br>[Translation]Instant_Action_Name / scrapBone / description / 159<br>[Translation]Instant_Action_Name / bone / description / 160<br>[Translation]Instant_Action_Name / holyBone / description / 161<br>[Translation]Instant_Action_Name / crayfish / description / 162<br>[Translation]Instant_Action_Name / crayfishStew / description / 163<br>[Translation]Instant_Action_Name / poisonWeed / description / 164<br>[Translation]Instant_Action_Name / bamboo / description / 172<br>[Translation]Instant_Action_Name / bambooShoot / description / 173<br>[Translation]Instant_Action_Name / hotStone / description / 174<br>[Translation]Instant_Action_Name / rice / description / 175<br>[Translation]Instant_Action_Name / cookedRice / description / 176<br>[Translation]Instant_Action_Name / dragonsLiquor / description / 177<br>[Translation]Instant_Action_Name / riceBall / description / 178<br>[Translation]Instant_Action_Name / rockGrilledSteak / description / 179<br>[Translation]Instant_Action_Name / max_magicStone / description / 183<br>[Translation]Instant_Action_Name / max_oopart / description / 184<br>[Translation]Instant_Action_Name / max_pieceOfOopart / description / 185<br>[Translation]Instant_Action_Name / max_artificialOopart / description / 186<br>[Translation]Instant_Action_Name / max_blueberry / description / 187<br>[Translation]Instant_Action_Name / max_blueberryPie / description / 188<br>[Translation]Instant_Action_Name / max_lemon / description / 194<br>[Translation]Instant_Action_Name / max_tomato / description / 195<br>[Translation]Instant_Action_Name / max_dragonNoodles / description / 196<br>[Translation]Instant_Action_Name / max_mushroomPizza / description / 197<br>[Translation]Instant_Action_Name / max_honeyLemonMead / description / 198<br>[Translation]Instant_Action_Name / max_slimePancake / description / 199<br>[Translation]Instant_Action_Name / max_heftyLoaf / description / 200<br>[Translation]Instant_Action_Name / max_cheese / description / 201<br>[Translation]Instant_Action_Name / twiceSmokedFish / description / 203 |
| 인벤토리를 확장합니다. | [Translation]Upgrade_Action_Name / inventoryExpansion1 / description / 1392<br>[Translation]Upgrade_Action_Name / inventoryExpansion2 / description / 1394<br>[Translation]Upgrade_Action_Name / inventoryExpansion3 / description / 1396<br>[Translation]Upgrade_Action_Name / inventoryExpansion4 / description / 1398<br>[Translation]Upgrade_Action_Name / inventoryExpansion5 / description / 1400<br>[Translation]Upgrade_Action_Name / inventoryExpansion6 / description / 1402<br>[Translation]Upgrade_Action_Name / inventoryExpansion7 / description / 1404<br>[Translation]Upgrade_Action_Name / inventoryExpansionCuisine1 / description / 1406<br>[Translation]Upgrade_Action_Name / inventoryExpansionCuisine2 / description / 1408<br>[Translation]Upgrade_Action_Name / inventoryExpansionCuisine3 / description / 1410<br>[Translation]Upgrade_Action_Name / inventoryExpansion8 / description / 1412<br>[Translation]Upgrade_Action_Name / inventoryExpansion9 / description / 1953<br>[Translation]Upgrade_Action_Name / inventoryExtra9 / description / 1954<br>[Translation]Upgrade_Action_Name / inventoryExpansion10 / description / 2183<br>[Translation]Upgrade_Action_Name / inventoryExtra10 / description / 2184<br>[Translation]Upgrade_Action_Name / inventoryExpansion11 / description / 2539<br>[Translation]Upgrade_Action_Name / inventoryExtra11 / description / 2540<br>[Translation]Upgrade_Action_Name / A13_inventoryExpansion / description / 3267<br>[Translation]Upgrade_Action_Name / A14_inventoryExpansion / description / 3718<br>[Translation]Upgrade_Action_Name / A15_inventoryExpansion / description / 4271 |

<a id="ja-cc8a6c072846"></a>

### JA-cc8a6c072846 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> エギルと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 에길과 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament1win1 / name / 1023 |
| 에길과 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament1win2 / name / 1024 |
| 에길과 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament1win3 / name / 1025 |
| 에길과 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament1win4 / name / 1026 |

<a id="ja-a9a9f5757de6"></a>

### JA-a9a9f5757de6 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> エナジーを使うと強力な"スキル"を使うことができる。スキルはパーティタブの"技"から選べるぞ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 에너지를 소모하면 더 강력한 "스킬"을 사용할 수 있습니다. "파티" 탭에서 동료의 "스킬" 버튼을 클릭해 스킬을 지정할 수 있어요. | [Translation]Dungeon_BattleLog / FatherD_senA / name / 10 |
| 에너지를 소모하여 더욱 강력한 "스킬"을 사용할 수 있습니다. '파티' 탭에서 동료의 "스킬" 버튼을 클릭하여 스킬을 지정할 수 있습니다. | [Translation]Announcement_All / fatherD1 / name / 9 |

<a id="ja-d6fb4911d4ca"></a>

### JA-d6fb4911d4ca — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> エリクサーを使う

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 노에게 엘릭서 주기 | [Translation]Upgrade_Action_Name / saveNornC7D / name / 3968 |
| 엘릭서 사용 | [Translation]Upgrade_Action_Name / useElixir / name / 1185 |

<a id="ja-d3c755f4ef6e"></a>

### JA-d3c755f4ef6e — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> オッタルと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 오타르와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament7win1 / name / 1047 |
| 오타르와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament7win2 / name / 1048 |
| 오타르와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament7win3 / name / 1049 |
| 오타르와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament7win4 / name / 1050 |

<a id="ja-f1ecfe219db8"></a>

### JA-f1ecfe219db8 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> オフラインボーナス+

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 오프라인 보너스% | [Translation]Upgrade_Action_Name / A13_mOffline_AW / name / 3264 |
| 오프라인 보너스+ | [Translation]Upgrade_Action_Name / offline_research_add1_ar / name / 1097<br>[Translation]Upgrade_Action_Name / offline_research_add1_sin / name / 1313<br>[Translation]Upgrade_Action_Name / offline_research_add2_sin / name / 1531<br>[Translation]Upgrade_Action_Name / offline_research_add2_ar / name / 1536<br>[Translation]Upgrade_Action_Name / offline_research_add3_sin / name / 1949<br>[Translation]Upgrade_Action_Name / offline_research_add4_sin / name / 2173<br>[Translation]Upgrade_Action_Name / offline_research_add5_sin / name / 2482<br>[Translation]Upgrade_Action_Name / offline_research_add3_ar / name / 2489<br>[Translation]Upgrade_Action_Name / offline_research_add6_sin / name / 4387 |

<a id="ja-15bf8cafbb4b"></a>

### JA-15bf8cafbb4b — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P2):** 같은 オフラインボーナス加算倍率가 오프라인 보너스 가산 계수/가산 배율로 갈립니다. 도움말과 실제 효과의 명칭을 함께 대조할 대상입니다.

**일본어**

> オフラインボーナス加算倍率を増やす。詳しくはヘルプセクションのオフラインボーナスのページをご覧ください。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| "오프라인 보너스 가산 계수"의 수치를 증가시킵니다. 자세한 내용은 오프라인 보너스의 도움말 페이지를 참고하세요. | [Translation]Upgrade_Action_Name / offline_research_add1_ar / description / 1097<br>[Translation]Upgrade_Action_Name / offline_research_add1_sin / description / 1313<br>[Translation]Upgrade_Action_Name / offline_research_add2_sin / description / 1531<br>[Translation]Upgrade_Action_Name / offline_research_add2_ar / description / 1536<br>[Translation]Upgrade_Action_Name / offline_research_add3_sin / description / 1949<br>[Translation]Upgrade_Action_Name / offline_research_add4_sin / description / 2173<br>[Translation]Upgrade_Action_Name / offline_research_add5_sin / description / 2482<br>[Translation]Upgrade_Action_Name / offline_research_add3_ar / description / 2489 |
| '오프라인 보너스 가산 배율'을 증가시킵니다. 자세한 내용은 도움말의 오프라인 보너스 항목을 참고하세요. | [Translation]Upgrade_Action_Name / offline_research_add6_sin / description / 4387 |

<a id="ja-9aa588992500"></a>

### JA-9aa588992500 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**직접 대조 (P2):** 동일한 オートやる気使用 기능명이 의지 자동 투자/자동 의지 공헌/자동 헌신(의지)로 갈라집니다. 기능 해금 항목과 실제 UI 라벨을 같은 용어로 정리할 후보입니다.

**일본어**

> オートやる気使用

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 의지 자동 투자 | [Translation]Upgrade_Action_Name / autoDevote_ar / name / 1067 |
| 자동 의지 공헌 | [Translation]Other_Name / Auto_Devote / name / 373 |
| 자동 헌신(의지) | [Translation]Other_Name / activated_autoDevote / name / 307 |

<a id="ja-397422ad9ff5"></a>

### JA-397422ad9ff5 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P1):** 일본어는 자동 레벨업으로 한 번에 레벨업할 수 있는 양을 늘린다는 설명입니다. 한국어는 '소모되는 씨앗의 양', '사용하는 씨앗의 양', '오르는 양'으로 갈라집니다. 슬롯 수는 증가하지 않는다는 공통 조건은 보존되어 있습니다. 영어의 차이가 한국어 설명 대상으로 이어졌습니다.

**일본어**

> オートレベルアップにより一度にレベルアップできる量を増やす。
> 注意：スロット数は増えません

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 자동 레벨업 시 매번 소모되는 씨앗의 양을 증가시킵니다.<br>참고: 자동 레벨업 슬롯 수는 증가하지 않습니다. | [Translation]Upgrade_Action_Name / autoLevelUpAmount_ar / description / 1101 |
| 자동 레벨업 시 한 번에 사용하는 씨앗의 양을 증가시킵니다.<br>참고: 자동 레벨업 슬롯 수는 증가하지 않습니다. | [Translation]Instant_Action_Name / auto_levelup_amount_add_aw / description / 53 |
| 자동 레벨업 시 한 번에 오르는 양을 증가시킵니다.<br>참고: 자동 레벨업 슬롯 수는 증가하지 않습니다. | [Translation]Upgrade_Action_Name / autoLevelUpAmount2_ar / description / 1307 |

<a id="ja-6e01796b1a29"></a>

### JA-6e01796b1a29 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> キャンプを終了する

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 캠프 종료 1 | [Translation]Upgrade_Action_Name / endTheCamp1 / name / 1362 |
| 캠프 종료 2 | [Translation]Upgrade_Action_Name / endTheCamp2 / name / 1363 |

<a id="ja-4af796ca2888"></a>

### JA-4af796ca2888 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> キュースロットの数は、次の怠惰の設定変更後に更新されます。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 대기열 슬롯 수는 '나태' 항목의 설정을 변경한 후에 업데이트됩니다. | [Translation]Announcement_All / a_onQueueSlotNumberChanged / name / 4 |
| 대기열 슬롯 수는 나태에서 칸을 편집한 후에 업데이트됩니다. | [Translation]Sentence_All / OnQueueSlotNumberChanged / name / 265 |

<a id="ja-78b6fb66d137"></a>

### JA-78b6fb66d137 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ギルドに依頼を達成したことを報告しに行こう。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 길드에 의뢰를 완수했다고 보고하러 가자. | [Translation]Upgrade_Action_Name / A13ReportAchievements / description / 3258<br>[Translation]Upgrade_Action_Name / A14ReportAchievements / description / 3713 |
| 의뢰를 완수했다고 길드에 보고하러 가자. | [Translation]Upgrade_Action_Name / reportAchievementsA / description / 270<br>[Translation]Upgrade_Action_Name / reportAchievementsB / description / 276<br>[Translation]Upgrade_Action_Name / reportAchievementsC / description / 280<br>[Translation]Upgrade_Action_Name / reportAchievementsD / description / 284<br>[Translation]Upgrade_Action_Name / reportAchievementsE / description / 290<br>[Translation]Upgrade_Action_Name / reportAchievementsF / description / 1417<br>[Translation]Upgrade_Action_Name / reportAchievementsG / description / 1731<br>[Translation]Upgrade_Action_Name / reportAchievementsH / description / 1991<br>[Translation]Upgrade_Action_Name / reportAchievementsI / description / 2336 |

<a id="ja-66e1c6c96721"></a>

### JA-66e1c6c96721 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> クエストスピード

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 퀘스트 속도 | [Translation]Effect_Single / quest_speed / name / 54 |
| 퀘스트 속도 배율 | [Translation]Wrath_Stat / QuestSpeedMultiplier / name / 6 |

<a id="ja-30a86afe339b"></a>

### JA-30a86afe339b — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> クリスタルコンバーター効率

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 임시 크리스탈 변환 효율 | [Translation]Quest_CompleteEffectTitle / equipment_gold_mul / name / 8 |
| 크리스탈 변환 효율 (임시) | [Translation]Quest_CompleteEffect / equipment_gold_mul / name / 8 |

<a id="ja-6d77dea3e9af"></a>

### JA-6d77dea3e9af — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**직접 대조 (P2):** 그림힐트와 대화하기 1/4~3/4 다음의 4/4에서만 그림힐드로 바뀝니다. 단순 대화 단계 차이에 더해 인물명 표기 차이가 있습니다.

**일본어**

> グリムヒルトと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 그림힐드와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament9win4 / name / 1058 |
| 그림힐트와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament9win1 / name / 1055 |
| 그림힐트와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament9win2 / name / 1056 |
| 그림힐트와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament9win3 / name / 1057 |

<a id="ja-0d15c15e4415"></a>

### JA-0d15c15e4415 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> シスターと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 수녀와 대화하기 | [Translation]Upgrade_Action_Name / talkSisterA / name / 552<br>[Translation]Upgrade_Action_Name / talkSisterB / name / 555<br>[Translation]Upgrade_Action_Name / talkSisterC / name / 572<br>[Translation]Upgrade_Action_Name / talkSisterG / name / 1191<br>[Translation]Upgrade_Action_Name / talkSisterH / name / 1197<br>[Translation]Upgrade_Action_Name / talkSisterI / name / 1202 |
| 수녀와 대화하기 1/3 | [Translation]Upgrade_Action_Name / talkSisterD / name / 1181 |
| 수녀와 대화하기 2/3 | [Translation]Upgrade_Action_Name / talkSisterE / name / 1182 |
| 수녀와 대화하기 3/3 | [Translation]Upgrade_Action_Name / talkSisterF / name / 1183 |

<a id="ja-23f1e8f9d0cd"></a>

### JA-23f1e8f9d0cd — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> スキップ

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 막혔을 때 스킵 | [Translation]Other_Name / Skip_if_stuck / name / 224 |
| 스킵 | [Translation]Other_Name / Enable_Skip / name / 378 |

<a id="ja-bc30238ae718"></a>

### JA-bc30238ae718 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> ステータス

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 능력치 | [Translation]Effect_Multiple / m_status / name / 3<br>[Translation]Statistics_Label / party_stats / name / 16 |
| 상태 | [Translation]Other_Name / Status / name / 72 |

<a id="ja-95f3a2d09a62"></a>

### JA-95f3a2d09a62 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> ステータス+

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 능력치 상승 | [Translation]Instant_Action_Name / status_base_ar / name / 50 |
| 능력치% | [Translation]Upgrade_Action_Name / statusMul1_sin / name / 1109<br>[Translation]Upgrade_Action_Name / statusMul2_sin / name / 1308<br>[Translation]Upgrade_Action_Name / statusMul3_sin / name / 1527<br>[Translation]Upgrade_Action_Name / statusMul4_sin / name / 1946<br>[Translation]Upgrade_Action_Name / statusMul5_sin / name / 2170<br>[Translation]Upgrade_Action_Name / statusMul6_sin / name / 2479<br>[Translation]Upgrade_Action_Name / statusMul7_sin / name / 4384 |
| 능력치+ | [Translation]Upgrade_Action_Name / statusAdd1_ar / name / 1071<br>[Translation]Upgrade_Action_Name / statusAdd2_ar / name / 1079<br>[Translation]Upgrade_Action_Name / statusAdd3_ar / name / 1089<br>[Translation]Upgrade_Action_Name / statusAdd4_ar / name / 1095<br>[Translation]Upgrade_Action_Name / statusAdd5_ar / name / 1098<br>[Translation]Upgrade_Action_Name / statusAdd6_ar / name / 1302<br>[Translation]Upgrade_Action_Name / statusAdd7_ar / name / 1535<br>[Translation]Upgrade_Action_Name / statusAdd8_ar / name / 1940<br>[Translation]Upgrade_Action_Name / statusAdd9_ar / name / 2177<br>[Translation]Upgrade_Action_Name / statusAdd10_ar / name / 2483<br>[Translation]Upgrade_Action_Name / A13_status_AW / name / 3260<br>[Translation]Upgrade_Action_Name / A14_status_AW / name / 3719<br>[Translation]Upgrade_Action_Name / A15_status_AW / name / 4263 |

<a id="ja-21d19ecc5355"></a>

### JA-21d19ecc5355 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> スミスの村は聖剣の勇者の誕生の地にして、朽ちた聖剣を再生した名誉ある村として、賑わいを見せた。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 대장장이 마을은 성검의 용사가 탄생한 곳이자 썩어 가던 성검을 되살려낸 명예로운 마을로서 금세 활기를 띠게 되었다. | [Translation]Upgrade_Action_Name / C5FeniaEventALT6 / description / 1660 |
| 대장장이 마을은 성검의 용사가 태어난 곳이자, 낡고 녹슨 성검을 되살려낸 명예로운 마을로서 엄청난 활기를 띠었다. | [Translation]Upgrade_Action_Name / C5IariEventALT6 / description / 1641 |

<a id="ja-3f86834e2233"></a>

### JA-3f86834e2233 — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> ダンジョンの報酬

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 던전 보상 | [Translation]Effect_Single / dungeon_reward / name / 26<br>[Translation]Other_Name / Dungeon_reward / name / 118 |
| 던전 보상 (임시) | [Translation]Quest_CompleteEffect / dungeon_reward_mul / name / 16 |
| 임시 던전 보상 | [Translation]Quest_CompleteEffectTitle / dungeon_reward_mul / name / 16 |

<a id="ja-a80e935966dc"></a>

### JA-a80e935966dc — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P1):** 동일한 エルダートレント 설명인데 elderTreantB에만 '액체로 된 트렌트'가 등장합니다. 일본어에는 액체라는 수식이 없고 트렌트를 조종하고 숙성된 과즙을 뿌린다는 내용입니다. 영어의 'of liquid'가 한국어에 반영된 사례입니다.

**일본어**

> トレントを操り相手の動きを妨害し、熟成した果汁をばらまき混乱させる。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 액체로 된 트렌트를 조종해 적의 이동을 방해하고, 숙성된 수액을 뿌려 혼란스럽게 만듭니다. | [Translation]Dungeon_EnemyName / elderTreantB / description / 127 |
| 트렌트들을 조종해 적의 이동을 방해하고, 잘 익은 과일즙을 뿌려 혼란에 빠뜨린다. | [Translation]Dungeon_EnemyName / elderTreant / description / 44 |

<a id="ja-8754e5b46524"></a>

### JA-8754e5b46524 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> ナルヴィと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 나르비와 대화하기 | [Translation]Upgrade_Action_Name / talkNarviG / name / 3791 |
| 나르비와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament8win1 / name / 1051 |
| 나르비와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament8win2 / name / 1052 |
| 나르비와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament8win3 / name / 1053 |
| 나르비와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament8win4 / name / 1054 |

<a id="ja-9dee61345523"></a>

### JA-9dee61345523 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> ナーリと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 나리와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament2win1 / name / 1027 |
| 나리와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament2win2 / name / 1028 |
| 나리와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament2win3 / name / 1029 |
| 나리와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament2win4 / name / 1030 |

<a id="ja-ad2478b45226"></a>

### JA-ad2478b45226 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (context):** 같은 일본어 공통 패시브 설명이지만 대상은 블레이징 오라/사안으로 다릅니다. 각기 다른 영어 추가 묘사가 한국어에 반영되어 있습니다. 원문에 없는 묘사를 허용할지의 검토와 별개로, 서로 다른 개체의 설명을 같은 이름으로 자동 합쳐서는 안 됩니다.

**일본어**

> パーティに編成できないが、常にPassiveSkillがはたらく。レベルに上限がない。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아군을 따라다니며 적들을 위협하는 눈입니다. 파티에 편성할 수는 없지만 패시브 스킬이 상시 적용됩니다. 레벨 제한이 없습니다. | [Translation]Dungeon_AllyName / infinity2 / description / 70 |
| 오라가 강력하게 타오릅니다. 파티에 편성할 수는 없지만 패시브 스킬이 상시 적용됩니다. 레벨 제한이 없습니다. | [Translation]Dungeon_AllyName / infinity1 / description / 66 |

<a id="ja-e5abe3ee0e41"></a>

### JA-e5abe3ee0e41 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**직접 대조 (P3):** 동일한 ピン이 고정/핀으로 달라집니다. 핀 기능의 옵션·필터·도움말에서 쓰는 용어를 대조할 후보입니다.

**일본어**

> ピン

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 고정 | [Translation]SelectionWord_Name / pin_item / name / 21 |
| 핀 | [Translation]Dungeon_EnemySkillName / pinning / name / 322 |

<a id="ja-c5934fa0d71d"></a>

### JA-c5934fa0d71d — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> フィーリと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 필리와 대화하기 | [Translation]Upgrade_Action_Name / A13Fili_CompositeMagic / name / 2960<br>[Translation]Upgrade_Action_Name / A13Fili_CompositeMagicB2 / name / 2965<br>[Translation]Upgrade_Action_Name / A13AfterCompetition_GA5 / name / 3172<br>[Translation]Upgrade_Action_Name / A13AfterCompetition_GB5 / name / 3227 |
| 필리와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament5win1 / name / 1039 |
| 필리와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament5win2 / name / 1040 |
| 필리와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament5win3 / name / 1041 |
| 필리와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament5win4 / name / 1042 |

<a id="ja-c11dcbff6f5d"></a>

### JA-c11dcbff6f5d — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> フェニア

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 페니아 | [Translation]Dungeon_AllyName / npcC / name / 9<br>[Translation]Dungeon_EnemyName / student10 / name / 60<br>[Translation]Upgrade_Action_Name / A7EventG1 / name / 1268<br>[Translation]Upgrade_Action_Name / C5FeniaEventA10 / name / 1652<br>[Translation]Upgrade_Action_Name / C5FeniaEventB11 / name / 1669 |
| 페니아 1/2 | [Translation]Upgrade_Action_Name / C5FeniaEventB5 / name / 1663<br>[Translation]Upgrade_Action_Name / C5FeniaEventB8 / name / 1666 |
| 페니아 2/2 | [Translation]Upgrade_Action_Name / C5FeniaEventB6 / name / 1664<br>[Translation]Upgrade_Action_Name / C5FeniaEventB9 / name / 1667 |

<a id="ja-45370e5c397a"></a>

### JA-45370e5c397a — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> フェニアと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 페니아에게 대답하기 | [Translation]Upgrade_Action_Name / talkFeniaC8 / name / 1152 |
| 페니아와 대화하기 | [Translation]Upgrade_Action_Name / talkFeniaA / name / 1207<br>[Translation]Upgrade_Action_Name / talkFeniaB / name / 1235<br>[Translation]Upgrade_Action_Name / talkFeniaC / name / 1240<br>[Translation]Upgrade_Action_Name / talkFeniaD / name / 1241<br>[Translation]Upgrade_Action_Name / talkFeniaE / name / 1243<br>[Translation]Upgrade_Action_Name / talkFeniaF / name / 1244<br>[Translation]Upgrade_Action_Name / C5FeniaEventA9 / name / 1651<br>[Translation]Upgrade_Action_Name / talkFeniaBB / name / 4327<br>[Translation]Upgrade_Action_Name / talkFeniaCB / name / 4330 |
| 페니아와 대화하기 1/17 | [Translation]Upgrade_Action_Name / talkFeniaC4 / name / 1148 |
| 페니아와 대화하기 1/2 | [Translation]Upgrade_Action_Name / C5FeniaEventA2 / name / 1644 |
| 페니아와 대화하기 1/3 | [Translation]Upgrade_Action_Name / talkFeniaC1 / name / 1145<br>[Translation]Upgrade_Action_Name / talkFeniaD1 / name / 1166<br>[Translation]Upgrade_Action_Name / C5EventC2 / name / 1577 |
| 페니아와 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament10win1 / name / 1059<br>[Translation]Upgrade_Action_Name / talkFeniaB1 / name / 1141 |
| 페니아와 대화하기 10/17 | [Translation]Upgrade_Action_Name / talkFeniaC14 / name / 1158 |
| 페니아와 대화하기 11/17 | [Translation]Upgrade_Action_Name / talkFeniaC15 / name / 1159 |
| 페니아와 대화하기 12/17 | [Translation]Upgrade_Action_Name / talkFeniaC16 / name / 1160 |
| 페니아와 대화하기 13/17 | [Translation]Upgrade_Action_Name / talkFeniaC17 / name / 1161 |
| 페니아와 대화하기 14/17 | [Translation]Upgrade_Action_Name / talkFeniaC18 / name / 1162 |
| 페니아와 대화하기 15/17 | [Translation]Upgrade_Action_Name / talkFeniaC19 / name / 1163 |
| 페니아와 대화하기 16/17 | [Translation]Upgrade_Action_Name / talkFeniaC20 / name / 1164 |
| 페니아와 대화하기 17/17 | [Translation]Upgrade_Action_Name / talkFeniaC21 / name / 1165 |
| 페니아와 대화하기 2/17 | [Translation]Upgrade_Action_Name / talkFeniaC5 / name / 1149 |
| 페니아와 대화하기 2/2 | [Translation]Upgrade_Action_Name / C5FeniaEventA3 / name / 1645 |
| 페니아와 대화하기 2/3 | [Translation]Upgrade_Action_Name / talkFeniaC2 / name / 1146<br>[Translation]Upgrade_Action_Name / talkFeniaD2 / name / 1167<br>[Translation]Upgrade_Action_Name / C5EventC3 / name / 1578 |
| 페니아와 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament10win2 / name / 1060<br>[Translation]Upgrade_Action_Name / talkFeniaB2 / name / 1142 |
| 페니아와 대화하기 3/17 | [Translation]Upgrade_Action_Name / talkFeniaC6 / name / 1150 |
| 페니아와 대화하기 3/3 | [Translation]Upgrade_Action_Name / talkFeniaC3 / name / 1147<br>[Translation]Upgrade_Action_Name / talkFeniaD3 / name / 1168<br>[Translation]Upgrade_Action_Name / C5EventC4 / name / 1579 |
| 페니아와 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament10win3 / name / 1061<br>[Translation]Upgrade_Action_Name / talkFeniaB3 / name / 1143 |
| 페니아와 대화하기 4/17 | [Translation]Upgrade_Action_Name / talkFeniaC7 / name / 1151 |
| 페니아와 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament10win4 / name / 1062<br>[Translation]Upgrade_Action_Name / talkFeniaB4 / name / 1144 |
| 페니아와 대화하기 5/17 | [Translation]Upgrade_Action_Name / talkFeniaC9 / name / 1153 |
| 페니아와 대화하기 6/17 | [Translation]Upgrade_Action_Name / talkFeniaC10 / name / 1154 |
| 페니아와 대화하기 7/17 | [Translation]Upgrade_Action_Name / talkFeniaC11 / name / 1155 |
| 페니아와 대화하기 8/17 | [Translation]Upgrade_Action_Name / talkFeniaC12 / name / 1156 |
| 페니아와 대화하기 9/17 | [Translation]Upgrade_Action_Name / talkFeniaC13 / name / 1157 |

<a id="ja-d761efa5f854"></a>

### JA-d761efa5f854 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> ベストラと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 베스트라와 대화하기 | [Translation]Upgrade_Action_Name / A9EventU5 / name / 1485 |
| 베스트라와 대화하기 1/2 | [Translation]Upgrade_Action_Name / A9EventT1 / name / 1457 |
| 베스트라와 대화하기 2/2 | [Translation]Upgrade_Action_Name / A9EventT2 / name / 1458 |

<a id="ja-f57169757539"></a>

### JA-f57169757539 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> ポーションを使う

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 노른에게 포션 주기 | [Translation]Upgrade_Action_Name / saveNornC7A / name / 3961 |
| 포션 사용 | [Translation]Upgrade_Action_Name / usePotion / name / 1186 |

<a id="ja-3bd17627ebdd"></a>

### JA-3bd17627ebdd — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> リサーチのドロップ量

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 연구 드롭량 (임시) | [Translation]Quest_CompleteEffect / research_drop_mul / name / 7 |
| 임시 연구 드롭량 | [Translation]Quest_CompleteEffectTitle / research_drop_mul / name / 7 |

<a id="ja-77cc7978ce44"></a>

### JA-77cc7978ce44 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> ループアクションのスピード

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 모든 반복 행동 속도 | [Translation]Effect_Single / loop_speed / name / 25 |
| 반복 행동 속도 | [Translation]Effect_Multiple / m_loop_speed / name / 10 |

<a id="ja-71fed2f3979e"></a>

### JA-71fed2f3979e — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ループアクションのスピード、ダンジョンのインターバル、攻撃スピードが遅くなります。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 반복 행동 속도, 던전 리셋 속도, 층 변경 속도 및 공격 속도가 느려집니다. | [Translation]Pride_Name / slowSpeedB / description / 49<br>[Translation]Pride_Name / slowSpeedC / description / 50<br>[Translation]Pride_Name / slowSpeedD / description / 51<br>[Translation]Pride_Name / slowSpeedE / description / 52<br>[Translation]Pride_Name / slowSpeedF / description / 53<br>[Translation]Pride_Name / slowSpeedG / description / 54<br>[Translation]Pride_Name / slowSpeedH / description / 55<br>[Translation]Pride_Name / slowSpeedI / description / 56 |
| 반복 행동 속도, 던전 초기화 속도, 층 변경 속도 및 공격 속도가 느려집니다. | [Translation]Pride_Restriction / slowSpeed / name / 6 |

<a id="ja-61fda74d0fc9"></a>

### JA-61fda74d0fc9 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> ループアクションの効果

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 모든 반복 행동 효과 | [Translation]Effect_Single / loop_effect / name / 24 |
| 반복 행동 효과 | [Translation]Effect_Multiple / m_loop_effect / name / 9 |
| 반복 행동 효과 (임시) | [Translation]Quest_CompleteEffect / loop_effct_mul / name / 18 |
| 임시 반복 행동 효과 | [Translation]Quest_CompleteEffectTitle / loop_effct_mul / name / 18 |

<a id="ja-cd9fde110070"></a>

### JA-cd9fde110070 — spacing-only

한국어의 띄어쓰기·줄바꿈만 다릅니다.

**직접 대조 (P3):** レベルアップ의 한국어가 레벨 업/레벨업으로 다릅니다. 의미 차이는 없는 띄어쓰기 사례입니다.

**일본어**

> レベルアップ

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 레벨 업 | [Translation]Element_Name / levelUp_party / name / 20 |
| 레벨업 | YC_HelpSection / levelup_party / Title / 11 |

<a id="ja-fda532b891ed"></a>

### JA-fda532b891ed — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> ロヴァルと話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 로발과 대화하기 1/4 | [Translation]Upgrade_Action_Name / tournament4win1 / name / 1035 |
| 로발과 대화하기 2/4 | [Translation]Upgrade_Action_Name / tournament4win2 / name / 1036 |
| 로발과 대화하기 3/4 | [Translation]Upgrade_Action_Name / tournament4win3 / name / 1037 |
| 로발과 대화하기 4/4 | [Translation]Upgrade_Action_Name / tournament4win4 / name / 1038 |

<a id="ja-b3a20fd6f0b2"></a>

### JA-b3a20fd6f0b2 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> ワシらが作ったのは全属性の魔法行使を容易にする「エレメンタルワンド」じゃ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 우리 노인네들이 만든 것은 모든 속성 마법의 행사를 용이하게 하는 "엘리멘탈 완드"라네. | [Translation]Upgrade_Action_Name / A13Competition_P2 / description / 3025 |
| 우리가 만든 것은 모든 속성의 마법을 손쉽게 사용할 수 있게 해주는 '엘리멘탈 완드'라네. | [Translation]Upgrade_Action_Name / A13Competition_C2 / description / 3068 |
| 우리들이 만든 것은 모든 속성 마법의 행사를 용이하게 해주는 '엘리멘탈 완드'라네. | [Translation]Upgrade_Action_Name / A13Competition_T6 / description / 2994 |
| 우리들이 만든 것은 모든 속성 마법의 행사를 용이하게 해주는 「엘리멘탈 완드」라네. | [Translation]Upgrade_Action_Name / A13Competition_GB2 / description / 3174 |
| 저희가 만든 것은 모든 속성 마법의 행사를 용이하게 해 주는 「엘리멘탈 완드」라네. | [Translation]Upgrade_Action_Name / A13Competition_GA2 / description / 3119 |

<a id="ja-321983cf1eee"></a>

### JA-321983cf1eee — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 一番の見所を選ぶのは難しい。やはりまずはこの大胸筋。機械のメタリックさを残しつつ、この俺の完璧ボディを可能な限り再現した。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어느 부분이 제일 멋진지 고르기는 어렵군. 우선은 이 대흉근이겠지. 기계 특유의 메탈릭한 느낌은 살리면서, 내 이 완벽한 육체를 최대한 재현해 냈다. | [Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3091 |
| 어느 부분이 최고라고 꼽기가 어렵군. 우선은 이 대흉근이지. 기계 특유의 메탈릭한 느낌을 살리면서도, 이 완벽한 내 몸매를 최대한 재현해 냈지. | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3197 |
| 어디가 가장 볼만할지 고르기는 어렵군. 역시 먼저 이 대흉근이겠지. 기계 특유의 메탈릭함을 남기면서, 이 완벽한 내 몸을 가능한 한 재현해 냈다. | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3005 |
| 어디가 하이라이트인지 고르기가 힘들군. 일단 대흉근부터 말해야겠지. 기계 특유의 금속 느낌을 살리면서, 내 이 완벽한 몸매를 최대한 재현해 냈지. | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3048 |
| 어디가 하이라이트인지 고르기는 어렵군. 우선은 이 대흉근이겠지. 기계 특유의 메탈릭함을 남기면서, 이 나의 완벽한 육체를 가능한 한 재현해 보았다. | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3142 |

<a id="ja-6eb04278a7fe"></a>

### JA-6eb04278a7fe — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 人を襲えば反撃にあうと本能でわかっていたのか、それとも本当に無駄な争いを避けようとしたのか。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 사람을 공격하면 반격을 받는다는 걸 본능적으로 알았던 걸까, 아니면 정말 쓸데없는 싸움을 피하고 싶었던 걸까. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3526 |
| 사람을 공격하면 반격을 받는다는 걸 본능적으로 알았던 걸까요, 아니면 정말로 쓸데없는 싸움을 피하고 싶었던 걸까요. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3510 |

<a id="ja-24be5fe6d7d1"></a>

### JA-24be5fe6d7d1 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 人間は恒久の安寧を願い、死を恐れた。死を克服することができれば安心できる。人々は非人道的な実験を始めた。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 인간은 영원한 안식을 바라며 죽음을 두려워했다. 죽음을 극복할 수만 있다면 두려움 없이 살 수 있을 것이라 여겼다. 그리하여 그들은 비인도적인 실험을 시작했다. | [Translation]Upgrade_Action_Name / A6EventC2 / description / 763 |
| 인간은 죽음을 두려워하며 영원한 마음의 평안을 갈망했습니다. 죽음을 극복할 수만 있다면 편안해질 것이라 생각했지요. 그리하여 그들은 비인도적인 실험을 시작했습니다. | [Translation]Upgrade_Action_Name / A4EventI5 / description / 657 |

<a id="ja-8c091d2fe5c4"></a>

### JA-8c091d2fe5c4 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 人類は魔王を撃退したことで、魔帝国へと人員を送り込むことができるようになった。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마왕이 쓰러지면서, 인류는 마왕국에 기사들을 파견할 수 있게 되었다. | [Translation]Upgrade_Action_Name / C5NornEventALT3 / description / 1602 |
| 인류는 마왕을 격퇴함으로써 마왕국으로 인력을 파견할 수 있게 되었다. | [Translation]Upgrade_Action_Name / C5NornEventBLT4 / description / 1620 |

<a id="ja-322a52d56ba7"></a>

### JA-322a52d56ba7 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 今回は依頼が無いかもしれない。でも行かないと確認することはできない。だから私はギルドへ行くのだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이번에는 의뢰가 없을지도 모른다. 하지만 직접 가보기 전에는 알 수 없는 법. 다시 길드로 향하자! | [Translation]Upgrade_Action_Name / goToTheGuildE / description / 286 |
| 이번에는 의뢰가 없을지도 모른다. 하지만 직접 확인해 보기 전엔 확실히 알 수 없다. 그러니 길드로 향하자. | [Translation]Upgrade_Action_Name / goToTheGuildF / description / 1413 |

<a id="ja-50ddbc9197d0"></a>

### JA-50ddbc9197d0 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 今回私たちが作成したのは、魔法攻撃への強力な耐性を持った杖、「アンチマジック・ワンド」です。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이번에 저희가 제작한 것은 마법 공격에 강력한 저항력을 지닌 지팡이, "안티매직 완드"입니다. | [Translation]Upgrade_Action_Name / A13Competition_P6 / description / 3037 |
| 이번에 저희가 제작한 것은 마법 공격에 강력한 저항력을 지닌 지팡이, 「안티매직 완드」입니다. | [Translation]Upgrade_Action_Name / A13Competition_T2 / description / 2982 |
| 이번에 저희가 제작한 것은 마법 공격에 대한 강력한 내성을 지닌 지팡이, 「안티매직 완드」입니다. | [Translation]Upgrade_Action_Name / A13Competition_GB4 / description / 3180 |
| 이번에 저희가 제작한 것은 마법 공격에 대한 강력한 저항력을 지닌 지팡이, '안티매직 완드'입니다. | [Translation]Upgrade_Action_Name / A13Competition_C4 / description / 3074 |
| 이번에 저희가 제작한 것은 마법 공격에 대한 강력한 저항력을 지닌 지팡이, 「안티매직 완드」입니다. | [Translation]Upgrade_Action_Name / A13Competition_GA4 / description / 3125 |

<a id="ja-3094d92c7c90"></a>

### JA-3094d92c7c90 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 今日までそんなこと完全に忘れていたが、暴走はあのパーツが原因だろう。いや、そうに違いねえ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 오늘까지 완전히 잊고 있었지만, 폭주의 원인은 분명 그 부품일 거야. 아니, 틀림없어. | [Translation]Upgrade_Action_Name / A13AfterCompetition_Three4 / description / 3117<br>[Translation]Upgrade_Action_Name / A13AfterCompetition_GB4 / description / 3225 |
| 오늘까지 완전히 잊고 있었지만, 폭주한 원인은 분명 그 부품일 거야. 아니, 틀림없어. | [Translation]Upgrade_Action_Name / A13AfterCompetition_GA4 / description / 3170 |

<a id="ja-70afd2f2c7ce"></a>

### JA-70afd2f2c7ce — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 以上でアルカナフォーラム、閉幕です！各関係者の方々、ご覧になってくださった方々、トラブルもありましたが、大変ありがとうございました！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이것으로 아르카나 포럼을 폐막합니다! 관계자 여러분과 관람해 주신 모든 분께, 여러 트러블은 있었지만 대단히 감사드립니다! | [Translation]Upgrade_Action_Name / A13Competition_P15 / description / 3066 |
| 이것으로 아르카나 포럼을 폐막합니다! 관계자 여러분과 관람해 주신 모든 분께, 여러 트러블이 있었지만 대단히 감사드립니다! | [Translation]Upgrade_Action_Name / A13Competition_C15 / description / 3109 |
| 이것으로 아르카나 포럼을 폐막합니다! 관계자 여러분과 관람해 주신 모든 분들께, 소소한 트러블은 있었지만 정말 고생 많으셨고 감사드립니다! | [Translation]Upgrade_Action_Name / A13Competition_GA16 / description / 3162 |
| 이것으로 아르카나 포럼을 폐막합니다! 관계자 여러분과 관람해 주신 분들께 감사드리며, 여러모로 우여곡절이 많았지만 정말 고생 많으셨습니다! | [Translation]Upgrade_Action_Name / A13Competition_T15 / description / 3023 |
| 이것으로 아르카나 포럼의 막을 내립니다! 관계자 여러분과 관람해 주신 모든 분께, 중간에 소소한 트러블은 있었지만 대단히 감사드린다는 말씀을 전합니다! | [Translation]Upgrade_Action_Name / A13Competition_GB16 / description / 3217 |

<a id="ja-fe4999d8180a"></a>

### JA-fe4999d8180a — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 何もしない

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아무것도 하지 않기 | [Translation]Upgrade_Action_Name / saveNornC7C / name / 3967 |
| 없음 | [Translation]Dungeon_EnemySkillName / DoNothing / name / 144 |

<a id="ja-140cc8f28393"></a>

### JA-140cc8f28393 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 作成には遺跡から見つかったオーパーツの力を利用しているのよ。私としてはその性質の解明にこそ興味があるけれど、それは今後の課題とするわ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 유적에서 발견된 오파츠의 힘을 빌려 만들었지. 개인적으로는 그 성질을 파헤치는 데 더 관심이 가지만, 그건 앞으로의 과제로 남겨두겠어. | [Translation]Upgrade_Action_Name / A13Competition_P4 / description / 3032 |
| 제작에는 유적에서 발견된 오파츠의 힘을 이용했어. 개인적으로는 그 성질을 규명하는 데 관심이 가지만, 그건 앞으로의 과제로 남겨두겠어. | [Translation]Upgrade_Action_Name / A13Competition_C6 / description / 3081 |
| 제작에는 유적에서 발견된 오파츠의 힘을 이용했어. 개인적으로는 그 성질을 규명하는 데 더 흥미가 있지만, 그건 앞으로의 과제로 남겨두겠어. | [Translation]Upgrade_Action_Name / A13Competition_T4 / description / 2989 |
| 제작에는 유적에서 발견된 오파츠의 힘을 이용했어. 나 개인적으로는 그 성질을 규명하는 데 관심이 있지만, 그건 앞으로의 과제로 미뤄두겠어. | [Translation]Upgrade_Action_Name / A13Competition_GA6 / description / 3132 |
| 제작에는 유적에서 발견된 오파츠의 힘을 이용했어. 내 입장에서는 그 성질을 규명하는 데 관심이 가지만, 그건 앞으로의 과제로 남겨두겠어. | [Translation]Upgrade_Action_Name / A13Competition_GB6 / description / 3187 |

<a id="ja-cdfd0b34e491"></a>

### JA-cdfd0b34e491 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 使用

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 바치기 | [Translation]Other_Name / devote / name / 15 |
| 사용 | [Translation]Other_Name / Use / name / 79 |

<a id="ja-f6cee1d647ed"></a>

### JA-f6cee1d647ed — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 使用者の魔法防御を飛躍的に高めることができます。作成にあたり魔物のリサーチを行いました。また、私たち自身で実証実験も何度も行っており、いますぐに使用可能なほど完成度が高いものとなっています。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 사용자의 마법 방어력을 비약적으로 높여줄 수 있습니다. 제작을 위해 마물 조사를 진행했죠. 또한 저희 스스로 실증 실험도 수없이 거쳤기에, 당장이라도 사용할 수 있을 정도로 완성도가 높습니다. | [Translation]Upgrade_Action_Name / A13Competition_C4 / description / 3075 |
| 사용자의 마법 방어력을 비약적으로 높여줄 수 있습니다. 제작을 위해 마물들을 연구했지요. 또한 저희 스스로 실증 실험을 수없이 거쳤기에, 당장 실전에서 사용해도 손색없을 만큼 완성도가 높습니다. | [Translation]Upgrade_Action_Name / A13Competition_P6 / description / 3038 |
| 사용자의 마법 방어력을 비약적으로 높여줄 수 있습니다. 제작을 위해 마물들을 조사했죠. 또한 저희 스스로 실증 실험도 수없이 거쳤기에, 당장이라도 사용 가능한 완성도를 자랑합니다. | [Translation]Upgrade_Action_Name / A13Competition_GA4 / description / 3126 |
| 사용자의 마법 방어력을 비약적으로 높여줍니다. 제작을 위해 마물 연구를 진행했습니다. 또한 저희 스스로 실증 실험도 수없이 거쳤으며, 지금 당장 사용할 수 있을 만큼 높은 완성도를 자랑합니다. | [Translation]Upgrade_Action_Name / A13Competition_T2 / description / 2983 |
| 사용자의 마법 방어력을 비약적으로 높일 수 있습니다. 제작에 앞서 마물들을 조사했죠. 또한 저희 스스로 실증 실험도 수없이 거쳤으며, 당장이라도 사용 가능한 완성도를 자랑합니다. | [Translation]Upgrade_Action_Name / A13Competition_GB4 / description / 3181 |

<a id="ja-46a710c4fb50"></a>

### JA-46a710c4fb50 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 俺が、弱いことなんて分かってる。俺が、師匠の期待に応えられないということは、...分かっているんだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 내가 약하다는 건 알고 있어. 스승님의 기대에 부응하지 못한다는 것도… 누구보다 잘 알고 있다고. | [Translation]Upgrade_Action_Name / C6TalkSigurdB4Father / description / 2595 |
| 내가 약하다는 건 잘 알고 있다. 내가 스승님의 기대에 부응하지 못한다는 것도... 뼈저리게 잘 알고 있다고. | [Translation]Upgrade_Action_Name / C6TalkSigurdB4Destiny / description / 2589 |

<a id="ja-7f8e11d1f75a"></a>

### JA-7f8e11d1f75a — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 先に外で待っててくれる？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 잠깐 밖에서 기다려 줄래? | [Translation]Upgrade_Action_Name / talkFeniaBB / description / 4327 |
| 잠시 밖에 나가서 기다려 줄래? | [Translation]Upgrade_Action_Name / talkFeniaB / description / 1235 |

<a id="ja-0870fa3f62f9"></a>

### JA-0870fa3f62f9 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 先生と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 선생님과 대화하기 1/3 | [Translation]Upgrade_Action_Name / A7EventA1 / name / 950 |
| 선생님과 대화하기 2/3 | [Translation]Upgrade_Action_Name / A7EventA2 / name / 951 |
| 선생님과 대화하기 3/3 | [Translation]Upgrade_Action_Name / A7EventA3 / name / 952 |

<a id="ja-37000c9a9521"></a>

### JA-37000c9a9521 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 分からないなんて！止める方法はあるんでしょうね？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 모른다니요! 멈출 방법은 당연히 있겠죠? | [Translation]Upgrade_Action_Name / A13Competition_T11 / description / 3014 |
| 모른다니요! 멈출 방법은 있겠죠? | [Translation]Upgrade_Action_Name / A13Competition_C11 / description / 3100 |
| 모른다니요! 멈출 방법은 있는 거죠? | [Translation]Upgrade_Action_Name / A13Competition_P11 / description / 3057<br>[Translation]Upgrade_Action_Name / A13Competition_GA11 / description / 3152<br>[Translation]Upgrade_Action_Name / A13Competition_GB11 / description / 3207 |

<a id="ja-bf303ca5dfca"></a>

### JA-bf303ca5dfca — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P2):** 같은 剛腕の剣士가 강완의 검사/근육질 검사로 갈립니다. 기존 확정 용어는 강완의 검사입니다. 뒤 문장도 일반적으로 네 용사로 여겨진다는 일본어가 한쪽에서는 '마침내 ... 칭송받게 되었다'로 바뀝니다.

**일본어**

> 剛腕の剣士と、その息子は救い出した母親の療養のため、故郷の村に戻った。一般的に、魔王へ挑んだのはこの四人の勇者とされている。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 강완의 검사는 아들과 함께 구출한 아내의 요양을 위해 고향 마을로 돌아갔다. 통상적으로 마왕에 맞선 것은 이 네 명의 용사로 여겨지고 있다. | [Translation]Upgrade_Action_Name / C5NornEventBLT6 / description / 1622 |
| 근육질 검사는 아들과 함께 고향으로 돌아가 구출된 아내의 요양을 도왔다. 마침내 마왕에게 맞선 이들이 바로 이 네 명의 용사라고 칭송받게 되었다. | [Translation]Upgrade_Action_Name / C5NornEventALT5 / description / 1604 |

<a id="ja-0833cac1c20a"></a>

### JA-0833cac1c20a — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 古代の石碑

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 고대 비석 1/4 | [Translation]Upgrade_Action_Name / ancientSteleA / name / 1298 |
| 고대 비석 2/4 | [Translation]Upgrade_Action_Name / ancientSteleB / name / 1299 |
| 고대 비석 3/4 | [Translation]Upgrade_Action_Name / ancientSteleC / name / 1300 |
| 고대 비석 4/4 | [Translation]Upgrade_Action_Name / ancientSteleD / name / 1301 |
| 고대 석비 | [Translation]Upgrade_Action_Name / ancientSteele / name / 4326 |

<a id="ja-0f62bec732c9"></a>

### JA-0f62bec732c9 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 合計経験値

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 총 경험치 | [Translation]Statistics_Name / total_exp / name / 13 |
| 획득 경험치 | [Translation]Statistics_Name / this_exp / name / 14 |

<a id="ja-79d5787144dc"></a>

### JA-79d5787144dc — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 名前は「天才ゴーレム」。このゴーレムが、今後は魔法都市の防衛を担ってくれるはずだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이름은 "천재 골렘". 앞으로 이 골렘이 마법 도시의 방위를 책임져줄 것이다. | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3199 |
| 이름은 "천재 골렘". 이 골렘이 앞으로 마법 도시의 방위를 담당하게 될 것이다. | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3144 |
| 이름은 "천재 골렘". 이 골렘이 앞으로 마법 도시의 방위를 책임져줄 것이다. | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3050 |
| 이름은 '천재 골렘'. 이 골렘이 앞으로 마법 도시의 방위를 책임지게 될 것이다. | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3007<br>[Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3093 |

<a id="ja-4454ee568523"></a>

### JA-4454ee568523 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 囚われの女性

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 사로잡힌 여인 | [Translation]Upgrade_Action_Name / captiveWoman / name / 967 |
| 사로잡힌 여인 1/7 | [Translation]Upgrade_Action_Name / A7EventH1 / name / 995 |
| 사로잡힌 여인 2/7 | [Translation]Upgrade_Action_Name / A7EventH2 / name / 996 |
| 사로잡힌 여인 3/7 | [Translation]Upgrade_Action_Name / A7EventH3 / name / 997 |
| 사로잡힌 여인 4/7 | [Translation]Upgrade_Action_Name / A7EventH4 / name / 998 |
| 사로잡힌 여인 5/7 | [Translation]Upgrade_Action_Name / A7EventH5 / name / 999 |
| 사로잡힌 여인 6/7 | [Translation]Upgrade_Action_Name / A7EventH6 / name / 1000 |
| 사로잡힌 여인 7/7 | [Translation]Upgrade_Action_Name / A7EventH7 / name / 1001 |

<a id="ja-981cb4f20b35"></a>

### JA-981cb4f20b35 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 土の魔導書を読んで土魔法を習得する。習得までに多くのひらめきが必要そうだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 땅의 마도서를 읽고 땅 마법을 익힌다. 깨달음을 얻는 데 많은 영감이 필요할 것 같다. | [Translation]Upgrade_Action_Name / advancedEarthSpellbook / description / 878 |
| 땅의 마도서를 읽어 땅 마법을 배웁니다. 배우려면 많은 영감이 필요합니다. | [Translation]Upgrade_Action_Name / read_earth_spellbook / description / 11 |

<a id="ja-9a12b30135c5"></a>

### JA-9a12b30135c5 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 外す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 스킬 제거 | [Translation]Other_Name / Remove_Skill / name / 237 |
| 제거 | [Translation]Other_Name / Remove / name / 235 |
| 해제 | [Translation]Other_Name / Remove_quest / name / 167 |

<a id="ja-0b0735c64585"></a>

### JA-0b0735c64585 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 大きな野望を抱いている魔法使い。敵だと注意が必要だが、それは味方でも同じだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 커다란 야망을 품은 마녀. 적으로 만나면 조심해야 하겠지만, 아군이 되어도 마찬가지로 조심해야 한다. | [Translation]Dungeon_AllyName / A13_fili / description / 136 |
| 큰 야망을 품은 마녀. 적으로 만나면 조심해야 하겠지만, 아군이 되어도 마찬가지다. | [Translation]Dungeon_AllyName / A14_fili / description / 144 |

<a id="ja-5ee6f7c69b1a"></a>

### JA-5ee6f7c69b1a — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 大きな野望を抱いている魔法使い。溌溂としていてプライドが高い。それは自惚れではない。彼女の魔法には注意が必要だ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 커다란 야망을 품은 쾌활하고 자존심이 강한 마녀. 그녀의 마법을 조심하라! | [Translation]Dungeon_EnemyName / student5 / description / 55 |
| 활기차고 자존심이 강한 야심 찬 마녀. 그녀의 마법을 조심하라! | [Translation]Dungeon_EnemyName / A13_Fili / description / 202 |

<a id="ja-51c51a3aac41"></a>

### JA-51c51a3aac41 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 大丈夫だ、息子よ。こういうことはずっと前から分かっていた。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 괜찮다, 내 아들아. 이런 일이 일어날 수도 있다는 건 늘 알고 있었단다. | [Translation]Upgrade_Action_Name / talkWithFatherC7E / description / 4000 |
| 괜찮다, 내 아들아. 이런 일이 일어날지도 모른다는 건 예전부터 알고 있었단다. | [Translation]Upgrade_Action_Name / talkWithFatherC7 / description / 3978 |

<a id="ja-8bd81c7c5281"></a>

### JA-8bd81c7c5281 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 天才派は力の暴走を理由に落選だそうです。まあ、冒険者様がいなければ、どうなっていたことか分かりませんしね。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 천재학파는 힘의 폭주를 이유로 탈락이라고 합니다. 뭐, 모험가 님조차 없었다면 어떻게 되었을지 상상도 하기 싫군요. | [Translation]Upgrade_Action_Name / A13Competition_P15 / description / 3065 |
| 천재학파는 힘의 폭주를 이유로 탈락했다고 하네요. 뭐, 모험가 님이 없었다면 어떻게 되었을지 상상도 하기 싫군요. | [Translation]Upgrade_Action_Name / A13Competition_C15 / description / 3108 |
| 천재학파는 힘의 폭주를 이유로 탈락했다고 합니다. 뭐, 모험가님이 안 계셨다면 어떻게 되었을지 상상도 하기 싫네요. | [Translation]Upgrade_Action_Name / A13Competition_T15 / description / 3022 |

<a id="ja-8fa5effe94ca"></a>

### JA-8fa5effe94ca — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 子供と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아이와 대화하기 | [Translation]Upgrade_Action_Name / talkChildB / name / 553<br>[Translation]Upgrade_Action_Name / talkChildC / name / 554<br>[Translation]Upgrade_Action_Name / talkChildA / name / 573<br>[Translation]Upgrade_Action_Name / A9EventP1 / name / 1506 |
| 아이와 대화하기 1/2 | [Translation]Upgrade_Action_Name / A9EventE1 / name / 1437 |
| 아이와 대화하기 2/2 | [Translation]Upgrade_Action_Name / A9EventE2 / name / 1438 |

<a id="ja-c8ae97be80f3"></a>

### JA-c8ae97be80f3 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 家

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 집 | [Translation]Folder_Upgrade / home / name / 9 |
| 집 1/3 | [Translation]Upgrade_Action_Name / C3EventA3 / name / 1557 |
| 집 2/3 | [Translation]Upgrade_Action_Name / C3EventA4 / name / 1558 |
| 집 3/3 | [Translation]Upgrade_Action_Name / C3EventA5 / name / 1559 |

<a id="ja-b36dea783169"></a>

### JA-b36dea783169 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 審査と協議を重ねた結果、今回のアルカナフォーラムで一番の結果となったのは...

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 거듭된 심사와 협의 끝에 이번 아르카나 포럼에서 최고의 결과물을 낸 것은... | [Translation]Upgrade_Action_Name / A13Competition_GA16 / description / 3160 |
| 거듭된 심사와 협의 끝에, 이번 아르카나 포럼에서 가장 뛰어난 성과를 거둔 것은... | [Translation]Upgrade_Action_Name / A13Competition_GB16 / description / 3215 |

<a id="ja-059ce144d388"></a>

### JA-059ce144d388 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 少女と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 백발의 소녀와 대화하기 1/7 | [Translation]Upgrade_Action_Name / talkGirlA / name / 562 |
| 백발의 소녀와 대화하기 2/7 | [Translation]Upgrade_Action_Name / talkGirlB / name / 563 |
| 백발의 소녀와 대화하기 3/7 | [Translation]Upgrade_Action_Name / talkGirlD1 / name / 566<br>[Translation]Upgrade_Action_Name / talkGirlD2 / name / 567 |
| 백발의 소녀와 대화하기 4/7 | [Translation]Upgrade_Action_Name / talkGirlE / name / 568 |
| 백발의 소녀와 대화하기 5/7 | [Translation]Upgrade_Action_Name / talkGirlF / name / 569 |
| 백발의 소녀와 대화하기 6/7 | [Translation]Upgrade_Action_Name / talkGirlG / name / 570 |
| 소녀와 대화하기 | [Translation]Upgrade_Action_Name / A1EventC1 / name / 39<br>[Translation]Upgrade_Action_Name / A1EventC3B / name / 46 |
| 페니아와 대화하기 7/7 | [Translation]Upgrade_Action_Name / talkGirlH / name / 571 |

<a id="ja-fbddfe7524bc"></a>

### JA-fbddfe7524bc — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 巨大な毒蛇。様々な毒を持っており、対策なしで前に立つのは無謀と言える。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 다양한 독을 품은 거대한 독사. 대책 없이 상대하는 것은 만용에 불과하다. | [Translation]Dungeon_EnemyName / kingCobraB / description / 146 |
| 다양한 맹독을 품은 거대한 독사. 대책 없이 맞서는 것은 무모하기 짝이 없다. | [Translation]Dungeon_EnemyName / kingCobra / description / 144 |

<a id="ja-0594e41e8831"></a>

### JA-0594e41e8831 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 市長と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 시장과 대화하기 | [Translation]Upgrade_Action_Name / talkWithMayor / name / 1205 |
| 시장과 대화하기 1/2 | [Translation]Upgrade_Action_Name / talkMayorA / name / 1200 |
| 시장과 대화하기 2/2 | [Translation]Upgrade_Action_Name / talkMayorB / name / 1201 |

<a id="ja-2340f7e68efd"></a>

### JA-2340f7e68efd — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 幼い子供と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어린 아이와 대화하기 | [Translation]Upgrade_Action_Name / A9EventP2 / name / 1507 |
| 어린아이와 대화하기 1/2 | [Translation]Upgrade_Action_Name / A9EventE3 / name / 1439 |
| 어린아이와 대화하기 2/2 | [Translation]Upgrade_Action_Name / A9EventE4 / name / 1440 |

<a id="ja-0fd14f355856"></a>

### JA-0fd14f355856 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 待て！こいつは、俺たち天才派で制御して見せようじゃないか！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 잠깐 기다려라! 이 녀석은 우리 천재학파가 통제할 수 있다는 걸 보여주지! | [Translation]Upgrade_Action_Name / A13Competition_GB14 / description / 3211 |
| 잠깐 기다려라! 이 녀석을 우리 천재학파가 통제하는 모습을 보여주지! | [Translation]Upgrade_Action_Name / A13Competition_GA14 / description / 3156 |

<a id="ja-5e5b9536c4bd"></a>

### JA-5e5b9536c4bd — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**직접 대조 (P3):** 後日談이 에필로그/후일담으로 혼용됩니다. 각각 붙은 1/3, 1/7, 1/4 등 대화 단계는 보존하고 이름만 별도로 검토할 수 있습니다.

**일본어**

> 後日談

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 에필로그 1/3 | [Translation]Upgrade_Action_Name / A7EventM1 / name / 944 |
| 에필로그 1/7 | [Translation]Upgrade_Action_Name / C5NornEventALT1 / name / 1600<br>[Translation]Upgrade_Action_Name / C5NornEventBLT1 / name / 1617<br>[Translation]Upgrade_Action_Name / C5IariEventALT1 / name / 1636<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT1 / name / 1655<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT1 / name / 1671 |
| 에필로그 2/3 | [Translation]Upgrade_Action_Name / A7EventM2 / name / 945 |
| 에필로그 2/7 | [Translation]Upgrade_Action_Name / C5NornEventALT2 / name / 1601<br>[Translation]Upgrade_Action_Name / C5NornEventBLT2 / name / 1618<br>[Translation]Upgrade_Action_Name / C5IariEventALT2 / name / 1637<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT2 / name / 1656<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT2 / name / 1672 |
| 에필로그 3/3 | [Translation]Upgrade_Action_Name / A7EventM3 / name / 946 |
| 에필로그 3/7 | [Translation]Upgrade_Action_Name / C5NornEventALT3 / name / 1602<br>[Translation]Upgrade_Action_Name / C5NornEventBLT3 / name / 1619<br>[Translation]Upgrade_Action_Name / C5IariEventALT3 / name / 1638<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT3 / name / 1657<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT3 / name / 1673 |
| 에필로그 4/7 | [Translation]Upgrade_Action_Name / C5NornEventALT4 / name / 1603<br>[Translation]Upgrade_Action_Name / C5NornEventBLT4 / name / 1620<br>[Translation]Upgrade_Action_Name / C5IariEventALT4 / name / 1639<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT4 / name / 1658<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT4 / name / 1674 |
| 에필로그 5/7 | [Translation]Upgrade_Action_Name / C5NornEventALT5 / name / 1604<br>[Translation]Upgrade_Action_Name / C5NornEventBLT5 / name / 1621<br>[Translation]Upgrade_Action_Name / C5IariEventALT5 / name / 1640<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT5 / name / 1659<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT5 / name / 1675 |
| 에필로그 6/7 | [Translation]Upgrade_Action_Name / C5NornEventALT6 / name / 1605<br>[Translation]Upgrade_Action_Name / C5NornEventBLT6 / name / 1622<br>[Translation]Upgrade_Action_Name / C5IariEventALT6 / name / 1641<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT6 / name / 1660<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT6 / name / 1676 |
| 에필로그 7/7 | [Translation]Upgrade_Action_Name / C5NornEventALT7 / name / 1606<br>[Translation]Upgrade_Action_Name / C5NornEventBLT7 / name / 1623<br>[Translation]Upgrade_Action_Name / C5IariEventALT7 / name / 1642<br>[Translation]Upgrade_Action_Name / C5FeniaEventALT7 / name / 1661<br>[Translation]Upgrade_Action_Name / C5FeniaEventBLT7 / name / 1677 |
| 후일담 1/4 | [Translation]Upgrade_Action_Name / epiC9 / name / 4408 |
| 후일담 2/4 | [Translation]Upgrade_Action_Name / epiC9 / name / 4409 |
| 후일담 3/4 | [Translation]Upgrade_Action_Name / epiC9 / name / 4410 |
| 후일담 4/4 | [Translation]Upgrade_Action_Name / epiC9 / name / 4411 |

<a id="ja-c4d6a0ea63ba"></a>

### JA-c4d6a0ea63ba — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 懐かしい気持ちにさせてくれたお礼よ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 옛 추억에 젖게 해 준 답례야. | [Translation]Upgrade_Action_Name / A14MadameGetB / description / 3532 |
| 잠시나마 그리운 감정을 느끼게 해 준 답례랍니다. | [Translation]Upgrade_Action_Name / A14MadameGetA / description / 3516 |

<a id="ja-80d0f966b62d"></a>

### JA-80d0f966b62d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 我々の街を救っていただき、感謝の言葉もありません！こんなに強い冒険者の方がいてくれて助かりました。しかしあなたは一体...？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 우리 마을을 구해주셔서 정말 감사합니다! 이렇게 강한 모험가님이 계셔서 다행이에요. 그런데 당신은 대체...? | [Translation]Upgrade_Action_Name / A13Competition_C15 / description / 3105 |
| 우리 마을을 구해주셔서 정말 감사합니다! 이렇게 강한 모험가님이 계셔서 다행이에요. 그런데 대체 누구신지...? | [Translation]Upgrade_Action_Name / A13Competition_T15 / description / 3019 |
| 우리 마을을 구해주셔서 정말 감사합니다! 이렇게 강한 모험가님이 계셔서 다행입니다. 그런데 당신은 도대체...? | [Translation]Upgrade_Action_Name / A13Competition_P15 / description / 3062 |

<a id="ja-40e4e26c6f5d"></a>

### JA-40e4e26c6f5d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 戦いは魔王の死で終わったが、自分たちが到着する前に魔王はお母さんの命を奪っていた。もう少し早く行動できていれば...

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 싸움은 마왕의 죽음으로 끝났지만, 우리가 도착하기 직전에 그가 어머니의 목숨을 앗아갔어요. 조금만 더 빨리 도착했더라면… | [Translation]Upgrade_Action_Name / talkWithFatherC7B / description / 3982 |
| 우리의 싸움은 마왕의 죽음으로 끝났지만, 우리가 도착하기 직전에 마왕이 어머니의 목숨을 빼앗아 가고 말았습니다. 조금만 더 빨랐더라면... | [Translation]Upgrade_Action_Name / talkWithFatherC7F / description / 4004 |

<a id="ja-de67fd012731"></a>

### JA-de67fd012731 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 手伝う

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 도와준다 | [Translation]Upgrade_Action_Name / A13Chore_G_HelpT_Yes1 / name / 2915<br>[Translation]Upgrade_Action_Name / A13Chore_G_HelpP_Yes1 / name / 2924 |
| 돕는다 | [Translation]Upgrade_Action_Name / A13Chore_G_HelpC_Yes1 / name / 2933 |

<a id="ja-21477bfd41fb"></a>

### JA-21477bfd41fb — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 投入

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 추가 | [Translation]Other_Name / Add_equip / name / 90 |
| 투입 | [Translation]Other_Name / Put_in / name / 213 |

<a id="ja-8aec72916425"></a>

### JA-8aec72916425 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 最大Hp

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| HP | [Translation]Status_Name / maxHp / name / 3 |
| 최대 HP | [Translation]Routine_Name / hp_evny / name / 180 |

<a id="ja-abd02a69ed14"></a>

### JA-abd02a69ed14 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 村人と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마을 주민과 대화하기 1/5 | [Translation]Upgrade_Action_Name / talkVillagerA / name / 1247 |
| 마을 주민과 대화하기 2/5 | [Translation]Upgrade_Action_Name / talkVillagerB / name / 1248 |
| 마을 주민과 대화하기 3/5 | [Translation]Upgrade_Action_Name / talkVillagerC / name / 1249 |
| 마을 주민과 대화하기 4/5 | [Translation]Upgrade_Action_Name / talkVillagerD / name / 1250 |
| 마을 주민과 대화하기 5/5 | [Translation]Upgrade_Action_Name / talkVillagerE / name / 1251 |

<a id="ja-d9f433a6e6f3"></a>

### JA-d9f433a6e6f3 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 栄養たっぷりの食材を食べて、まるまる太ったオーク。その脂肪は圧倒的防御力を誇る。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 영양 만점의 식재료를 잔뜩 먹고 토실토실하게 살찐 오크. 두툼한 지방은 압도적인 방어력을 자랑한다. | [Translation]Dungeon_EnemyName / A14_boss_JunkOrc / description / 209 |
| 영양가 풍부한 식재료를 먹고 뚱뚱하게 살찐 오크. 그 지방층은 압도적인 방어력을 자랑한다. | [Translation]Dungeon_EnemyName / A14_boss_JunkOrcB / description / 210 |

<a id="ja-9ad4b485361f"></a>

### JA-9ad4b485361f — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 母と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어머니께 묻기 | [Translation]Upgrade_Action_Name / A7EventJ1 / name / 1009 |
| 어머니와 대화하기 | [Translation]Upgrade_Action_Name / A7EventH8 / name / 1002 |
| 어머니와 대화하기 1/13 | [Translation]Upgrade_Action_Name / A7EventJ2 / name / 1010 |
| 어머니와 대화하기 10/13 | [Translation]Upgrade_Action_Name / A7EventJ11 / name / 1019 |
| 어머니와 대화하기 11/13 | [Translation]Upgrade_Action_Name / A7EventJ12 / name / 1020 |
| 어머니와 대화하기 12/13 | [Translation]Upgrade_Action_Name / A7EventJ13 / name / 1021 |
| 어머니와 대화하기 13/13 | [Translation]Upgrade_Action_Name / A7EventJ14 / name / 1022 |
| 어머니와 대화하기 2/13 | [Translation]Upgrade_Action_Name / A7EventJ3 / name / 1011 |
| 어머니와 대화하기 3/13 | [Translation]Upgrade_Action_Name / A7EventJ4 / name / 1012 |
| 어머니와 대화하기 4/13 | [Translation]Upgrade_Action_Name / A7EventJ5 / name / 1013 |
| 어머니와 대화하기 5/13 | [Translation]Upgrade_Action_Name / A7EventJ6 / name / 1014 |
| 어머니와 대화하기 6/13 | [Translation]Upgrade_Action_Name / A7EventJ7 / name / 1015 |
| 어머니와 대화하기 7/13 | [Translation]Upgrade_Action_Name / A7EventJ8 / name / 1016 |
| 어머니와 대화하기 8/13 | [Translation]Upgrade_Action_Name / A7EventJ9 / name / 1017 |
| 어머니와 대화하기 9/13 | [Translation]Upgrade_Action_Name / A7EventJ10 / name / 1018 |

<a id="ja-320960231238"></a>

### JA-320960231238 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 母の死は魔王のせいだ。父は真実を背負う必要はない。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어머니의 죽음을 마왕 탓으로 돌린다. 아버지가 진실까지 짊어질 필요는 없으니까. | [Translation]Upgrade_Action_Name / talkWithFatherC7C / description / 3983 |
| 어머니의 죽음을 마왕의 탓으로 돌린다. 아버지가 진실까지 짊어질 필요는 없다. | [Translation]Upgrade_Action_Name / talkWithFatherC7G / description / 4005 |

<a id="ja-897506f43307"></a>

### JA-897506f43307 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 水の魔導書を読んで水魔法を習得する。習得までに多くのひらめきが必要そうだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 물의 마도서를 읽고 물 마법을 익힌다. 깨달음을 얻는 데 많은 영감이 필요할 것 같다. | [Translation]Upgrade_Action_Name / advancedWaterSpellbook / description / 876 |
| 물의 마도서를 읽어 물 마법을 배웁니다. 배우려면 많은 영감이 필요합니다. | [Translation]Upgrade_Action_Name / read_water_spellbook / description / 9 |

<a id="ja-5542802399f0"></a>

### JA-5542802399f0 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 浄化性能を得たスライム。人知れず下水道を浄化し続ける。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 정화 능력을 갖춘 슬라임. 남몰래 하수구를 계속해서 정화하고 있다. | [Translation]Dungeon_EnemyName / purificationSlime / description / 32 |
| 정화 능력을 갖춘 슬라임. 아무도 모르게 하수도를 계속 정화하고 있다. | [Translation]Dungeon_EnemyName / purificationSlimeB / description / 125 |

<a id="ja-0f40e9ae66c0"></a>

### JA-0f40e9ae66c0 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 海賊と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 해적과 대화하기 1/2 | [Translation]Upgrade_Action_Name / A4EventD2 / name / 630 |
| 해적과 대화하기 2/2 | [Translation]Upgrade_Action_Name / A4EventD3 / name / 631 |

<a id="ja-e6c21b6ca9ae"></a>

### JA-e6c21b6ca9ae — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 深い青色のサファイアの宝石。深海のように、この身を包み込んでくれそうな不思議な力を感じる。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 깊고 푸른 빛의 사파이어 보석. 심해처럼 온몸을 감싸 안아주는 신비로운 힘이 느껴진다. | [Translation]Upgrade_Action_Name / sapphireJewelryB / description / 1195 |
| 깊고 푸른 사파이어 보석. 깊은 바다처럼 온몸을 감싸 안아주는 듯한 신비로운 힘이 느껴진다. | [Translation]Upgrade_Action_Name / sapphireJewelryA / description / 521 |

<a id="ja-c02c13b9906d"></a>

### JA-c02c13b9906d — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 深紅の身体は熱を帯び、その全ての攻撃に灼熱を付与する。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 심홍색 신체에서 열기를 내뿜어 모든 공격에 작열 효과를 부여합니다. | [Translation]Dungeon_EnemyName / scarletDragonB / description / 128 |
| 진홍빛 육체에서 뿜어져 나오는 열기가 모든 공격에 작열 효과를 부여합니다. | [Translation]Dungeon_EnemyName / scarletDragon / description / 50 |

<a id="ja-7ffb62e919a3"></a>

### JA-7ffb62e919a3 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P3):** 기본 불 마도서와 상급 불 마도서의 일본어 설명이 완전히 같지만 한국어는 '-배웁니다/-필요합니다'와 '-익힌다/-것 같다'로 다릅니다. 물·바람·땅 마도서에도 같은 패턴이 있습니다.

**일본어**

> 火の魔導書を読んで火魔法を習得する。習得までに多くのひらめきが必要そうだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 불의 마도서를 읽고 불 마법을 익힌다. 깨달음을 얻는 데 많은 영감이 필요할 것 같다. | [Translation]Upgrade_Action_Name / advancedFireSpellbook / description / 875 |
| 불의 마도서를 읽어 불 마법을 배웁니다. 배우려면 많은 영감이 필요합니다. | [Translation]Upgrade_Action_Name / read_fire_spellbook / description / 8 |

<a id="ja-71f26e4943b2"></a>

### JA-71f26e4943b2 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 炊き出し

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 무료 배식 1 | [Translation]Upgrade_Action_Name / soupKitchenA / name / 546 |
| 무료 배식 2 | [Translation]Upgrade_Action_Name / soupKitchenB / name / 547 |
| 무료 배식 3 | [Translation]Upgrade_Action_Name / soupKitchenC1 / name / 548<br>[Translation]Upgrade_Action_Name / soupKitchenC2 / name / 549 |
| 무료 배식 4 | [Translation]Upgrade_Action_Name / soupKitchenD1 / name / 550<br>[Translation]Upgrade_Action_Name / soupKitchenD2 / name / 551 |

<a id="ja-c4a648496391"></a>

### JA-c4a648496391 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 父と戦う

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아버지와 대련 | [Translation]Dungeon_DungeonName / training_roomE / name / 52 |
| 아버지와 대련 2 | [Translation]Dungeon_DungeonName / training_roomF / name / 53 |
| 아버지와 대련 3 | [Translation]Dungeon_DungeonName / training_roomG / name / 54 |

<a id="ja-659910b01284"></a>

### JA-659910b01284 — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 父と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아버지와 대화하기 | [Translation]Upgrade_Action_Name / talkFatherLeave / name / 26 |
| 아버지와 대화하기 1/5 | [Translation]Upgrade_Action_Name / A7EventI2 / name / 1004 |
| 아버지와 대화하기 2/5 | [Translation]Upgrade_Action_Name / A7EventI3 / name / 1005 |
| 아버지와 대화하기 3/5 | [Translation]Upgrade_Action_Name / A7EventI4 / name / 1006 |
| 아버지와 대화하기 4/5 | [Translation]Upgrade_Action_Name / A7EventI5 / name / 1007 |
| 아버지와 대화하기 5/5 | [Translation]Upgrade_Action_Name / A7EventI6 / name / 1008 |

<a id="ja-312a3d83f3de"></a>

### JA-312a3d83f3de — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 父に本当のことを話すわけにはいけない。次の争いを生むだけだ。父はすでに多くを失い過ぎている。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아버지께 그 사실을 말씀드릴 수는 없다. 더 큰 분란을 빚을 뿐이다. 이미 너무 많은 것을 잃으신 아버지께 그럴 수는 없다. | [Translation]Upgrade_Action_Name / talkWithFatherC7F / description / 4003 |
| 아버지께 그 일까지 말씀드릴 수는 없어. 더 큰 불화만 생길 뿐이야. 이미 너무 많은 것을 잃으신 아버지께 그런 상처를 안겨드릴 순 없어. | [Translation]Upgrade_Action_Name / talkWithFatherC7B / description / 3981 |

<a id="ja-151afa92a34d"></a>

### JA-151afa92a34d — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 父の話を聞く

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아버지와 대화하기 | [Translation]Upgrade_Action_Name / talk_fatherA / name / 3<br>[Translation]Upgrade_Action_Name / talk_fatherB / name / 4<br>[Translation]Upgrade_Action_Name / talk_fatherC / name / 5<br>[Translation]Upgrade_Action_Name / talk_fatherD / name / 6<br>[Translation]Upgrade_Action_Name / talkFatherArm / name / 1259<br>[Translation]Upgrade_Action_Name / talkFather13 / name / 1260<br>[Translation]Upgrade_Action_Name / talkFather14 / name / 1261<br>[Translation]Upgrade_Action_Name / C6TalkFatherA1 / name / 2548<br>[Translation]Upgrade_Action_Name / C6TalkFatherB1 / name / 2550 |
| 아버지와 대화하기 1/5 | [Translation]Upgrade_Action_Name / C5EventB1 / name / 1571 |
| 아버지와 대화하기 2/5 | [Translation]Upgrade_Action_Name / C5EventB2 / name / 1572 |
| 아버지와 대화하기 3/5 | [Translation]Upgrade_Action_Name / C5EventB3 / name / 1573 |
| 아버지와 대화하기 4/5 | [Translation]Upgrade_Action_Name / C5EventB4 / name / 1574 |
| 아버지와 대화하기 5/5 | [Translation]Upgrade_Action_Name / C5EventB5 / name / 1575 |

<a id="ja-03ddb833b6f5"></a>

### JA-03ddb833b6f5 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 現状ではこの杖を以てしても、適性の無い人間にその魔法は使えん。じゃが将来的に誰でも魔法を使えるようになると面白いの。これで発表は終わりじゃ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 현상태로는 이 지팡이를 써도 적성이 없는 사람은 그 마법을 쓸 수 없지. 하지만 장차 누구나 마법을 쓸 수 있게 된다면 흥미진진해지겠지. 이상으로 발표를 마치겠네. | [Translation]Upgrade_Action_Name / A13Competition_C2 / description / 3070 |
| 현상태로는 이 지팡이를 써도 적성이 없는 인간은 마법을 쓸 수 없지. 하지만 장차 누구나 마법을 쓸 수 있게 된다면 흥미진진하겠어. 이것으로 발표를 마친다. | [Translation]Upgrade_Action_Name / A13Competition_GB2 / description / 3176 |
| 현실적으로는 이 지팡이를 쓴다 해도 적성이 없는 사람은 그 마법을 쓸 수 없네. 하지만 장차 누구나 마법을 쓸 수 있게 된다면 흥미진진해지겠지. 이것으로 발표를 마친다. | [Translation]Upgrade_Action_Name / A13Competition_T6 / description / 2996 |
| 현재로서는 이 지팡이가 있어도 적성이 없는 인간은 그 마법을 쓸 수 없지. 하지만 장차 누구나 마법을 쓸 수 있게 된다면 흥미진진해지겠지. 이상으로 발표를 마치겠네. | [Translation]Upgrade_Action_Name / A13Competition_GA2 / description / 3121 |
| 현재로서는 이 지팡이를 써도 적성이 없는 사람은 그 마법을 쓸 수 없지. 하지만 장차 누구나 마법을 쓸 수 있게 된다면 흥미진진해지겠지. 이상으로 발표를 마치겠네. | [Translation]Upgrade_Action_Name / A13Competition_P2 / description / 3027 |

<a id="ja-7f90f96bd630"></a>

### JA-7f90f96bd630 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 理想

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 이상 | [Translation]Wrath_Sentence / IdealismLabel / name / 12 |
| 이상주의 | [Translation]Wrath_Personality / Idealism / name / 5 |

<a id="ja-23e00a465c66"></a>

### JA-23e00a465c66 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 種のドロップ量

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 씨앗 드롭량 (임시) | [Translation]Quest_CompleteEffect / seed_drop_mul / name / 6 |
| 씨앗 획득량 | [Translation]Effect_Single / seeds_drop_amount / name / 17 |
| 임시 씨앗 드롭량 | [Translation]Quest_CompleteEffectTitle / seed_drop_mul / name / 6 |

<a id="ja-2b8c2fb88d6e"></a>

### JA-2b8c2fb88d6e — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 筋肉神官と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 근육 사제와 대화하기 | [Translation]Upgrade_Action_Name / A10EventL_Reply1 / name / 1858 |
| 근육 사제와 대화하기 1/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal1 / name / 1841 |
| 근육 사제와 대화하기 2/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal2 / name / 1842 |
| 근육 사제와 대화하기 3/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal3 / name / 1843 |
| 근육 사제와 대화하기 4/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal4 / name / 1844 |
| 근육 사제와 대화하기 5/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal5 / name / 1845 |
| 근육 사제와 대화하기 6/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal6 / name / 1846 |
| 근육 사제와 대화하기 7/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal7 / name / 1847 |
| 근육 사제와 대화하기 8/8 | [Translation]Upgrade_Action_Name / A10EventL_Normal8 / name / 1848 |

<a id="ja-73144708a8a2"></a>

### JA-73144708a8a2 — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> 経験値ドロップ量

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 경험치 드롭량 (임시) | [Translation]Quest_CompleteEffect / exp_drop_mul / name / 9 |
| 임시 경험치 드롭량 | [Translation]Quest_CompleteEffectTitle / exp_drop_mul / name / 9 |

<a id="ja-3af51f8aaf8c"></a>

### JA-3af51f8aaf8c — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 結果は... 「Bランク」です！聖なる秤はエレメンタルワンドをBランクと評価しました！私でも属性魔法を自由に操れるような未来を楽しみにしています！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 결과는... "B랭크"입니다! 성스러운 저울은 엘리멘탈 완드를 B랭크으로 평가했습니다! 저 같은 사람도 속성 마법을 자유롭게 부릴 수 있는 미래를 기대해 봅니다! | [Translation]Upgrade_Action_Name / A13Competition_P3 / description / 3029 |
| 결과는... 'B랭크'입니다! 성스러운 저울이 엘리멘탈 완드를 B랭크으로 평가했습니다! 저 같은 사람도 속성 마법을 자유롭게 다룰 수 있는 미래가 기대되네요! | [Translation]Upgrade_Action_Name / A13Competition_C3 / description / 3072 |
| 결과는... 「B랭크」입니다! 성스러운 저울은 엘리멘탈 완드를 B랭크로 평가했습니다! 저라도 속성 마법을 자유롭게 다룰 수 있는 미래를 기대해 봅니다! | [Translation]Upgrade_Action_Name / A13Competition_GA3 / description / 3123 |

<a id="ja-752814bbc848"></a>

### JA-752814bbc848 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 結果は... 「Sランク」です！これは本当に驚きの結果です！こんな発表、今まで見たことがありますか？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 결과는... "S랭크"입니다! 정말 놀라운 결과가 아닐 수 없습니다! 이런 발표를 보신 적이 있으신가요? | [Translation]Upgrade_Action_Name / A13Competition_P7 / description / 3041 |
| 결과는... 'S랭크'입니다! 정말 놀라운 결과네요! 이런 발표를 보신 적이 있으신가요? | [Translation]Upgrade_Action_Name / A13Competition_C7 / description / 3084 |
| 결과는… 'S랭크'입니다! 이야, 정말 놀라운 결과네요! 이런 발표, 지금까지 본 적 있으신가요? | [Translation]Upgrade_Action_Name / A13Competition_T7 / description / 2998 |

<a id="ja-ae0d3f6c58d3"></a>

### JA-ae0d3f6c58d3 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 結果は...「Bランク」です！さすがは実用魔法派、隙のない安定した結果です！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 결과는... 'B랭크'입니다! 역시 실용 마법파답게 빈틈없고 안정적인 결과네요! | [Translation]Upgrade_Action_Name / A13Competition_C5 / description / 3078 |
| 결과는... 「B랭크」입니다! 과연 실용 마법파답게 틈 없는 안정적인 결과네요! | [Translation]Upgrade_Action_Name / A13Competition_T3 / description / 2986 |
| 결과는... 「B랭크」입니다! 역시 실용 마법파답게 흠 잡을 데 없이 안정적인 결과네요! | [Translation]Upgrade_Action_Name / A13Competition_GA5 / description / 3129 |

<a id="ja-f61233dba1a3"></a>

### JA-f61233dba1a3 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P1):** 일본어는 고전 마법파의 エルイシア를 소개합니다. A13Competition_GB3만 실용 마법파의 프란츠로 번역되어 인물과 소속이 모두 다릅니다. 이 셀의 영어도 프란츠로 되어 있으나 판단 기준인 일본어는 동일합니다.

**일본어**

> 続いては、古典魔法派のエルイシア様、お願いします！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 다음으로, 고전 마법파의 엘루시아 님의 발표를 들어보겠습니다! | [Translation]Upgrade_Action_Name / A13Competition_P3 / description / 3030 |
| 이어서, 실용 마법파의 프란츠 님 부탁드립니다! | [Translation]Upgrade_Action_Name / A13Competition_GB3 / description / 3179 |

<a id="ja-cf0c98a4ffa8"></a>

### JA-cf0c98a4ffa8 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 続いては、実用魔法派のフランツ様、お願いします！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 다음은 실용 마법파의 프란츠님, 부탁드립니다! | [Translation]Upgrade_Action_Name / A13Competition_C3 / description / 3073 |
| 이어서 실용 마법파의 프란츠 님, 부탁드립니다! | [Translation]Upgrade_Action_Name / A13Competition_GA3 / description / 3124 |

<a id="ja-03072807003b"></a>

### JA-03072807003b — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 編成

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 파티 | [Translation]Other_Name / Party / name / 192 |
| 편성 | [Translation]Other_Name / Edit_quest / name / 155 |

<a id="ja-18b1c4450367"></a>

### JA-18b1c4450367 — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> 聖なる儀式

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 신성한 의식 | YC_HelpSection / sacred_ritual / Title / 24<br>[Translation]Effect_Single / sacred_ritual / name / 5<br>[Translation]Element_Name / sacredRitual_routine / name / 8<br>[Translation]Element_Name / sacredRitual / name / 31<br>[Translation]Log_TagName / sacredRitual / name / 6<br>[Translation]Other_Name / Sacred_Ritual / name / 202<br>[Translation]Routine_Name / sacredRitual_envy / name / 190<br>[Translation]Statistics_Label / sacred_ritual / name / 27 |
| 신성한 의식 (임시) | [Translation]Quest_CompleteEffect / sacred_ritual / name / 10 |
| 임시 신성한 의식 | [Translation]Quest_CompleteEffectTitle / sacred_ritual / name / 10 |

<a id="ja-81766078b9fa"></a>

### JA-81766078b9fa — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 聖なる秤についてはまだ分からないこともあるとされていますが、Sランクなんて存在するんですね。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 성스러운 저울에 대해서는 아직 밝혀지지 않은 부분도 많다고 하는데, S랭크라는 것도 실제로 존재하군요. | [Translation]Upgrade_Action_Name / A13Competition_T7 / description / 2999 |
| 성스러운 저울에 대해서는 아직 밝혀지지 않은 점도 많다고 하지만, S랭크라는 것도 존재하군요. | [Translation]Upgrade_Action_Name / A13Competition_C7 / description / 3085 |
| 성스러운 저울에 대해서는 아직 밝혀지지 않은 점도 많다고 하지만, S랭크라는 게 정말 존재했군요. | [Translation]Upgrade_Action_Name / A13Competition_P7 / description / 3042 |

<a id="ja-53b599c20cb1"></a>

### JA-53b599c20cb1 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 自分たち？ノルンも一緒だったんだろう…彼女は大丈夫か？

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 우리라니? 넌 노른과 함께 갔었잖아... 그 아이는 괜찮니? | [Translation]Upgrade_Action_Name / talkWithFatherC7H / description / 4006 |
| 우리라니? 노른도 함께 데려갔었잖니… 그 아이는 괜찮은 거냐? | [Translation]Upgrade_Action_Name / talkWithFatherC7D / description / 3984 |

<a id="ja-d48a47ec72e4"></a>

### JA-d48a47ec72e4 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 自動回復

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 자동 회복 | [Translation]Other_Name / regeneration / name / 5 |
| 재생 | [Translation]Other_Name / regen / name / 286<br>[Translation]Statistics_Label / resource_regen / name / 4 |

<a id="ja-337446853c40"></a>

### JA-337446853c40 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 舞台に背の高い男が出てきた。男は異様に肩幅が大きく、整えられた立派な口ひげを生やしている。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 무대 위로 키가 큰 남자가 걸어 나왔다. 남자는 유독 어깨가 넓고, 멋지게 손질된 콧수염을 기르고 있다. | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3001 |
| 키가 큰 남자가 무대 위로 걸어 나왔다. 그 남자는 유난히 어깨가 딱 벌어졌고, 잘 손질된 멋진 콧수염을 기르고 있었다. | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3044 |
| 키가 큰 남자가 무대 위로 걸어 나왔다. 그는 유독 벌어진 어깨에 정돈된 멋진 콧수염을 기르고 있었다. | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3193 |
| 키가 큰 남자가 무대 위로 걸어 나왔다. 남자는 유독 어깨가 딱 벌어졌고, 잘 손질된 멋진 콧수염을 기르고 있었다. | [Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3087 |
| 키가 큰 남자가 무대로 걸어 나왔다. 남자는 유독 어깨가 딱 벌어졌고, 잘 손질된 멋진 콧수염을 기르고 있었다. | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3138 |

<a id="ja-f3a0c8c3facd"></a>

### JA-f3a0c8c3facd — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 船長と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 선장과 대화하기 | [Translation]Upgrade_Action_Name / A4EventD1 / name / 629 |
| 선장과 대화하기 1/2 | [Translation]Upgrade_Action_Name / A4EventD5 / name / 633 |
| 선장과 대화하기 2/2 | [Translation]Upgrade_Action_Name / A4EventD6 / name / 634 |

<a id="ja-1ae67cfcaf80"></a>

### JA-1ae67cfcaf80 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 装備

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 장비 | YC_HelpSection / equipment / Title / 20<br>[Translation]Element_Name / party_equipment / name / 50<br>[Translation]Element_Name / first_equipment / name / 51<br>[Translation]Folder_Upgrade / equipment / name / 95<br>[Translation]Statistics_Label / routine_equipment / name / 19 |
| 장착 | [Translation]Other_Name / Equip / name / 86 |

<a id="ja-56e08cc73070"></a>

### JA-56e08cc73070 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**직접 대조 (P2):** 같은 グリムヒルト를 대사 본문에서도 그림힐트/그림힐드로 달리 표기합니다. 대화 제목의 표기 충돌과 함께 확인할 대상입니다.

**일본어**

> 計画は破綻ね。グリムヒルトのやつに勝って、あの女を始末できるはずが...。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 계획이 틀어졌어. 그 그림힐트를 이기고 그 계집을 처분할 참이었는데... | [Translation]Upgrade_Action_Name / tournament8win2 / description / 1052 |
| 내 계획이 수포로 돌아갔어. 그림힐드를 쓰러뜨리고 그 계집을 없애버렸어야 했는데... | [Translation]Upgrade_Action_Name / talkNarviB / description / 3743 |

<a id="ja-b4ec417c3c7c"></a>

### JA-b4ec417c3c7c — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 転生

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 환생 | [Translation]Effect_Single / reincarnation / name / 37<br>[Translation]Other_Name / Reincarnation / name / 204<br>[Translation]Statistics_Label / reincarnation / name / 29 |
| 환생 횟수 | [Translation]Statistics_Name / reincarnation / name / 6 |

<a id="ja-829a757ac1b2"></a>

### JA-829a757ac1b2 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 遥か昔の古の時代、人間が生まれた。人間は数を増やし、生活のための知識や技術を開発し、発展を繰り返した。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 아득한 고대의 시대, 인류가 태어났다. 인간은 번성하여 살아가는 데 필요한 지식과 기술을 개발하고, 발전을 거듭했다. | [Translation]Upgrade_Action_Name / A6EventC1 / description / 762 |
| 아주 먼 옛날, 고대 시대에 인간이 태어났습니다. 인구가 늘어남에 따라 그들은 지식을 쌓았고, 이를 이용해 끊임없이 새로운 기술을 발전시켜 삶을 개선해 나갔지요. | [Translation]Upgrade_Action_Name / A4EventI4 / description / 656 |

<a id="ja-a9799f6e93db"></a>

### JA-a9799f6e93db — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 遺言を聞く

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 그의 마지막 소원을 존중한다 | [Translation]Upgrade_Action_Name / A11EventPKill1 / name / 2146 |
| 유언 듣기 | [Translation]Upgrade_Action_Name / hearTheWillA / name / 1187<br>[Translation]Upgrade_Action_Name / hearTheWillB / name / 1189 |

<a id="ja-ff97e524ecb0"></a>

### JA-ff97e524ecb0 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 邪眼

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 사안 | [Translation]Dungeon_AllyName / infinity2 / name / 70 |
| 사안 개방 | [Translation]Upgrade_Action_Name / infinityAlly2_ar / name / 1088 |

<a id="ja-b499373571e6"></a>

### JA-b499373571e6 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 錬金術の効果が無効になります。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 연금술 효과가 비활성화됩니다. | [Translation]Pride_Name / noAlchemyA / description / 84<br>[Translation]Pride_Name / noAlchemyB / description / 85<br>[Translation]Pride_Name / noAlchemyC / description / 86<br>[Translation]Pride_Name / noAlchemyD / description / 87<br>[Translation]Pride_Name / noAlchemyE / description / 88<br>[Translation]Pride_Name / noAlchemyF / description / 89<br>[Translation]Pride_Name / noAlchemyG / description / 90<br>[Translation]Pride_Name / noAlchemyH / description / 91<br>[Translation]Pride_Name / noAlchemyI / description / 92 |
| 연금술의 효과가 비활성화됩니다. | [Translation]Pride_Restriction / noAlchemy / name / 9 |

<a id="ja-f6c244f98893"></a>

### JA-f6c244f98893 — context-review

UI 기능·필드 역할·표시 단위에 따른 차이인지 확인해야 합니다. 동일 일본어만으로 자동 통일하지 않습니다.

**일본어**

> 閉じる

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 닫기 | [Translation]Other_Name / Close / name / 168 |
| 뒤로 | [Translation]Other_Name / Back / name / 303 |

<a id="ja-5122c7ae5aac"></a>

### JA-5122c7ae5aac — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> 闇の儀式

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 어둠의 의식 | YC_HelpSection / dark_ritual / Title / 25<br>[Translation]Effect_Single / dark_ritual / name / 6<br>[Translation]Element_Name / darkRitual / name / 32<br>[Translation]Other_Name / Dark_Ritual / name / 203<br>[Translation]Routine_Name / darkRitual_envy / name / 191<br>[Translation]Statistics_Label / dark_ritual / name / 28<br>[Translation]Statistics_Name / dark_ritual / name / 4 |
| 어둠의 의식 (임시) | [Translation]Quest_CompleteEffect / dark_ritual / name / 11 |
| 임시 어둠의 의식 | [Translation]Quest_CompleteEffectTitle / dark_ritual / name / 11 |

<a id="ja-44421b757ae1"></a>

### JA-44421b757ae1 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 防衛力... それがこのフォーラムのテーマらしいな。それならばこの俺様がいる限り、この都市は安全だから、そんなものは必要ない！

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 방위력... 그것이 이 포럼의 테마인 모양이군. 그렇다면 이 몸이 있는 한 이 도시는 안전할 테니, 그런 건 필요 없다! | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3139 |
| 방위력... 그것이 이번 포럼의 주제인 모양이군. 하지만 이 몸이 있는 한 이 도시는 안전하니, 그런 건 애초에 필요 없다! | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3194 |
| 방위력... 이번 포럼의 주제가 그 모양이더군. 뭐, 이 몸이 있는 한 이 도시는 안전하니까 그런 건 필요 없다! | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3045 |
| 방위력... 이번 포럼의 주제는 그 모양이더군. 그렇다면 이 몸이 있는 한 이 도시는 안전하니, 그런 건 필요 없다! | [Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3088 |
| 방위력… 그게 이번 포럼의 테마인 모양이더군. 그렇다면 이 몸이 있는 한 이 도시는 안전하니, 그런 건 필요 없다! | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3002 |

<a id="ja-934d7edbb9d4"></a>

### JA-934d7edbb9d4 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 防衛力という意味で、こいつに敵うものなどあるはずがない。以上だ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 방위력 측면에서 이 녀석을 능가할 것은 존재하지 않는다. 이상이다. | [Translation]Upgrade_Action_Name / A13Competition_P8 / description / 3052 |
| 방위력이라는 측면에서 이 녀석과 견줄 수 있는 것은 아무것도 없다. 이상이다. | [Translation]Upgrade_Action_Name / A13Competition_C8 / description / 3095 |
| 방위력이라는 측면에서 이 녀석과 견줄 수 있는 것은 존재하지 않는다. 이상이다. | [Translation]Upgrade_Action_Name / A13Competition_GB8 / description / 3201 |
| 방위력이라는 측면에서 이 녀석과 맞먹을 것은 존재할 리가 없다. 이상이다. | [Translation]Upgrade_Action_Name / A13Competition_GA8 / description / 3146 |
| 방위력이라는 측면에서, 이 녀석에 대적할 만한 것 따위 있을 리가 없다. 이상이다. | [Translation]Upgrade_Action_Name / A13Competition_T8 / description / 3009 |

<a id="ja-4e2706e72a49"></a>

### JA-4e2706e72a49 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**직접 대조 (P2):** 陣形のクールダウン에서 재사용 대기시간/쿨다운이 혼용됩니다. 임시 효과 표시는 실제 효과의 종류이므로, 용어를 맞추더라도 임시 표시를 삭제해서는 안 됩니다.

**일본어**

> 陣形のクールダウン

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 임시 진형 재사용 대기시간 | [Translation]Quest_CompleteEffectTitle / formation_cooltime_mul / name / 20 |
| 진형 재사용 대기시간 (임시) | [Translation]Quest_CompleteEffect / formation_cooltime_mul / name / 20 |
| 진형 쿨다운 | [Translation]Effect_Single / formation_cooldown / name / 47 |

<a id="ja-51abc514d0a8"></a>

### JA-51abc514d0a8 — temporary-label

임시 효과 접두/접미의 위치 차이입니다. 효과 종류를 보존해야 합니다.

**일본어**

> 陣形の持続時間

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 임시 진형 지속 시간 | [Translation]Quest_CompleteEffectTitle / formation_interval_mul / name / 19 |
| 진형 지속 시간 | [Translation]Effect_Multiple / m_formation_duration / name / 16<br>[Translation]Effect_Single / formation_duration / name / 46 |
| 진형 지속 시간 (임시) | [Translation]Quest_CompleteEffect / formation_interval_mul / name / 19 |

<a id="ja-1f30a07089bc"></a>

### JA-1f30a07089bc — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 風の魔導書を読んで風魔法を習得する。習得までに多くのひらめきが必要そうだ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 바람의 마도서를 읽고 바람 마법을 익힌다. 깨달음을 얻는 데 많은 영감이 필요할 것 같다. | [Translation]Upgrade_Action_Name / advancedWindSpellbook / description / 877 |
| 바람의 마도서를 읽어 바람 마법을 배웁니다. 배우려면 많은 영감이 필요합니다. | [Translation]Upgrade_Action_Name / read_wind_spellbook / description / 10 |

<a id="ja-a80338de28d1"></a>

### JA-a80338de28d1 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 騎士団長と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 기사단장 | [Translation]Upgrade_Action_Name / talkKnightCommanderA / name / 514 |
| 기사단장과 대화하기 | [Translation]Upgrade_Action_Name / talkKnightCommanderB / name / 523<br>[Translation]Upgrade_Action_Name / talkKnightCommanderC / name / 1138 |
| 기사단장과 대화하기 1/3 | [Translation]Upgrade_Action_Name / talkKnightCommanderB1 / name / 1113<br>[Translation]Upgrade_Action_Name / talkKnightCommanderC1 / name / 1116<br>[Translation]Upgrade_Action_Name / talkKnightCommanderDA6 / name / 1126 |
| 기사단장과 대화하기 1/4 | [Translation]Upgrade_Action_Name / talkKnightCommanderDB6 / name / 1130 |
| 기사단장과 대화하기 1/5 | [Translation]Upgrade_Action_Name / talkKnightCommanderD1 / name / 1119 |
| 기사단장과 대화하기 2/3 | [Translation]Upgrade_Action_Name / talkKnightCommanderB2 / name / 1114<br>[Translation]Upgrade_Action_Name / talkKnightCommanderC2 / name / 1117<br>[Translation]Upgrade_Action_Name / talkKnightCommanderDA8 / name / 1128 |
| 기사단장과 대화하기 2/4 | [Translation]Upgrade_Action_Name / talkKnightCommanderDB7 / name / 1131 |
| 기사단장과 대화하기 2/5 | [Translation]Upgrade_Action_Name / talkKnightCommanderD2 / name / 1120 |
| 기사단장과 대화하기 3/3 | [Translation]Upgrade_Action_Name / talkKnightCommanderB3 / name / 1115<br>[Translation]Upgrade_Action_Name / talkKnightCommanderC3 / name / 1118<br>[Translation]Upgrade_Action_Name / talkKnightCommanderDA9 / name / 1129 |
| 기사단장과 대화하기 3/4 | [Translation]Upgrade_Action_Name / talkKnightCommanderDB8 / name / 1132 |
| 기사단장과 대화하기 3/5 | [Translation]Upgrade_Action_Name / talkKnightCommanderD3 / name / 1121 |
| 기사단장과 대화하기 4/4 | [Translation]Upgrade_Action_Name / talkKnightCommanderDB9 / name / 1133 |
| 기사단장과 대화하기 4/5 | [Translation]Upgrade_Action_Name / talkKnightCommanderD4 / name / 1122 |
| 기사단장과 대화하기 5/5 | [Translation]Upgrade_Action_Name / talkKnightCommanderD5 / name / 1123 |

<a id="ja-6bbd9ca69514"></a>

### JA-6bbd9ca69514 — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 魔法理論派ワイズグローブ様、ありがとうございました！ではエレメンタルワンドを聖なる秤の上に置いてください。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마법 이론가 와이즈그로브님, 정말 감사합니다! 그럼 엘리멘탈 완드를 성스러운 저울 위에 올려주세요. | [Translation]Upgrade_Action_Name / A13Competition_C3 / description / 3071 |
| 마법 이론파의 와이즈그로브 님, 감사합니다! 그럼 엘리멘탈 완드를 성스러운 저울 위에 올려놓아 주십시오. | [Translation]Upgrade_Action_Name / A13Competition_P3 / description / 3028 |
| 마법 이론파의 와이즈그로브 님, 감사합니다! 그럼 엘리멘탈 완드를 성스러운 저울 위에 올려주세요. | [Translation]Upgrade_Action_Name / A13Competition_GA3 / description / 3122<br>[Translation]Upgrade_Action_Name / A13Competition_GB3 / description / 3177 |

<a id="ja-a2941da4dd8b"></a>

### JA-a2941da4dd8b — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 魔物の群れ

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마물 떼 | [Translation]Dungeon_DungeonName / monstersFlock / name / 60 |
| 마물 무리 | [Translation]Upgrade_Action_Name / flockOfMonsters / name / 527 |

<a id="ja-86905c1aa21f"></a>

### JA-86905c1aa21f — sentence-variant

동일 일본어 문장의 한국어 어휘·문체·내용이 다릅니다. 단순 차이와 의미 오류를 구분해야 합니다.

**일본어**

> 魔物を倒すのはかわいそうだとか、そんなことを言うつもりはないわ。

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마물을 쓰러뜨리는 게 잔인하다거나, 그런 소릴 하려는 건 아니야. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingB / description / 3524 |
| 마물을 쓰러뜨리는 게 잔인하다느니, 그런 말을 하려는 건 아니에요. | [Translation]Upgrade_Action_Name / A14MadameAfterCookingA / description / 3508 |

<a id="ja-be6c90e2b1cb"></a>

### JA-be6c90e2b1cb — stage-only

한국어 끝의 대화 단계/번호만 다릅니다. 원문과 모든 단계는 원본 그대로 기록했습니다.

**일본어**

> 魔王

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마왕 | [Translation]Dungeon_AllyName / npcE / name / 147<br>[Translation]Dungeon_EnemyName / demonKingA / name / 118<br>[Translation]Dungeon_EnemyName / demonKingB / name / 119<br>[Translation]Dungeon_EnemyName / demonKingC / name / 120<br>[Translation]Dungeon_EnemyName / demonKingE / name / 122<br>[Translation]Upgrade_Action_Name / A7EventL3 / name / 924<br>[Translation]Upgrade_Action_Name / A7EventL4 / name / 925<br>[Translation]Upgrade_Action_Name / A7EventL7 / name / 928<br>[Translation]Upgrade_Action_Name / A7EventL8 / name / 929<br>[Translation]Upgrade_Action_Name / A7EventL9 / name / 930<br>[Translation]Upgrade_Action_Name / A7EventL10 / name / 931<br>[Translation]Upgrade_Action_Name / A7EventL11 / name / 932<br>[Translation]Upgrade_Action_Name / C5FeniaEventB7 / name / 1665<br>[Translation]Upgrade_Action_Name / C5FeniaEventB10 / name / 1668 |
| 마왕 1/3 | [Translation]Upgrade_Action_Name / C5EventD1 / name / 1585 |
| 마왕 1/4 | [Translation]Upgrade_Action_Name / A7EventE2 / name / 986<br>[Translation]Upgrade_Action_Name / A7EventF2 / name / 1264<br>[Translation]Upgrade_Action_Name / A7EventG2 / name / 1269<br>[Translation]Upgrade_Action_Name / C5IariEventA2 / name / 1625<br>[Translation]Upgrade_Action_Name / C5FeniaEventA5 / name / 1647 |
| 마왕 1/5 | [Translation]Upgrade_Action_Name / C5NornEventA6 / name / 1593 |
| 마왕 1/6 | [Translation]Upgrade_Action_Name / C5NornEventB5 / name / 1609 |
| 마왕 1/9 | [Translation]Upgrade_Action_Name / C5EventA1 / name / 1560 |
| 마왕 2/3 | [Translation]Upgrade_Action_Name / C5EventD2 / name / 1586 |
| 마왕 2/4 | [Translation]Upgrade_Action_Name / A7EventE3 / name / 987<br>[Translation]Upgrade_Action_Name / A7EventF3 / name / 1265<br>[Translation]Upgrade_Action_Name / A7EventG3 / name / 1270<br>[Translation]Upgrade_Action_Name / C5IariEventA3 / name / 1626<br>[Translation]Upgrade_Action_Name / C5FeniaEventA6 / name / 1648 |
| 마왕 2/5 | [Translation]Upgrade_Action_Name / C5NornEventA7 / name / 1594 |
| 마왕 2/6 | [Translation]Upgrade_Action_Name / C5NornEventB6 / name / 1610 |
| 마왕 2/9 | [Translation]Upgrade_Action_Name / C5EventA2 / name / 1561 |
| 마왕 3/3 | [Translation]Upgrade_Action_Name / C5EventD3 / name / 1587 |
| 마왕 3/4 | [Translation]Upgrade_Action_Name / A7EventE4 / name / 988<br>[Translation]Upgrade_Action_Name / A7EventF4 / name / 1266<br>[Translation]Upgrade_Action_Name / A7EventG4 / name / 1271<br>[Translation]Upgrade_Action_Name / C5IariEventA4 / name / 1627<br>[Translation]Upgrade_Action_Name / C5FeniaEventA7 / name / 1649 |
| 마왕 3/5 | [Translation]Upgrade_Action_Name / C5NornEventA8 / name / 1595 |
| 마왕 3/6 | [Translation]Upgrade_Action_Name / C5NornEventB7 / name / 1611 |
| 마왕 3/9 | [Translation]Upgrade_Action_Name / C5EventA3 / name / 1562 |
| 마왕 4/4 | [Translation]Upgrade_Action_Name / A7EventE5 / name / 989<br>[Translation]Upgrade_Action_Name / A7EventF5 / name / 1267<br>[Translation]Upgrade_Action_Name / A7EventG5 / name / 1272<br>[Translation]Upgrade_Action_Name / C5IariEventA5 / name / 1628<br>[Translation]Upgrade_Action_Name / C5FeniaEventA8 / name / 1650 |
| 마왕 4/5 | [Translation]Upgrade_Action_Name / C5NornEventA9 / name / 1596 |
| 마왕 4/6 | [Translation]Upgrade_Action_Name / C5NornEventB8 / name / 1612 |
| 마왕 4/9 | [Translation]Upgrade_Action_Name / C5EventA4 / name / 1563 |
| 마왕 5/5 | [Translation]Upgrade_Action_Name / C5NornEventA10 / name / 1597 |
| 마왕 5/6 | [Translation]Upgrade_Action_Name / C5NornEventB9 / name / 1613 |
| 마왕 5/9 | [Translation]Upgrade_Action_Name / C5EventA5 / name / 1564 |
| 마왕 6/6 | [Translation]Upgrade_Action_Name / C5NornEventB10 / name / 1614 |
| 마왕 6/9 | [Translation]Upgrade_Action_Name / C5EventA6 / name / 1565 |
| 마왕 7/9 | [Translation]Upgrade_Action_Name / C5EventA7 / name / 1566 |
| 마왕 8/9 | [Translation]Upgrade_Action_Name / C5EventA8 / name / 1567 |
| 마왕 9/9 | [Translation]Upgrade_Action_Name / C5EventA9 / name / 1568 |

<a id="ja-1121f8531228"></a>

### JA-1121f8531228 — name-variant

같은 일본어 이름/라벨의 한국어 표기가 다릅니다. 문맥을 포함한 통일 검토 후보입니다.

**일본어**

> 魔王と話す

| 한국어 번역 | 위치(테이블 / ID / 필드 / CSV행) |
|---|---|
| 마왕 1/4 | [Translation]Upgrade_Action_Name / A7EventC1 / name / 973 |
| 마왕 2/4 | [Translation]Upgrade_Action_Name / A7EventC2 / name / 974 |
| 마왕 3/4 | [Translation]Upgrade_Action_Name / A7EventC3 / name / 975 |
| 마왕 4/4 | [Translation]Upgrade_Action_Name / A7EventC4 / name / 976 |
| 마왕과 대화하기 | [Translation]Upgrade_Action_Name / talkDemonKingA / name / 957<br>[Translation]Upgrade_Action_Name / talkDemonKingB / name / 958<br>[Translation]Upgrade_Action_Name / talkDemonKingC / name / 959<br>[Translation]Upgrade_Action_Name / talkDemonKingD / name / 960<br>[Translation]Upgrade_Action_Name / talkDemonKingE / name / 1273<br>[Translation]Upgrade_Action_Name / talkDemonKingF / name / 1274<br>[Translation]Upgrade_Action_Name / talkDemonKingG / name / 1275<br>[Translation]Upgrade_Action_Name / talkDemonKingH / name / 1276<br>[Translation]Upgrade_Action_Name / talkDemonKing1 / name / 1277<br>[Translation]Upgrade_Action_Name / talkDemonKing2 / name / 1278<br>[Translation]Upgrade_Action_Name / talkDemonKing3 / name / 1279<br>[Translation]Upgrade_Action_Name / talkDemonKing4 / name / 1280<br>[Translation]Upgrade_Action_Name / talkDemonKing5 / name / 1281<br>[Translation]Upgrade_Action_Name / talkDemonKing6 / name / 1282<br>[Translation]Upgrade_Action_Name / talkDemonKing7 / name / 1293<br>[Translation]Upgrade_Action_Name / demonKingC7B / name / 3933 |

## 재검사

`PYTHONPATH`에 `pydeps`, `work/tools`, `repatcher`를 포함하고 `python repatcher/audit_japanese_duplicates.py --data <현재 게임 Data 폴더>`를 실행합니다.

전체 영어 문맥과 같은 행의 일본어 이름·설명은 JSON의 `context`에 보존합니다. 원장 결과 전체는 JSON과 CSV의 `workbook` 구분에 있습니다.
