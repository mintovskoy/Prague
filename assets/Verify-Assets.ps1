# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
[CmdletBinding()]param([string]$SourceRoot = (Join-Path $PSScriptRoot '..\src'))
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
[Threading.Thread]::CurrentThread.CurrentCulture=[Globalization.CultureInfo]::InvariantCulture
Add-Type -AssemblyName WindowsBase,PresentationCore
$overlay="$PSScriptRoot\overlay"
$brand="$overlay\browser\branding\prague"
$src=(Resolve-Path -LiteralPath "$SourceRoot\browser\branding\unofficial").ProviderPath
$decoder = [Windows.Media.Imaging.BitmapDecoder]
function Frames([string]$path) {
    $decoder::Create([uri]::new($path),[Windows.Media.Imaging.BitmapCreateOptions]::PreservePixelFormat,[Windows.Media.Imaging.BitmapCacheOption]::OnLoad).Frames
}
function Assert($ok,[string]$what) { if(-not $ok){ throw $what } }
$icoFrames=0
$files=@(Get-ChildItem -LiteralPath $overlay -Recurse -File | Sort-Object FullName)
$records=foreach($file in $files) {
    $path=$file.FullName
    $relative=$path.Substring($overlay.Length+1).Replace('\','/')
    $ext=$file.Extension
    $size=''
    if($ext -in '.ico','.png','.bmp','.jpg'){
        $frames=@(Frames $path)
        $dimensions=@($frames | ForEach-Object { "$($_.PixelWidth)x$($_.PixelHeight)" })
        $size=(@($frames | Sort-Object PixelWidth | ForEach-Object { "$($_.PixelWidth)x$($_.PixelHeight)" }) -join ',')
        Assert ($frames.Count -gt 0) "$relative has no frames."
        if($ext -eq '.ico'){
            $icoFrames+=$frames.Count
            $bytes=[IO.File]::ReadAllBytes($path)
            Assert ([BitConverter]::ToUInt16($bytes,4) -eq $frames.Count) "ICO frame count mismatch $relative"
            Assert (($dimensions -contains '16x16') -and ($dimensions -contains '32x32')) "Missing 16/32px for $relative"
            for($index=0;$index -lt $frames.Count;$index++){
                $pos=6+16*$index
                $n=[int]$bytes[$pos]; if(!$n){$n=256}
                $offset=[BitConverter]::ToUInt32($bytes,($pos+12))
                $length=[BitConverter]::ToUInt32($bytes,($pos+8))
                Assert ($offset+$length -le $bytes.Length) "Out-of-bounds payload for $relative"
                $matching = @($frames | Where-Object { $_.PixelWidth -eq $n -and $_.PixelHeight -eq $n })
                Assert ($matching.Count -eq 1) "ICO header mismatch $relative"
                Assert ([BitConverter]::ToUInt16($bytes,($pos+6)) -eq 32) "Unexpected bit depth $relative"
                if($n -le 64){ Assert ([BitConverter]::ToInt32($bytes,$offset) -eq 40) "Missing Win32 DIB in $relative" }
                else { Assert ([BitConverter]::ToUInt32($bytes,$offset) -eq 1196314761) "Invalid PNG frame in $relative" }
                $pixel=[byte[]]::new(4*$n*$n)
                $matching[0].CopyPixels($pixel,4*$n,0)
                $opaque=0; $clear=0
                for($i=3;$i -lt $pixel.Length;$i+=4){
                    if($pixel[$i] -gt 128){$opaque++}
                    if($pixel[$i] -eq 0){$clear++}
                }
                Assert ($opaque -gt $n*$n/10 -and $clear -gt 0) "Transparency check failed $relative"
            }
        } elseif ($path.StartsWith("$brand\")) {
            $baseline=$src+$path.Substring($brand.Length)
            if(Test-Path -LiteralPath $baseline) {
                $reference=@(Frames $baseline)[0]
                Assert ($reference.PixelWidth -eq $frames[0].PixelWidth -and $reference.PixelHeight -eq $frames[0].PixelHeight) "Wrong dimensions $relative"
            }
        }
    } elseif($ext -eq '.svg'){
        [xml]$svg=[IO.File]::ReadAllText($path)
        $size=$svg.svg.viewBox
        Assert ($svg.svg.NamespaceURI -eq 'http://www.w3.org/2000/svg') "Invalid SVG: $relative"
        foreach($shape in $svg.svg.path){ $null=[Windows.Media.Geometry]::Parse($shape.d) }
        Assert ($svg.OuterXml -notmatch '(?i)<script|<text|<image|href=|<foreignObject') "External dependency in $relative"
    } elseif($ext -eq '.xml'){
        [xml]$xml=[IO.File]::ReadAllText($path)
        foreach($n in 'Square70x70Logo','Square150x150Logo'){
            $p=$xml.Application.VisualElements.GetAttribute($n)
            Assert (Test-Path -LiteralPath "$brand\$([IO.Path]::GetFileName($p))") "Missing tile $p"
        }
    }
    [pscustomobject]@{path=$relative; bytes=$file.Length; dimensions=$size; sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
# Exclude macOS-only DMG resources and native icon sets. No upstream icons are copied.
foreach($file in (Get-ChildItem -LiteralPath $src -File -Recurse)) {
    if($file.Name -in 'background.png','Assets.car','dsstore' -or $file.Extension -eq '.icns'){continue}
    $p=$brand+$file.FullName.Substring($src.Length)
    Assert (Test-Path -LiteralPath $p) "Missing branding source $p"
    if($file.Extension -in '.png','.ico','.bmp','.svg','.jpg'){
        Assert ((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath $p).Hash) "Unchanged stock artwork: $p"
    }
}
foreach($locale in "$brand\locales\en-US","$overlay\l10n\ru\browser\branding\prague") {
    $ftl=[IO.File]::ReadAllText("$locale\brand.ftl")
    $props=[IO.File]::ReadAllText("$locale\brand.properties")
    Assert ([regex]::Matches($ftl,'(?m)^-(?:brand-(?:shorter|short|shortcut|full|product)|vendor-short)-name = Prague$').Count -eq 6) "Bad name in $locale"
    Assert ([regex]::Matches($props,'(?m)^brand(?:Shorter|Short|Full)Name=Prague$').Count -eq 3) "Bad property in $locale"
}
$enc=[Text.UTF8Encoding]::new($false)
[IO.File]::WriteAllText("$PSScriptRoot\Inventory.json",($records | ConvertTo-Json -Depth 4),$enc)
[IO.File]::WriteAllLines("$PSScriptRoot\SHA256SUMS.txt",[string[]]@($records | ForEach-Object { "$($_.sha256)  overlay/$($_.path)" }),$enc)
# A contact sheet uses decoded ICO frames, PNGs, and the actual wordmark geometry.
function Color([string]$hex){ [Windows.Media.SolidColorBrush]::new([Windows.Media.ColorConverter]::ConvertFromString($hex)) }
function Box([int]$x,[int]$y,[int]$w,[int]$h){ [Windows.Rect]::new($x,$y,$w,$h) }
function DrawPng($ctx,[string]$path,[int]$x,[int]$y,[int]$n) {
    $im=@(Frames $path)[0]
    $ctx.DrawImage($im,(Box $x $y $n $n))
}
function DrawIco($ctx,[string]$path,[int]$x,[int]$y,[int]$n) {
    $im=@(Frames $path | Where-Object PixelWidth -eq $n)[0]
    $ctx.DrawImage($im,(Box $x $y $n $n))
}
$visual=[Windows.Media.DrawingVisual]::new(); $dc=$visual.RenderOpen()
$dc.DrawRectangle((Color '#F6F3ED'),$null,(Box 0 0 880 534))
$dc.DrawRectangle((Color '#1C1E21'),$null,(Box 0 0 880 246))
DrawPng $dc "$brand\default128.png" 64 59 128
[xml]$word=[IO.File]::ReadAllText("$brand\content\about-wordmark.svg")
$dc.PushTransform([Windows.Media.TranslateTransform]::new(229,78))
$dc.DrawGeometry((Color '#F4EFE5'),$null,[Windows.Media.Geometry]::Parse($word.svg.path.d));$dc.Pop()
DrawIco $dc "$brand\pbmode.ico" 688 59 128
$i=0
foreach($n in 16,20,24,32,40,48,64) {
    DrawIco $dc "$brand\firefox.ico" (39+$i*62) (325-$n/2) $n
    $i++
}
$i=0
foreach($name in 'document','document_pdf','newwindow','newtab') {
    DrawIco $dc "$brand\$name.ico" (515+$i*80) 301 48
    $i++
}
$dc.DrawRectangle((Color '#D6D2CB'),$null,(Box 39 395 801 1))
$i=0
foreach($name in 'retro2004','retro2017','pride','minimal-dark','minimal-light','pixelated','momo','kit') {
    if($name -eq 'minimal-dark'){ $dc.DrawRectangle((Color '#17191C'),$null,(Box 343 426 80 80)) }
    DrawIco $dc "$overlay\browser\components\shell\icons\$name.ico" (51+100*$i) 434 64
    $i++
}
$dc.Close()
$b=[Windows.Media.Imaging.RenderTargetBitmap]::new(880,534,96,96,[Windows.Media.PixelFormats]::Pbgra32)
$b.Render($visual)
$e=[Windows.Media.Imaging.PngBitmapEncoder]::new()
$e.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($b))
$file=[IO.File]::Create("$PSScriptRoot\Prague-Preview.png")
try{$e.Save($file)}finally{$file.Dispose()}
"PASS: $($files.Count) files in source overlay / $icoFrames verified ICO frames"
$files | Group-Object Extension | Sort-Object Name | ForEach-Object { '{0}: {1}' -f $_.Name,$_.Count }
Get-FileHash -LiteralPath "$PSScriptRoot\SHA256SUMS.txt","$brand\firefox.ico","$brand\pbmode.ico","$PSScriptRoot\Prague-Preview.png" | ForEach-Object {"$($_.Hash) $([IO.Path]::GetFileName($_.Path))"}
