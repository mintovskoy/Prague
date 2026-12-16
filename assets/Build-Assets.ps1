# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
#
# Native source artwork for Prague, Windows. No browser binaries are touched.
# Run in Windows PowerShell or pwsh, -STA. Output stays below this directory.
[CmdletBinding()]param([string] $SourceRoot = (Join-Path $PSScriptRoot '..\src'))
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
[Threading.Thread]::CurrentThread.CurrentCulture = [Globalization.CultureInfo]::InvariantCulture
$fontless = 'http://www.w3.org/2000/svg'
$src = (Resolve-Path -LiteralPath "$SourceRoot\browser\branding\unofficial").ProviderPath
$out = "$PSScriptRoot\overlay"
$browser = "$out\browser"
$brand = "$browser\branding\prague"
$ru = "$out\l10n\ru\browser\branding\prague"
$utf = [Text.UTF8Encoding]::new($false)
function Ensure-Parent ([string]$path) {
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path))
}
function Save-Text ([string]$path,[string]$content) {
    Ensure-Parent $path
    [IO.File]::WriteAllText($path, ($content -replace "\r\n?",[char]10).TrimEnd()+[char]10, $utf)
}
function Read-Source([string]$name) { [IO.File]::ReadAllText("$src\$name") }
function Copy-Meta([string]$name) { Save-Text "$brand\$name" (Read-Source $name) }
function Save-Bytes([string]$path,[byte[]]$bytes) { Ensure-Parent $path; [IO.File]::WriteAllBytes($path,$bytes) }
Add-Type -AssemblyName WindowsBase,PresentationCore
$svgMpl = '<!-- This Source Code Form is subject to the terms of the Mozilla Public
   - License, v. 2.0. If a copy of the MPL was not distributed with this file,
   - You can obtain one at http://mozilla.org/MPL/2.0/. -->'
$mpl = '# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.'
$ink = '#1B1D20'
$paper = '#F4EFE5'
# Prague's open counter and diagonal stem are carried over from the original app.
# On small surfaces the left and right stems land on the 16-pixel grid.
$p = 'M32 22 H69 C86 22 99 34 99 51 C99 67 86 80 69 80 H55 L72 63 C78 62 82 57 82 51 C82 44 77 39 69 39 H50 V99 L32 110 Z'
$pSmall = 'M32 24 H68 C85 24 96 35 96 52 C96 68 84 80 68 80 H54 L70 64 C76 63 80 58 80 52 C80 45 75 40 68 40 H48 V98 L32 108 Z'
$plate = 'M64 1 C89 1 102 1 112 8 C126 18 127 31 127 64 C127 97 126 110 112 120 C102 127 89 127 64 127 C39 127 26 127 16 120 C2 110 1 97 1 64 C1 31 2 18 16 8 C26 1 39 1 64 1 Z'
$inner = 'M64 3 C89 3 101 3 111 10 C124 19 125 32 125 64 C125 96 124 109 111 118 C101 125 89 125 64 125 C39 125 27 125 17 118 C4 109 3 96 3 64 C3 32 4 19 17 10 C27 3 39 3 64 3 Z'
$circle = 'M64 2 A62 62 0 1 0 64 126 A62 62 0 1 0 64 2 Z'
# Bespoke six-letter wordmark. Glyph outlines, never system fonts or Web fonts.
$word = @(
 'M0 4 H34 C55 4 66 15 66 32 C66 49 54 60 34 60 H20 L34 46 C45 46 50 41 50 32 C50 23 44 18 34 18 H16 V75 H0 Z',
 'M73 20 H87 V29 C91 22 98 18 109 19 V34 C95 33 88 39 88 51 V75 H73 Z',
 'M138 19 C123 19 112 26 111 38 H125 C126 33 130 31 137 31 C145 31 149 34 149 40 V42 L132 44 C116 45 109 51 109 61 C109 71 117 77 129 77 C138 77 145 74 149 69 V75 H163 V40 C163 26 154 19 138 19 Z M149 52 V54 C149 62 142 66 134 66 C128 66 124 64 124 60 C124 56 127 54 135 53 Z',
 'M198 19 C183 19 172 30 172 47 C172 64 182 75 198 75 C207 75 213 71 217 66 V71 C217 81 211 86 202 86 C195 86 190 84 188 79 H173 C176 92 186 98 202 98 C221 98 232 88 232 71 V20 H217 V27 C213 22 206 19 198 19 Z M202 32 C211 32 217 38 217 47 C217 56 211 62 202 62 C193 62 187 56 187 47 C187 38 193 32 202 32 Z',
 'M243 20 H258 V51 C258 60 262 64 270 64 C278 64 283 58 283 49 V20 H298 V75 H284 V68 C280 74 273 77 265 77 C251 77 243 68 243 53 Z',
 'M336 19 C318 19 307 31 307 48 C307 66 319 77 337 77 C351 77 361 70 364 59 H349 C347 63 343 65 337 65 C329 65 323 61 322 53 H365 V48 C365 30 354 19 336 19 Z M322 43 C323 35 328 31 336 31 C344 31 349 35 350 43 Z'
) -join ' '
function Shape([string]$fill,[string]$d) { [pscustomobject]@{Fill=$fill;D=$d} }
function Get-Art([string]$design,[int]$size=128) {
    $mark = if($size -lt 28){$pSmall}else{$p}
    switch($design) {
        main {
            Shape '#46494C' $plate
            Shape $ink $inner
            Shape $paper $mark
        }
        private {
            Shape '#504960' $plate
            Shape '#2C253A' $inner
            Shape '#E3D8F2' $mark
            Shape '#E3D8F2' 'M78 95 V91 A11 11 0 0 1 100 91 V95 H104 V113 H74 V95 Z M84 95 H94 V91 A5 5 0 0 0 84 91 Z'
            if ($size -gt 24){ Shape '#2C253A' 'M87 103 A3 3 0 1 1 91 103 V109 H87 Z' }
        }
        document {
            Shape '#44474B' 'M24 2 H76 L111 37 V116 Q111 126 101 126 H24 Q14 126 14 116 V12 Q14 2 24 2 Z'
            Shape $paper 'M24 7 H73 V32 Q73 41 82 41 H106 V116 Q106 121 101 121 H24 Q19 121 19 116 V12 Q19 7 24 7 Z'
            Shape '#C9C7BE' 'M78 11 L103 36 H82 Q78 36 78 32 Z'
            Shape $ink 'M42 45 H67 C80 45 89 54 89 66 C89 78 80 86 67 86 H58 L70 74 C74 73 77 70 77 66 C77 61 73 57 67 57 H55 V99 L42 107 Z'
        }
        document_pdf {
            Shape '#44474B' 'M24 2 H76 L111 37 V116 Q111 126 101 126 H24 Q14 126 14 116 V12 Q14 2 24 2 Z'
            Shape $paper 'M24 7 H73 V32 Q73 41 82 41 H106 V116 Q106 121 101 121 H24 Q19 121 19 116 V12 Q19 7 24 7 Z'
            Shape '#C9C7BE' 'M78 11 L103 36 H82 Q78 36 78 32 Z'
            Shape $ink 'M32 18 H48 A13 13 0 0 1 48 44 H42 L50 36 C56 34 54 26 48 26 H40 V53 L32 58 Z'
            Shape '#813F3B' 'M8 65 H116 Q121 65 121 70 V106 Q121 111 116 111 H8 Q3 111 3 106 V70 Q3 65 8 65 Z'
            Shape '#FFFFFF' 'M18 73 H32 C48 73 48 95 32 95 H26 V103 H18 Z M26 80 V88 H32 C38 88 38 80 32 80 Z M49 73 H61 C82 73 82 103 61 103 H49 Z M57 80 V96 H61 C71 96 71 80 61 80 Z M82 73 H106 V80 H90 V86 H104 V93 H90 V103 H82 Z'
        }
        newwindow {
            Shape $ink $plate
            Shape $paper 'M25 25 H103 Q109 25 109 31 V97 Q109 103 103 103 H25 Q19 103 19 97 V31 Q19 25 25 25 Z M28 48 V94 H100 V48 Z'
            Shape $paper 'M59 54 H69 V66 H81 V76 H69 V88 H59 V76 H47 V66 H59 Z'
        }
        newtab {
            Shape $ink $plate
            Shape $paper 'M12 95 H18 Q24 95 25 88 L32 44 Q34 32 46 32 H82 Q94 32 96 44 L103 88 Q104 95 110 95 H116 V104 H12 Z M33 95 H95 L87 46 Q87 41 81 41 H47 Q41 41 41 46 Z'
            Shape $paper 'M59 51 H69 V63 H81 V73 H69 V85 H59 V73 H47 V63 H59 Z'
        }
        'minimal-dark' { Shape $paper $mark }
        'minimal-light' { Shape $ink $mark }
        retro2004 { Shape '#2C5255' $circle; Shape '#DFDBC9' $mark }
        retro2017 { Shape '#D1AE84' $plate; Shape '#332722' $mark }
        kit { Shape '#EEEEE9' $plate; Shape '#486654' $mark }
        momo { Shape '#B8C4D2' $circle; Shape '#222A41' $mark }
        pride {
            Shape $ink $plate
            Shape $paper $mark
            Shape '#D98181' 'M63 95 H70 V108 H63 Z'
            Shape '#E7AA68' 'M70 95 H77 V108 H70 Z'
            Shape '#ECCB7E' 'M77 95 H84 V108 H77 Z'
            Shape '#8ABB95' 'M84 95 H91 V108 H84 Z'
            Shape '#7DA4D0' 'M91 95 H98 V108 H91 Z'
            Shape '#A691C4' 'M98 95 H105 V108 H98 Z'
        }
        pixelated {
            Shape '#32343B' 'M16 0 H112 V8 H120 V16 H128 V112 H120 V120 H112 V128 H16 V120 H8 V112 H0 V16 H8 V8 H16 Z'
            Shape $paper 'M32 24 H80 V32 H88 V40 H96 V64 H88 V72 H80 V80 H56 V72 H64 V64 H80 V40 H48 V104 H40 V112 H32 Z'
        }
        default { throw "Unknown artwork: $design" }
    }
}
function Save-Svg([string]$path,[object[]]$shapes,[string]$view='0 0 128 128',[string]$attrs='') {
    $lines = @($svgMpl,"<svg xmlns='$fontless' viewBox='$view' $attrs>")
    foreach($layer in $shapes) { $lines += "  <path fill='$($layer.Fill)' fill-rule='evenodd' d='$($layer.D)'/>" }
    $lines += '</svg>'
    Save-Text $path ($lines -join [char]10)
}
function Paint([string]$hex){ [Windows.Media.SolidColorBrush]::new([Windows.Media.ColorConverter]::ConvertFromString($hex)) }
function Rect([double]$x,[double]$y,[double]$w,[double]$h){ [Windows.Rect]::new($x,$y,$w,$h) }
function Draw-Logo($dc,[string]$design,[double]$x,[double]$y,[double]$size) {
    $dc.PushTransform([Windows.Media.TranslateTransform]::new($x,$y))
    $dc.PushTransform([Windows.Media.ScaleTransform]::new(($size/128),($size/128)))
    foreach($layer in (Get-Art $design $size)) {
        $dc.DrawGeometry((Paint $layer.Fill),$null,[Windows.Media.Geometry]::Parse($layer.D))
    }
    $dc.Pop(); $dc.Pop()
}
function Draw-Word($dc,[double]$x,[double]$y,[double]$width,[string]$color) {
    $dc.PushTransform([Windows.Media.TranslateTransform]::new($x,$y))
    $dc.PushTransform([Windows.Media.ScaleTransform]::new(($width/365),($width/365)))
    $dc.DrawGeometry((Paint $color),$null,[Windows.Media.Geometry]::Parse($word)); $dc.Pop(); $dc.Pop()
}
function Render([int]$w,[int]$h,[scriptblock]$draw) {
    $factor = if([math]::Max($w,$h) -le 128){6}elseif([Math]::Max($w,$h) -le 440){3}else{1}
    $v = [Windows.Media.DrawingVisual]::new()
    $dc = $v.RenderOpen()
    $dc.PushTransform([Windows.Media.ScaleTransform]::new($factor,$factor))
    & $draw $dc
    $dc.Pop();$dc.Close()
    $b=[Windows.Media.Imaging.RenderTargetBitmap]::new($w*$factor,$h*$factor,96,96,[Windows.Media.PixelFormats]::Pbgra32)
    $b.Render($v)
    if($factor -gt 1) {
        $small=[Windows.Media.DrawingVisual]::new()
        [Windows.Media.RenderOptions]::SetBitmapScalingMode($small,[Windows.Media.BitmapScalingMode]::Fant)
        $s=$small.RenderOpen(); $s.DrawImage($b,(Rect 0 0 $w $h));$s.Close()
        $b=[Windows.Media.Imaging.RenderTargetBitmap]::new($w,$h,96,96,[Windows.Media.PixelFormats]::Pbgra32)
        $b.Render($small)
    }
    $b.Freeze()
    return $b
}
function Encode($b,[string]$type='png') {
    $e = switch($type) {
        png { [Windows.Media.Imaging.PngBitmapEncoder]::new() }
        bmp { [Windows.Media.Imaging.BmpBitmapEncoder]::new() }
        jpg { $jpeg=[Windows.Media.Imaging.JpegBitmapEncoder]::new(); $jpeg.QualityLevel=95; $jpeg }
    }
    $format = if($type -eq 'png'){[Windows.Media.PixelFormats]::Bgra32}else{[Windows.Media.PixelFormats]::Bgr24}
    $im=[Windows.Media.Imaging.FormatConvertedBitmap]::new($b,$format,$null,0)
    $e.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($im))
    $s=[IO.MemoryStream]::new()
    try { $e.Save($s); return ,$s.ToArray() } finally { $s.Dispose() }
}
function PNG([string]$path,[string]$design,[int]$size) {
    $b=Render $size $size {param($dc) Draw-Logo $dc $design 0 0 $size}
    Save-Bytes $path (Encode $b)
}
function Tile([string]$path,[string]$design,[int]$width,[int]$height,[double]$ratio) {
    $logo=[Math]::Round([Math]::Min($width,$height)*$ratio)
    $b=Render $width $height {param($dc) Draw-Logo $dc $design (($width-$logo)/2) (($height-$logo)/2) $logo}
    Save-Bytes $path (Encode $b)
}
# Conventional 32-bit, bottom-up DIB + AND mask at <=64 px, lossless PNG above.
# ICO pixels are straight alpha, not WPF's premultiplied representation.
function Dib($b,[int]$n) {
    $im=[Windows.Media.Imaging.FormatConvertedBitmap]::new($b,[Windows.Media.PixelFormats]::Bgra32,$null,0)
    $pitch=4*$n; $raw=[byte[]]::new($pitch*$n); $im.CopyPixels($raw,$pitch,0)
    $stride=[int]([Math]::Ceiling($n/32)*4)
    $mask=[byte[]]::new($stride*$n)
    $s=[IO.MemoryStream]::new();$bw=[IO.BinaryWriter]::new($s)
    try {
        $bw.Write([int]40);$bw.Write([int]$n);$bw.Write([int]($n*2));$bw.Write([uint16]1);$bw.Write([uint16]32)
        $bw.Write([int]0);$bw.Write([int]($pitch*$n));$bw.Write([byte[]]::new(16))
        for($y=0;$y -lt $n;$y++) {
            $row=($n-1-$y)*$pitch
            $bw.Write($raw,$row,$pitch)
            for($x=0;$x -lt $n;$x++) {
                if($raw[$row+$x*4+3] -eq 0) {
                    $index=($stride*$y)+($x -shr 3)
                    $mask[$index]=$mask[$index] -bor (128 -shr ($x -band 7))
                }
            }
        }
        $bw.Write($mask);$bw.Flush();return ,$s.ToArray()
    } finally { $bw.Dispose();$s.Dispose() }
}
function Ico([string]$path,[string]$design,[int[]]$sizes) {
    $s=[IO.MemoryStream]::new();$bw=[IO.BinaryWriter]::new($s)
    try {
        $bw.Write([uint16]0);$bw.Write([uint16]1);$bw.Write([uint16]$sizes.Count)
        $offset=6+16*$sizes.Count
        $parts=[Collections.Generic.List[byte[]]]::new()
        foreach($n in $sizes) {
            $bitmap=Render $n $n {param($dc) Draw-Logo $dc $design 0 0 $n}
            if ($n -le 64) { $bytes=Dib $bitmap $n } else { $bytes=Encode $bitmap }
            $parts.Add($bytes)
            $bw.Write([byte]($n % 256));$bw.Write([byte]($n % 256));$bw.Write([uint16]0)
            $bw.Write([uint16]1);$bw.Write([uint16]32);$bw.Write([int]$bytes.Length);$bw.Write([int]$offset)
            $offset+=$bytes.Length
        }
        foreach($bytes in $parts){ $bw.Write([byte[]]$bytes) }
        $bw.Flush();Save-Bytes $path $s.ToArray()
    } finally { $bw.Dispose();$s.Dispose() }
}
$allSizes = 16,20,24,32,40,48,64,96,128,256
$custom = 'retro2004','retro2017','pride','minimal-dark','minimal-light','pixelated','momo','kit'
$artMain=@(Get-Art 'main')
$artPrivate=@(Get-Art 'private')
Save-Svg "$PSScriptRoot\Prague.svg" $artMain '0 0 128 128' 'width="512" height="512"'
Save-Svg "$PSScriptRoot\Prague-Private.svg" $artPrivate '0 0 128 128' 'width="512" height="512"'
Save-Svg "$PSScriptRoot\Prague-Wordmark.svg" @((Shape $ink $word)) '0 0 366 99'
Save-Svg "$brand\content\about-logo.svg" $artMain '0 0 128 128' 'width="512" height="512"'
Save-Svg "$brand\content\about-logo-private.svg" $artPrivate '0 0 128 128' 'width="512" height="512"'
Save-Svg "$brand\content\about-wordmark.svg" @((Shape 'context-fill #F4EFE5' $word)) '0 0 366 99'
Save-Svg "$brand\content\firefox-wordmark.svg" @((Shape 'context-fill light-dark(#1B1D20, #F4EFE5)' $word)) '0 0 366 99'
Save-Svg "$brand\content\document_pdf.svg" @(Get-Art 'document_pdf') '0 0 128 128' 'width="256" height="256"'
Save-Svg "$browser\components\aboutwelcome\assets\splash-logo.svg" $artMain '-101 0 330 128'
Save-Svg "$browser\extensions\newtab\data\content\assets\firefox.svg" $artMain
Save-Svg "$browser\themes\shared\sidebar\firefox.svg" @((Shape 'context-fill' $p)) '5 6 116 116' 'width="26" height="26"'
Save-Svg "$browser\themes\shared\icons\window-firefox.svg" @((Shape 'context-fill' 'M2 0 H14 Q16 0 16 2 V12 Q16 14 14 14 H2 Q0 14 0 12 V2 Q0 0 2 0 Z M1.25 3.25 V12 Q1.25 12.75 2 12.75 H14 Q14.75 12.75 14.75 12 V3.25 Z M5.5 4.5 H8.6 C12 4.5 12 9 8.6 9 H7.5 L8.75 7.7 C10 7.7 10 5.8 8.6 5.8 H7 V11 L5.5 12 Z')) '0 0 16 14' 'width="16" height="14" fill-opacity="context-fill-opacity"'
# Generic share and mobile icons for links pointing outside Prague.
Save-Svg "$browser\base\content\logos\share-firefox.svg" @((Shape 'context-fill' 'M7.25 10 V3.1 L4.4 6 L3.3 4.95 L8 0.15 L12.7 4.95 L11.6 6 L8.75 3.1 V10 Z M1 7.25 H4.5 V8.75 H2.5 V14 H13.5 V8.75 H11.5 V7.25 H15 V14 Q15 15.5 13.5 15.5 H2.5 Q1 15.5 1 14 Z')) '0 0 16 16' 'width="16" height="16"'
Save-Svg "$browser\base\content\logos\firefox.svg" @((Shape 'context-fill #818389' 'M7 1 H17 Q20 1 20 4 V20 Q20 23 17 23 H7 Q4 23 4 20 V4 Q4 1 7 1 Z M7 3 Q6 3 6 4 V20 Q6 21 7 21 H17 Q18 21 18 20 V4 Q18 3 17 3 Z M9 17 H15 V19 H9 Z')) '0 0 24 24'
Ico "$brand\firefox.ico" main $allSizes
Ico "$brand\firefox64.ico" main (64,32,48,16)
Ico "$brand\pbmode.ico" private $allSizes
foreach($design in 'document','document_pdf'){ Ico "$brand\$design.ico" $design (16,24,32,48,64,128,256) }
foreach($design in 'newwindow','newtab'){ Ico "$brand\$design.ico" $design (16,20,24,32,48) }
foreach($design in $custom){ Ico "$browser\components\shell\icons\$design.ico" $design (16,20,24,32,40,48,64,128,256) }
foreach($n in 16,22,24,32,48,64,128,256){ PNG "$brand\default$n.png" main $n }
PNG "$brand\content\about-logo.png" main 192
PNG "$brand\content\about-logo@2x.png" main 384
PNG "$brand\content\about-logo-private.png" private 192
PNG "$brand\content\about-logo-private@2x.png" private 384
Tile "$brand\content\about.png" main 300 236 0.76
foreach($t in @('VisualElements','PrivateBrowsing')){
    $variant=if($t -eq 'VisualElements'){'main'}else{'private'}
    Tile "$brand\$($t)_70.png" $variant 142 142 0.66
    Tile "$brand\$($t)_150.png" $variant 300 300 0.58
}
$msix = "$brand\msix\Assets"
PNG "$msix\Document44x44.png" document 44
Tile "$msix\LargeTile.scale-200.png" main 620 620 0.52
Tile "$msix\MedTile.scale-200.png" main 300 300 0.58
Tile "$msix\SmallTile.scale-200.png" main 142 142 0.66
Tile "$msix\Square150x150Logo.scale-200.png" main 300 300 0.67
foreach($variant in 'altform-lightunplated_targetsize-256','altform-unplated_targetsize-256','targetsize-256'){
    PNG "$msix\Square44x44Logo.$variant.png" main 256
}
Tile "$msix\Square44x44Logo.scale-200.png" main 88 88 0.88
Tile "$msix\StoreLogo.scale-200.png" main 100 100 0.84
Tile "$msix\Wide310x150Logo.scale-200.png" main 620 300 0.58
foreach($direction in '','RTL'){
    $xPos=if($direction -eq 'RTL'){8}else{100}
    $bmp=Render 150 57 {param($dc) $dc.DrawRectangle((Paint '#FFFFFF'),$null,(Rect 0 0 150 57)); Draw-Logo $dc main $xPos 7 42}
    Save-Bytes "$brand\wizHeader$direction.bmp" (Encode $bmp bmp)
}
$bmp=Render 164 314 {param($dc)
    $dc.DrawRectangle((Paint '#303338'),$null,(Rect 0 0 164 314))
    Draw-Logo $dc main 39 92 86;Draw-Word $dc 32 193 100 $paper
}
Save-Bytes "$brand\wizWatermark.bmp" (Encode $bmp bmp)
$bg=Render 1344 822 {param($dc)
    $dc.DrawRectangle((Paint $ink),$null,(Rect 0 0 1344 822))
    Draw-Word $dc 595 47 154 $paper
}
Save-Bytes "$brand\stubinstaller\bgstub.jpg" (Encode $bg jpg)
# A local-only unofficial desktop build: no third-party online installer.
# Keep build-time filenames stable; these names are consumed by moz.build.
Copy-Meta 'moz.build'
Copy-Meta 'content\moz.build'
Copy-Meta 'locales\moz.build'
Save-Text "$brand\locales\jar.mn" (Read-Source '..\official\locales\jar.mn')
Save-Text "$brand\content\jar.mn" ((Read-Source 'content\jar.mn').TrimEnd() + [char]10 + '  content/branding/about-logo-private.svg')
Save-Text "$brand\configure.sh" ($mpl + @'

MOZ_APP_DISPLAYNAME=Prague
MOZ_MACBUNDLE_ID=prague
'@)
$ftl = $mpl + @'

## Keep the product name unchanged in all locales.
-brand-shorter-name = Prague
-brand-short-name = Prague
-brand-shortcut-name = Prague
-brand-full-name = Prague
-brand-product-name = Prague
-vendor-short-name = Prague
trademarkInfo = { " " }
'@
$props = $mpl + @'

brandShorterName=Prague
brandShortName=Prague
brandFullName=Prague
'@
foreach($folder in "$brand\locales\en-US",$ru) {
    Save-Text "$folder\brand.ftl" $ftl
    Save-Text "$folder\brand.properties" $props
}
$nsis = Read-Source 'branding.nsi'
$nsis = ($nsis -split '# NSIS branding defines')[0] + @'
# Prague is supplied as a local build, not by the upstream download service.
!define BrandFullNameInternal "Prague"
!define BrandFullName         "Prague"
!define CompanyName           "Prague"
!define URLInfoAbout          "about:about"
!define HelpLink              "about:support"
!define URLSystemRequirements "about:support"
!define Channel               "unofficial"

# Never emit a Prague stub that would fetch a different product or use its
# signing identity. Only a full, offline package is supported.
!ifdef StubURLVersion
  !error "Prague does not ship an online installer. Use the full package."
!endif

'@ + [char]10 + $nsis.Substring($nsis.IndexOf('# Dialog units'))
Save-Text "$brand\branding.nsi" $nsis
foreach($file in 'firefox.VisualElementsManifest.xml','private_browsing.VisualElementsManifest.xml') {
    Save-Text "$brand\$file" ((Read-Source $file).Replace('#14171a','#27292C'))
}
Save-Text "$brand\prague.VisualElementsManifest.xml" ((Read-Source 'firefox.VisualElementsManifest.xml').Replace('#14171a','#27292C'))
Copy-Meta 'stubinstaller\profile_cleanup_page.css'
Save-Text "$brand\stubinstaller\installing_page.css" ((Read-Source 'stubinstaller\installing_page.css').Replace('#f5cbf6','#414347').Replace('#7543e3','#f2ede4'))
$pref = Read-Source 'pref\firefox-branding.js'
$pref = $pref.Replace('pref("startup.homepage_welcome_url.additional", "");',@'
pref("startup.homepage_welcome_url.additional", "");
pref("browser.aboutwelcome.enabled", false);
pref("browser.aboutwelcome.experimentsGate.enabled", false);
pref("browser.preferences.moreFromMozilla", false);
pref("browser.vpn_promo.enabled", false);
pref("browser.promo.relay.enabled", false);
'@)
# Never route a manual Prague update to an unrelated Nightly build. Preserve
# verification, update timings and the release self-XSS console protection.
$pref=$pref.Replace('"app.update.url.manual", "https://nightly.mozilla.org"','"app.update.url.manual", "about:support"').Replace('"app.update.url.details", "https://nightly.mozilla.org"','"app.update.url.details", "about:buildconfig"').Replace('"devtools.selfxss.count", 5','"devtools.selfxss.count", 0')
Save-Text "$brand\pref\firefox-branding.js" $pref
$css = (Read-Source 'content\aboutDialog.css').Replace('#130829','#17191c').Replace('color: #fff;','color: #f2ede4;').Replace('hsla(235, 43%, 10%, 0.5)','#222428').Replace('@media not ((prefers-contrast) and (prefers-color-scheme: light))','@media (prefers-color-scheme: dark) and (forced-colors: none)')
Save-Text "$brand\content\aboutDialog.css" $css
Save-Svg "$browser\themes\shared\sidebar\foxy.svg" $artMain '0 -15 128 158' 'width="52" height="64"'
