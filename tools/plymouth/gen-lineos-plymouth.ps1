# Generates the LineOS Plymouth theme images (run on Windows, System.Drawing).
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = "$dir\out"
$S = 480                        # master size of the square logo (px)

function New-Canvas($w, $h) {
  $b = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($b)
  $g.Clear([System.Drawing.Color]::Transparent)
  $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAlias'
  $g.InterpolationMode = 'HighQualityBicubic'; $g.PixelOffsetMode = 'HighQuality'
  return @($b, $g)
}
function Ink-Box($b) {   # bounding box of non-transparent pixels
  $minx=$b.Width; $miny=$b.Height; $maxx=-1; $maxy=-1
  $data = $b.LockBits((New-Object System.Drawing.Rectangle 0,0,$b.Width,$b.Height), 'ReadOnly', ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb))
  $bytes = New-Object byte[] ($data.Stride * $b.Height)
  [System.Runtime.InteropServices.Marshal]::Copy($data.Scan0, $bytes, 0, $bytes.Length); $b.UnlockBits($data)
  for ($y=0; $y -lt $b.Height; $y++) { $row = $y*$data.Stride
    for ($x=0; $x -lt $b.Width; $x++) { if ($bytes[$row + $x*4 + 3] -gt 8) {
      if ($x -lt $minx){$minx=$x}; if ($x -gt $maxx){$maxx=$x}; if ($y -lt $miny){$miny=$y}; if ($y -gt $maxy){$maxy=$y} } } }
  return New-Object System.Drawing.Rectangle $minx, $miny, ($maxx-$minx+1), ($maxy-$miny+1)
}
function Save-Crop($b, $r, $name) {
  $c = $b.Clone($r, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)); $c.Save("$out\$name", [System.Drawing.Imaging.ImageFormat]::Png); $c.Dispose()
  "{0}: {1}x{2}" -f $name, $r.Width, $r.Height
}

# ---- 1. logo: LineOS green square with the black dash ---------------------
foreach ($v in @(@('logo.png', 57,198,83), @('logo-glow.png', 128,221,143))) {
  $b,$g = New-Canvas $S $S; $g.SmoothingMode = 'None'
  $g.FillRectangle((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255,$v[1],$v[2],$v[3]))), 0, 0, $S, $S)
  $g.FillRectangle([System.Drawing.Brushes]::Black, [int]($S*0.375), [int]($S*0.6625), [int]($S*0.2375), [int]($S*0.03125))
  $b.Save("$out\$($v[0])", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $b.Dispose(); "$($v[0]): ${S}x${S}"
}

# ---- 2. text: "LineOS" (one image per letter) and "1.0" -------------------
$pfc = New-Object System.Drawing.Text.PrivateFontCollection; $pfc.AddFontFile("$dir\Montserrat.ttf")
$fam = $pfc.Families | Where-Object { $_.Name -eq 'Montserrat Medium' }
# cap height in the video = 0.375 x square; Montserrat cap height = 700/1000 em
$em = [single]($S * 0.375 / 0.70 * 0.935)   # 'LineOS' ink = 0.384 x square (video)
$emv = [single]($S * 0.375 / 0.70 * 0.975)  # '1.0' ink = 0.375 x square (video)
$font = New-Object System.Drawing.Font $fam, $em, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
$fmt = [System.Drawing.StringFormat]::GenericTypographic.Clone()
$fmt.FormatFlags = $fmt.FormatFlags -bor [System.Drawing.StringFormatFlags]::MeasureTrailingSpaces
$text = 'LineOS'; $cw = [int]($em*5); $ch = [int]($em*1.6); $ox = [single]($em*0.3); $oy = [single]($em*0.2)

# full word (to get the common crop box) and per-letter boundaries
$b,$g = New-Canvas $cw $ch
$g.DrawString($text, $font, [System.Drawing.Brushes]::White, $ox, $oy, $fmt)
$box = Ink-Box $b
Save-Crop $b $box 'wordmark.png' | Out-Host
$g.Dispose(); $b.Dispose()
$ranges = @(); for ($i=0; $i -lt $text.Length; $i++) { $ranges += New-Object System.Drawing.CharacterRange $i, 1 }
$fmt.SetMeasurableCharacterRanges($ranges)
$b,$g = New-Canvas $cw $ch
$regions = $g.MeasureCharacterRanges($text, $font, (New-Object System.Drawing.RectangleF $ox, $oy, $cw, $ch), $fmt)
$rects = $regions | ForEach-Object { $_.GetBounds($g) }
$g.Dispose(); $b.Dispose()
for ($i=0; $i -lt $text.Length; $i++) {
  $l = if ($i -eq 0) { 0 } else { ($rects[$i-1].Right + $rects[$i].Left) / 2 }
  $r = if ($i -eq $text.Length-1) { $cw } else { ($rects[$i].Right + $rects[$i+1].Left) / 2 }
  $b,$g = New-Canvas $cw $ch
  $g.SetClip((New-Object System.Drawing.RectangleF $l, 0, ($r-$l), $ch))
  $g.DrawString($text, $font, [System.Drawing.Brushes]::White, $ox, $oy, $fmt)
  Save-Crop $b $box "letter$i.png" | Out-Host
  $g.Dispose(); $b.Dispose()
}
$b,$g = New-Canvas $cw $ch
$fontv = New-Object System.Drawing.Font $fam, $emv, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
$g.DrawString('1.0', $fontv, (New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255,118,118,118))), $ox, $oy, $fmt)
Save-Crop $b (Ink-Box $b) 'version.png' | Out-Host
$g.Dispose(); $b.Dispose()

# ---- 3. spinner: white ring with a fading tail ---------------------------
$N = 256; $b,$g = New-Canvas $N $N
$th = [single]($N*0.09); $rad = ($N - $th)/2 - 2
$rect = New-Object System.Drawing.RectangleF (($N/2)-$rad), (($N/2)-$rad), (2*$rad), (2*$rad)
$faint = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(40,255,255,255)), $th
$g.DrawEllipse($faint, $rect)
$steps = 120
for ($k=0; $k -lt $steps; $k++) {            # 270 degree arc, alpha 0 -> 255
  $a = [int](255 * [math]::Pow(($k+1)/$steps, 1.6))
  $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb($a,255,255,255)), $th
  $pen.StartCap = 'Flat'; $pen.EndCap = if ($k -eq $steps-1) { 'Round' } else { 'Flat' }
  $g.DrawArc($pen, $rect, [single](-90 + $k*270/$steps), [single](270/$steps + 0.6)); $pen.Dispose()
}
$b.Save("$out\spinner.png", [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $b.Dispose(); "spinner.png: ${N}x${N}"

# ---- layout numbers for the script (in units of the square size) ----------
$sq = $S
"wordmark ink: {0:N3}S wide, {1:N3}S high" -f ($box.Width/$sq), ($box.Height/$sq)
