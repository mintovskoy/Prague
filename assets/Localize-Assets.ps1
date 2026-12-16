# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
# Generated additions to the hand-authored browserIcon.ftl files.
# Only local browser feature names change. Do not brand third-party services.
[CmdletBinding()] param(
    [string]$EnglishRoot = (Join-Path $PSScriptRoot '..\src'),
    [string]$RussianRoot = (Join-Path $PSScriptRoot '..\locale-upstream\ru')
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$overlay = "$PSScriptRoot\overlay"
function Put([string]$path,[string]$data){
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path))
    [IO.File]::WriteAllText($path,$data,[Text.UTF8Encoding]::new($false))
}
function Localize([string]$path,[string]$target,[int]$expected){
    $text=[IO.File]::ReadAllText($path)
    $sourceRows=$text.Split([char]10)
    $feature=$false
    $updates=0
    for($i=0;$i -lt $sourceRows.Count;$i++){
        $line=$sourceRows[$i]
        if($line -cmatch '^[^ \t]') {
            $feature=($line -cmatch '^-(screenshots|translations|firefox-suggest|firefox-home|firefoxview|firefoxlabs)-brand-name\s*=')
        }
        if($feature -and $line.Contains('Firefox')) {
            $sourceRows[$i]=$line.Replace('Firefox','Prague')
            $updates++
        }
    }
    if($updates -ne $expected){throw "Unexpected upstream $path ($updates changed lines)"}
    $result=$sourceRows -join [char]10
    if(($text -replace 'Firefox','Prague') -cne ($result -replace 'Firefox','Prague')){throw 'Fluent structure changed'}
    Put $target $result
}
$english='toolkit\locales\en-US\toolkit\branding\brandings.ftl'
$russian='toolkit\toolkit\branding\brandings.ftl'
Localize "$EnglishRoot\$english" "$overlay\$english" 6
Localize "$RussianRoot\$russian" "$overlay\l10n\ru\$russian" 12
# One local add-ons tooltip hardcodes the source product name in Russian.
# The sync mobile app promotion points to a different app: deliberately untouched.
$rel='browser\browser\preferences\preferences.ftl'
$orig=[IO.File]::ReadAllText("$RussianRoot\$rel")
$patt='(?m)^sync-engine-addons\s*=\r?\n[ \t]+\.label\s*=.*\n[ \t]+\.tooltiptext\s*=[^\n]*?Firefox[^\n]*'
$matchesFound=[regex]::Matches($orig,$patt)
if($matchesFound.Count -ne 1){ throw 'Source sync-engine-addons tooltip changed; review upstream.' }
$entry=$matchesFound[0].Value
Put "$overlay\l10n\ru\$rel" ($orig.Replace($entry,$entry.Replace('Firefox','{ -brand-short-name }')))
