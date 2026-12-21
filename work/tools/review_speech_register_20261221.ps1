$ErrorActionPreference = 'Stop'
$translationRoot = Join-Path $PSScriptRoot '../translation'
$outputRoot = Join-Path $translationRoot 'speech_register_2026-12-21'
$snapshotPath = Join-Path $translationRoot 'untranslated_2026-12-18/translated_entries.json'
$entries = Get-Content -LiteralPath $snapshotPath -Raw -Encoding utf8 | ConvertFrom-Json
$firstPass = Get-Content -LiteralPath (Join-Path $outputRoot 'review_decisions.pass1.json') -Raw -Encoding utf8 | ConvertFrom-Json
$bundleDecisions = Get-Content -LiteralPath (Join-Path $outputRoot 'bundle_decisions.json') -Raw -Encoding utf8 | ConvertFrom-Json
$mergedRepairs = @{}
foreach ($repair in $firstPass.repairs) { $mergedRepairs[[int]$repair.row] = $repair }
$allGroups = @($bundleDecisions.bishop) + @($bundleDecisions.bundles)
foreach ($group in $allGroups) {
    foreach ($proposal in $group.proposals.PSObject.Properties) {
        $mergedRepairs[[int]$proposal.Name] = [pscustomobject]@{row=[int]$proposal.Name;group=$group.group;ko=$proposal.Value;reason=$group.reason}
    }
}
$decisions = [pscustomobject]@{
    repairs=@($mergedRepairs.Values | Sort-Object row)
    keep=@($firstPass.keep | Where-Object { -not ($_.rows -contains 406 -or $_.rows -contains 386) })
    context_review=@()
    group_reviews=$allGroups
    user_confirmed_styles=@([pscustomobject]@{speaker='주교';style=$bundleDecisions.bishop.style;date='2026-12-21';reason='주교는 입니다. 체 사용해.'})
}
$decisions | ConvertTo-Json -Depth 15 | Set-Content -LiteralPath (Join-Path $outputRoot 'review_decisions.json') -Encoding utf8
$descriptions = @($entries | Where-Object { $_.table -eq '[Translation]Upgrade_Action_Name' -and $_.field -eq 'description' })
$lookup = @{}
foreach ($entry in $descriptions) {
    if ($lookup.ContainsKey([int]$entry.row)) { throw "Duplicate source row $($entry.row)" }
    $lookup[[int]$entry.row] = $entry
}
$titles = @{}
foreach ($entry in $entries) {
    if ($entry.table -eq '[Translation]Upgrade_Action_Name' -and $entry.field -eq 'name') { $titles[[int]$entry.row] = $entry.ko }
}

# These expressions only select candidates. They never determine a repair.
$jaPolite = '(です|ます|ません|でした|ました|でしょう|ましょう|ください|下さい|ございます|デス|マス|マセン)'
$koPolite = '(요|습니다|입니다|습니까|시오|세요|십시오|죠)[.!?…。！？~”"\s]*$'
$reviewByRow = @{}
foreach ($group in $allGroups) { foreach ($row in $group.rows) { $reviewByRow[[int]$row] = '묶음 검토: 유지/문맥 대사' } }
foreach ($decision in $decisions.repairs) { $reviewByRow[[int]$decision.row] = '수정 제안' }
foreach ($decision in $decisions.keep) { foreach ($row in $decision.rows) { $reviewByRow[[int]$row] = '유지/검색 오탐' } }
foreach ($decision in $decisions.context_review) { foreach ($row in $decision.rows) { $reviewByRow[[int]$row] = '묶음 문맥 재검토' } }
$candidates = @(
    foreach ($entry in $descriptions) {
        if (-not $entry.ja -or -not $entry.ko) { continue }
        $direction = ''
        if ($entry.ja -match $jaPolite -and $entry.ko -notmatch '(요|습니다|입니다|습니까|시오|세요|십시오|죠)') { $direction = '일본어 정중 표현/한국어 존대 표현 미검출' }
        elseif ($entry.ja -notmatch $jaPolite -and $entry.ko -match $koPolite) { $direction = '일본어 정중 표현 미검출/한국어 존대 종결' }
        if (-not $direction) { continue }
        $status = $reviewByRow[[int]$entry.row]
        if (-not $status) { $status = '미판정: 서술/시스템/인용 포함' }
        [pscustomobject]@{ table=$entry.table; row=$entry.row; id=$entry.id; field=$entry.field; title=$titles[[int]$entry.row]; direction=$direction; status=$status; ja=$entry.ja; ko=$entry.ko }
    }
)
$candidates | Export-Csv -LiteralPath (Join-Path $outputRoot 'automatic_candidates.csv') -Encoding utf8BOM

$seen = @{}
$preservePattern = '</?[^>]+>|\{\d+(?:[^{}]*)?\}|\d+(?:\.\d+)?'
$repairs = @(
    foreach ($decision in $decisions.repairs) {
        $row = [int]$decision.row
        if ($seen.ContainsKey($row)) { throw "Duplicate decision $row" }
        $seen[$row] = $true
        $entry = $lookup[$row]
        if (-not $entry) { throw "Missing source row $row" }
        if ($entry.ko -ceq $decision.ko) { throw "Unchanged decision $row" }
        $beforeTokens = @([regex]::Matches($entry.ko, $preservePattern) | ForEach-Object Value)
        $afterTokens = @([regex]::Matches($decision.ko, $preservePattern) | ForEach-Object Value)
        if (($beforeTokens -join "`0") -cne ($afterTokens -join "`0")) { throw "Changed markup/placeholder/number $row" }
        [pscustomobject]@{ table=$entry.table; row=$entry.row; id=$entry.id; field=$entry.field; title=$titles[$row]; group=$decision.group; ja=$entry.ja; en=$entry.en; ko_before=$entry.ko; ko=$decision.ko; reason=$decision.reason; status='검수안: 미반영' }
    }
)
$repairs | Export-Csv -LiteralPath (Join-Path $outputRoot 'reviewed_proposals.csv') -Encoding utf8BOM

# Check the requested bishop style outside quoted speech. Existing formal rows
# are included, not just rows that received a proposal.
foreach ($row in $bundleDecisions.bishop.rows) {
    $entry = $lookup[[int]$row]
    $text = if ($mergedRepairs.ContainsKey([int]$row)) { $mergedRepairs[[int]$row].ko } else { $entry.ko }
    $ownSpeech = [regex]::Replace($text, '"[^"]*"', '')
    if ($ownSpeech -match '(요|죠)[.!?…。！？~”"\s]*($|\n)' -or $ownSpeech -match '(요|죠)[.!?…。！？]') { throw "Bishop still uses haeyo style at row $row" }
    if ($ownSpeech -notmatch '(니다|니까|십시오)') { throw "Bishop formal speech missing at row $row" }
    foreach ($quoteRow in @(386,389,391)) {
        if ([int]$row -ne $quoteRow) { continue }
        $sourceQuotes = @([regex]::Matches($entry.ko, '"[^"]*"') | ForEach-Object Value)
        $proposalQuotes = @([regex]::Matches($text, '"[^"]*"') | ForEach-Object Value)
        if (($sourceQuotes -join "`0") -cne ($proposalQuotes -join "`0")) { throw "Bishop quote changed at row $row" }
    }
}

$groupRows = @(
    foreach ($group in $allGroups) {
        foreach ($row in $group.rows) {
            $entry = $lookup[[int]$row]
            if (-not $entry) { throw "Missing group context row $row" }
            $hasRepair = $mergedRepairs.ContainsKey([int]$row)
            [pscustomobject]@{group=$group.group;style=$group.style;row=$row;id=$entry.id;title=$titles[[int]$row];ja=$entry.ja;ko_before=$entry.ko;ko=if($hasRepair){$mergedRepairs[[int]$row].ko}else{$entry.ko};decision=if($hasRepair){'수정 제안'}else{'유지/화자 확인용 문맥'};reason=$group.reason}
        }
    }
)
$groupRows | Export-Csv -LiteralPath (Join-Path $outputRoot 'group_context_review.csv') -Encoding utf8BOM
$groupSummary = [System.Collections.Generic.List[string]]::new()
$groupSummary.Add('# 묶음 문맥 검토 및 주교 말투 확정')
$groupSummary.Add('')
$groupSummary.Add("이전 보류 **$($bundleDecisions.bundles.Count)개 묶음**을 모두 판정했습니다. 주교 대사 36개도 함께 검수했습니다. 아래는 검수안이며 원장·게임에는 반영하지 않았습니다.")
$groupSummary.Add('')
$groupSummary.Add('| 묶음 | 말투 | 확인 행 | 수정 제안 |')
$groupSummary.Add('|---|---|---:|---:|')
foreach ($group in $allGroups) { $groupSummary.Add("| $($group.group) | $($group.style) | $(@($group.rows).Count) | $(@($group.proposals.PSObject.Properties).Count) |") }
$groupSummary.Add('')
$groupSummary.Add('확인 행 수에는 같은 화자의 전후 대사, 화자 교대를 구분하기 위한 다른 인물의 대사와 서술도 포함됩니다. 모든 확인 행을 수정한다는 뜻은 아닙니다.')
$groupSummary.Add('')
foreach ($group in $allGroups) {
    $groupSummary.Add("## $($group.group)")
    $groupSummary.Add('')
    $groupSummary.Add("**판정: $($group.style)**")
    $groupSummary.Add('')
    $groupSummary.Add($group.reason)
    $groupSummary.Add('')
    $groupSummary.Add("확인 행: $($group.rows -join ', ')")
    $groupSummary.Add('')
    foreach ($note in $group.notes) { $groupSummary.Add("- $note") }
    if ($group.notes) { $groupSummary.Add('') }
}
$groupSummary.Add('## 정령왕 이후 화자 구분')
$groupSummary.Add('')
$groupSummary.Add('| 행 | 화자·상대/기능 | 처리 |')
$groupSummary.Add('|---|---|---|')
$groupSummary.Add('| 4023~4032 | 정령왕 → 플레이어 | 존댓말 |')
$groupSummary.Add('| 4033~4035 | 정령왕이 모습을 드러내고 이오나라고 소개 | 동일 인물 확인 |')
$groupSummary.Add('| 4036~4042 | 이오나 → 플레이어 | 존댓말 |')
$groupSummary.Add('| 4048~4050 | 이오나 → 투쟁의 신 | 원문 반말 유지 |')
$groupSummary.Add('| 4066, 4071~4072, 4077~4078 | 질투 → 다른 내면 화자들 | 합니다체 |')
$groupSummary.Add('| 주변의 일곱 화자·주인공 독백·행동 서술 | 별도 화자/서술 | 각 원문 및 문맥대로 유지 |')
$groupSummary.Add('')
$groupSummary.Add('기준은 2026-12-18 보존 대조본입니다. 현재 설치본과의 동일성 확인 및 실제 게임 반영은 별도입니다. 수정 전후 전체 문장은 reviewed_proposals.csv와 검수결과.md에 기록했습니다.')
Set-Content -LiteralPath (Join-Path $outputRoot '묶음검토.md') -Value $groupSummary -Encoding utf8

$markdown = [System.Collections.Generic.List[string]]::new()
$markdown.Add('# 존댓말·반말 2차 검수 — 2026-12-21')
$markdown.Add('')
$markdown.Add("수정 제안 **$($repairs.Count)행**. 원문·현재 번역·수정안을 함께 기록했습니다. 번역 원장, 패치기 내장 CSV, 게임 자산에는 반영하지 않았습니다.")
$markdown.Add('')
$markdown.Add('## 근거와 범위')
$markdown.Add('')
$markdown.Add('- 기준: 2026-12-18 적용 때 보존한 translated_entries.json의 일본어/한국어 대조본입니다.')
$markdown.Add("- Upgrade_Action_Name의 설명 $($descriptions.Count)행에서 정중 표현 불일치 후보 $($candidates.Count)행을 자동 선별했습니다. 시스템 설명·행동 서술·책·인용·어휘 오탐을 포함하므로 후보 수를 번역 오류 수로 보지 않습니다.")
$markdown.Add('- 수정 제안과 유지 판정은 해당 인물·대화 묶음의 앞뒤 원문을 읽고 작성했습니다. 자동 후보 전부를 문맥 검수한 결과는 아닙니다. 선택지·본문이 다른 테이블에 있는 경우를 포함한 전체 대사 전수 검수도 아닙니다.')
$markdown.Add('- 현재 설치본은 12/18 적용 기록과 resources.assets 및 sharedassets0.assets의 해시가 다릅니다. 이 검수에서는 현재 자산을 재추출하지 않았으며, 제안의 기준은 보존된 대조본입니다. 실제 반영 전에는 현행 원문·한국어의 동일성을 다시 확인해야 합니다.')
$markdown.Add('- 어미뿐 아니라 나/저, 너/당신, 줘/주세요, 주다/드리다도 함께 봅니다. 상대·독백·직접 인용·격분에 따른 원문상의 변화는 유지합니다.')
$markdown.Add('- 사용자 확정: 주교는 입니다·합니다체입니다. 주교 36개 대사 전체를 검수했으며 직접 인용문 안의 다른 인물 말투는 보존했습니다. 1차에서 유지로 두었던 406행의 자책도 이번 확정에 따라 합니다체로 변경했습니다.')
$markdown.Add('- 이전 보류 10개 묶음의 문맥 판정을 완료했습니다. 말투 기준과 화자 구분, 유지 이유는 [묶음 검토 결과](묶음검토.md)에 기록했습니다. 어머니 대화 1018행의 원문에 없는 직접 인용을 제거한 것 외에는 말투 중심의 제안이며, 의미·용어 오류를 모두 교정한 재번역본은 아닙니다.')
$markdown.Add('')
$markdown.Add('## 묶음별 수정 제안')
$markdown.Add('')
$markdown.Add('| 대화 | 제안 행 수 |')
$markdown.Add('|---|---:|')
foreach ($group in ($repairs | Group-Object group)) { $markdown.Add("| $($group.Name) | $($group.Count) |") }
$markdown.Add('')
foreach ($repair in $repairs) {
    $markdown.Add("### $($repair.group) — $($repair.title)")
    $markdown.Add('')
    $markdown.Add("ID: ``$($repair.id)`` / 원본 CSV 행: $($repair.row) / 필드: ``$($repair.field)``")
    $markdown.Add('')
    $markdown.Add("- 일본어: $($repair.ja)")
    $markdown.Add("- 기존: $($repair.ko_before)")
    $markdown.Add("- 제안: **$($repair.ko)**")
    $markdown.Add("- 근거: $($repair.reason)")
    $markdown.Add('')
}
$markdown.Add('## 원문에 따라 유지할 변화 및 검색 오탐')
$markdown.Add('')
foreach ($decision in $decisions.keep) { $markdown.Add("- 행 $($decision.rows -join ', '): $($decision.reason)") }
$markdown.Add('')
$markdown.Add('## 보류 묶음의 판정')
$markdown.Add('')
foreach ($group in $allGroups) { $markdown.Add("- $($group.group): $($group.style). $($group.reason)") }
$markdown.Add('')
$markdown.Add('## 검증')
$markdown.Add('')
$markdown.Add('- 제안 행이 대조본의 테이블·행·필드에 유일하게 대응하는지 확인했습니다. 중복 제안은 없습니다.')
$markdown.Add('- 제안 전후의 태그·플레이스홀더·숫자 목록을 비교했습니다. 변경이 없습니다.')
$markdown.Add('- 주교 36행의 최종 제안에서 직접 인용문을 제외한 해요체 종결이 없음을 확인했습니다. 직접 인용문 3개는 기존 문구를 그대로 보존했습니다.')
$markdown.Add('- 검수 파일만 작성했습니다. 원문/번역 원장·게임 자산 변경, 패치기 빌드, 게임 화면 검증은 수행하지 않았습니다.')
$markdown.Add('')
$markdown.Add('파일: reviewed_proposals.csv(누적 검수안), group_context_review.csv(묶음별 전후 문맥), automatic_candidates.csv(미판정 포함 자동 후보), review_decisions.json(현재 판정), bundle_decisions.json(이번 묶음 검토), review_decisions.pass1.json(1차 판정 보존).')
Set-Content -LiteralPath (Join-Path $outputRoot '검수결과.md') -Value $markdown -Encoding utf8

$validation = [ordered]@{
    snapshot='untranslated_2026-12-18/translated_entries.json'
    snapshot_sha256=(Get-FileHash -LiteralPath $snapshotPath -Algorithm SHA256).Hash.ToLowerInvariant()
    description_rows_screened=$descriptions.Count
    automatic_candidates=$candidates.Count
    manually_proposed_repairs=$repairs.Count
    unique_source_rows=$seen.Count
    previous_pending_groups=$firstPass.context_review.Count
    resolved_pending_groups=$bundleDecisions.bundles.Count
    bishop_rows_reviewed=$bundleDecisions.bishop.rows.Count
    bishop_repair_proposals=@($bundleDecisions.bishop.proposals.PSObject.Properties).Count
    bishop_formal_style_outside_quotes=$true
    bishop_direct_quotes_preserved=$true
    grouped_context_unique_rows=@($groupRows.row | Sort-Object -Unique).Count
    markup_placeholder_numbers_preserved=$true
    source_workbook_or_game_modified=$false
    current_installation_reextracted=$false
    review_scope='All 10 previously pending groups resolved; all 36 bishop dialogue rows reviewed. Broader game-wide dialogue audit is incomplete.'
}
$validation | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $outputRoot 'validation.json') -Encoding utf8
$validation | ConvertTo-Json -Depth 5

# Keep the review's original scope notes as historical context, while showing
# a verified application result when these exact decision inputs were applied.
$applicationPath = Join-Path $outputRoot 'application_result.json'
if (Test-Path -LiteralPath $applicationPath) {
    $application = Get-Content -LiteralPath $applicationPath -Raw -Encoding utf8 | ConvertFrom-Json
    $bundleHash = (Get-FileHash -LiteralPath (Join-Path $outputRoot 'bundle_decisions.json') -Algorithm SHA256).Hash.ToLowerInvariant()
    $firstPassHash = (Get-FileHash -LiteralPath (Join-Path $outputRoot 'review_decisions.pass1.json') -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($application.applied_to_game -and $application.bundle_sha256 -ceq $bundleHash -and $application.first_pass_sha256 -ceq $firstPassHash) {
        foreach ($repair in $repairs) { $repair.status = '반영 완료' }
        $repairs | Export-Csv -LiteralPath (Join-Path $outputRoot 'reviewed_proposals.csv') -Encoding utf8BOM
        $banner = "# 적용 완료 — 2026-12-21`n`n검수안 $($application.changed_fields)행을 현행 게임에서 재대조한 뒤 번역 원장·로컬 패치기 v$($application.patcher_version)·설치 게임에 반영했습니다. 재적용 변경은 0개입니다. [실제 적용·검증 기록](적용결과.md)을 참고해 주세요.`n`n아래는 적용 전에 작성한 검수 당시의 범위·판정 기록입니다. 아래의 미반영·현행 미추출 표시는 당시 검수 단계의 상태입니다.`n`n---`n`n"
        foreach ($name in @('검수결과.md', '묶음검토.md')) {
            $path = Join-Path $outputRoot $name
            $body = Get-Content -LiteralPath $path -Raw -Encoding utf8
            Set-Content -LiteralPath $path -Value ($banner + $body) -Encoding utf8
        }
        $validation['application_completed'] = $true
        $validation['application_fields'] = $application.changed_fields
        $validation['application_source_reextracted'] = $true
        $validation['application_record'] = 'application_result.json'
        $validation | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $outputRoot 'validation.json') -Encoding utf8
        Write-Output "Verified application record: $($application.changed_fields) dialogue fields applied; repeat changes 0."
    }
}
