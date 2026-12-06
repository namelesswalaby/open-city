# The PC watcher's half of walaby's privacy guard (walaby, 2026-12-06: "lets create some rules going forward
# to protect me please"). Checks tools/watch.ps1 without running it:
#   1. $PrivacyRule says the same words as PRIVACY_RULE in tools/watch.sh, and Run-Session puts it in every prompt;
#   2. a verifier is told to end on a VERDICT line (watch.sh's TAIL);
#   3. Verdict-Tag flags A TEST FAILED on her own "VERDICT: FAIL" line alone, never on a FAIL quoted in a report,
#      and puts her verdict first.
# Ends WATCH_PRIVACY: PASS or FAIL. OC_WATCH_PRIVACY_BREAK=1 makes one case wrong on purpose, to see it fail.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$ps1 = Join-Path $Root "tools/watch.ps1"
$src = [System.IO.File]::ReadAllText($ps1)
$bad = @()
function Ok([string]$name, [bool]$cond) { if (-not $cond) { $script:bad += $name } }

$tokens = $null; $errs = $null
$ast = [System.Management.Automation.Language.Parser]::ParseInput($src, [ref]$tokens, [ref]$errs)
Ok "watch.ps1 parses" ($errs.Count -eq 0)

# the functions and the two strings, taken out of the script and defined here
$fns = $ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -in @("Short", "Verdict-Tag") }, $true)
foreach ($f in $fns) { . ([scriptblock]::Create($f.Extent.Text)) }
$asg = $ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.AssignmentStatementAst] -and $n.Left.Extent.Text -in @('$PrivacyRule', '$VerdictTail') }, $false)
foreach ($a in $asg) { . ([scriptblock]::Create($a.Extent.Text)) }
Ok "Verdict-Tag is defined" ([bool](Get-Command Verdict-Tag -ErrorAction SilentlyContinue))
Ok "PrivacyRule is set" ([bool]$PrivacyRule)

# 1. the same rule as the Mac's watcher, and in every session's prompt
$sh = [System.IO.File]::ReadAllText((Join-Path $Root "tools/watch.sh"))
if ($sh -match '(?m)^PRIVACY_RULE="(.*)"\s*$') {
    $macRule = $Matches[1] -replace '\\\\', '\' -replace '\\\$', '$' -replace '\\"', '"'
    Ok "the rule is watch.sh's, word for word" ($macRule -eq $PrivacyRule)
} else { Ok "watch.sh has PRIVACY_RULE" $false }
$run = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq "Run-Session" }, $true)
Ok "Run-Session adds the rule to every prompt" ($run -and $run.Extent.Text -match '\$Prompt = \$Prompt \+ " " \+ \$PrivacyRule')
Ok "the rule names no folder of this machine" ($PrivacyRule -notmatch '[A-Za-z]:[\\/]Users[\\/][A-Za-z]|/Users/[a-z]')

# 2. a verifier is told to end on a verdict
Ok "a verifier's prompt gets the verdict line" ($src -match 'if \(\$role -eq "verifier"\) \{ \$prompt \+= \$VerdictTail \}')
Ok "the verdict line asks for VERDICT: PASS / FAIL" ($VerdictTail -match "'VERDICT: PASS'" -and $VerdictTail -match "'VERDICT: FAIL: <what>'")

# 3. the flag, from her own line
$quoted = "Ran the load check: 352 DUMP, 0 FAIL.`nWAYS: FAIL was the old number, now PASS.`nVERDICT: PASS"
$t = Verdict-Tag $quoted 0
Ok "a FAIL quoted in a passing report is no flag" ($t -notmatch 'A TEST FAILED')
Ok "a passing verdict goes first" ($t -eq "VERDICT: PASS · ")
$t = Verdict-Tag "the kerb check broke`nVERDICT: FAIL: KERBS: FAIL at 3 of 12" 0
Ok "her FAIL verdict sets the flag" ($t.StartsWith("**A TEST FAILED** VERDICT: FAIL: KERBS"))
$t = Verdict-Tag "VERDICT: FAIL: x`r`nmore" 0
Ok "a CRLF digest is read" ($t -match 'A TEST FAILED')
$t = Verdict-Tag "all fine, I think" 0
Ok "no verdict line is said" ($t -eq "(no verdict line) ")
$t = Verdict-Tag "timed out" 124
Ok "a failed session with no verdict" ($t -eq "**SESSION FAILED** (no verdict line) ")
$t = Verdict-Tag "it said: VERDICT: FAIL inside a sentence`nVERDICT: PASS" 0
Ok "only a line that starts with VERDICT counts" ($t -eq "VERDICT: PASS · ")
if ($env:OC_WATCH_PRIVACY_BREAK) { Ok "broken on purpose" ((Verdict-Tag "VERDICT: PASS" 0) -match 'A TEST FAILED') }

if ($bad.Count -eq 0) { Write-Output "WATCH_PRIVACY: PASS"; exit 0 }
Write-Output ("WATCH_PRIVACY: FAIL: " + ($bad -join "; ")); exit 1
