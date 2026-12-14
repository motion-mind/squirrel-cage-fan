$ErrorActionPreference = 'Stop'

$COS30 = [Math]::Cos([Math]::PI / 6.0)
$SIN30 = 0.5

# Canonical shared isometric grid (identical across all 13 AHU/VAV tiles)
$OX = 256.0
$OY = 242.0
$SCALE = 0.85

function Iso([double]$x, [double]$y, [double]$z) {
    $sx = $OX + ($x - $y) * $COS30 * $SCALE
    $sy = $OY + ($x + $y) * $SIN30 * $SCALE - $z * $SCALE
    return @($sx, $sy)
}

function Fmt([double]$v) {
    return $v.ToString("0.00", [System.Globalization.CultureInfo]::InvariantCulture)
}

function Fmt5([double]$v) {
    return $v.ToString("0.00000", [System.Globalization.CultureInfo]::InvariantCulture)
}

function FmtPt($p) {
    return "$(Fmt $p[0]),$(Fmt $p[1])"
}

function PolyPts($pts3d) {
    $parts = foreach ($p in $pts3d) {
        FmtPt (Iso $p[0] $p[1] $p[2])
    }
    return ($parts -join ' ')
}

function PathPts($pts3d, [bool]$close = $true) {
    $sb = New-Object System.Text.StringBuilder
    for ($i = 0; $i -lt $pts3d.Count; $i++) {
        $pt = Iso $pts3d[$i][0] $pts3d[$i][1] $pts3d[$i][2]
        if ($i -eq 0) { [void]$sb.Append("M $(FmtPt $pt)") }
        else { [void]$sb.Append(" L $(FmtPt $pt)") }
    }
    if ($close) { [void]$sb.Append(" Z") }
    return $sb.ToString()
}

function IsoBoxFaces([double]$x0, [double]$x1, [double]$y0, [double]$y1, [double]$z0, [double]$z1) {
    $top = @(@($x0,$y0,$z1), @($x1,$y0,$z1), @($x1,$y1,$z1), @($x0,$y1,$z1))
    $fl  = @(@($x0,$y1,$z1), @($x1,$y1,$z1), @($x1,$y1,$z0), @($x0,$y1,$z0))
    $fr  = @(@($x1,$y0,$z1), @($x1,$y1,$z1), @($x1,$y1,$z0), @($x1,$y0,$z0))
    return ,@($top, $fl, $fr)
}

# ==============================================================================
# Air Handler Unit (AHU) Inline Cutaway Ductwork with Exposed Plenum Fan
#   - Squirrel cage blower rotated 90 deg around Z so its shaft aligns inline
#     with the duct axis (+X), unhoused/exposed inside the pressurized AHU plenum
#   - Spins CLOCKWISE (0deg -> 360deg) with 18 backward-curved blades
#   - Inlet bulkhead wall + venturi cone at rear of plenum, coaxial TEFC drive
#     motor on steel pedestal downstream
# ==============================================================================
$DUCT_X_REAR  = -190.0
$CHAM_X0      = -140.0
$CHAM_X1      =  140.0
$DUCT_X_FRONT =  190.0

$DUCT_Y0 = -64.0
$DUCT_Y1 =  64.0
$DUCT_Z0 = -64.0
$DUCT_Z1 =  64.0

# Cutaway window bounds inside the central AHU fan chamber
$CUT_X0     = -124.0
$CUT_X1     =  124.0
$CUT_Y_BACK =  -44.0
$CUT_Z_SILL =  -48.0
$WALL_T     =    3.2

# Inline AHU Plenum Fan coordinates (shaft along X at y=0, z=2)
$YC = 0.0
$ZC = 2.0

$BULKHEAD_X = -108.0   # Steel inlet partition separating intake duct from AHU plenum
$DRUM_X0    =  -98.0   # Rear shroud rim of exposed squirrel cage wheel
$DRUM_X1    =  -36.0   # Front shroud rim of exposed squirrel cage wheel
$MOTOR_X0   =   13.0   # Front bearing face of coaxial TEFC drive motor
$MOTOR_X1   =   59.0   # Rear fan cowl of motor

# Isometric affine matrix for the Y-Z plane (normal +X, facing front-right):
# Local (p, q) -> y = YC - p, z = ZC - q
#   sx = sx0 + (COS30*SCALE)*p
#   sy = sy0 + (-SIN30*SCALE)*p + (SCALE)*q
# Determinant = +COS30*SCALE^2 > 0 (orientation-preserving: 0deg->360deg is CLOCKWISE!)
$mA =  $COS30 * $SCALE
$mB = -$SIN30 * $SCALE
$mC =  0.0
$mD =  $SCALE
$matYZ = "matrix($(Fmt5 $mA) $(Fmt5 $mB) $(Fmt5 $mC) $(Fmt5 $mD) 0 0)"

function DuctFlangeSvg([double]$xPos, [double]$thick = 7.0, [double]$pad = 8.0, [bool]$openEnd = $false) {
    $x0 = $xPos - $thick / 2.0
    $x1 = $xPos + $thick / 2.0
    $y0 = $DUCT_Y0 - $pad
    $y1 = $DUCT_Y1 + $pad
    $z0 = $DUCT_Z0 - $pad
    $z1 = $DUCT_Z1 + $pad
    $faces = IsoBoxFaces $x0 $x1 $y0 $y1 $z0 $z1
    $top = $faces[0]; $fl = $faces[1]; $fr = $faces[2]
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add("    <polygon points=`"$(PolyPts $top)`" fill=`"url(#flangeTop)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $fl)`" fill=`"url(#flangeSide)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")
    if ($openEnd) {
        $lines.Add("    <polygon points=`"$(PolyPts $fr)`" fill=`"url(#flangeFront)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")
        $iy0 = $DUCT_Y0 + 4.0; $iy1 = $DUCT_Y1 - 4.0
        $iz0 = $DUCT_Z0 + 4.0; $iz1 = $DUCT_Z1 - 4.0
        $innerRect = @(@($x1,$iy0,$iz1), @($x1,$iy1,$iz1), @($x1,$iy1,$iz0), @($x1,$iy0,$iz0))
        $lines.Add("    <polygon points=`"$(PolyPts $innerRect)`" fill=`"url(#ductInterior)`" stroke=`"#0f172a`" stroke-width=`"1.5`" stroke-linejoin=`"round`"/>")
        $depth = 68.0
        $innerFloor = @(@($x1,$iy0,$iz0), @($x1,$iy1,$iz0), @(($x1-$depth),$iy1,$iz0), @(($x1-$depth),$iy0,$iz0))
        $innerBack  = @(@($x1,$iy0,$iz1), @($x1,$iy0,$iz0), @(($x1-$depth),$iy0,$iz0), @(($x1-$depth),$iy0,$iz1))
        $pS1 = Iso $x1 $iy0 $iz0
        $pS2 = Iso ($x1-$depth) $iy0 $iz0
        $lines.Add('    <g clip-path="url(#openDuctClip)">')
        $lines.Add("      <polygon points=`"$(PolyPts $innerFloor)`" fill=`"#334155`" opacity=`"0.85`"/>")
        $lines.Add("      <polygon points=`"$(PolyPts $innerBack)`" fill=`"#1e293b`" opacity=`"0.92`"/>")
        $lines.Add("      <line x1=`"$(Fmt $pS1[0])`" y1=`"$(Fmt $pS1[1])`" x2=`"$(Fmt $pS2[0])`" y2=`"$(Fmt $pS2[1])`" stroke=`"#475569`" stroke-width=`"1.2`"/>")
        $lines.Add('    </g>')
        $bolts = @(
            @($x1, ($y0+5.0), ($z1-5.0)),
            @($x1, 0.0,       ($z1-5.0)),
            @($x1, ($y1-5.0), ($z1-5.0)),
            @($x1, ($y1-5.0), 0.0),
            @($x1, ($y1-5.0), ($z0+5.0)),
            @($x1, 0.0,       ($z0+5.0)),
            @($x1, ($y0+5.0), ($z0+5.0)),
            @($x1, ($y0+5.0), 0.0)
        )
        foreach ($b in $bolts) {
            $sp = Iso $b[0] $b[1] $b[2]
            $lines.Add("    <circle cx=`"$(Fmt $sp[0])`" cy=`"$(Fmt $sp[1])`" r=`"2.1`" fill=`"#e2e8f0`" stroke=`"#1e293b`" stroke-width=`"0.9`"/>")
        }
    } else {
        $lines.Add("    <polygon points=`"$(PolyPts $fr)`" fill=`"url(#flangeFront)`" stroke=`"#1e293b`" stroke-width=`"1.4`" stroke-linejoin=`"round`"/>")
        foreach ($by in @(-48.0, 0.0, 48.0)) {
            $sp = Iso $xPos $by $z1
            $lines.Add("    <ellipse cx=`"$(Fmt $sp[0])`" cy=`"$(Fmt $sp[1])`" rx=`"2.3`" ry=`"1.4`" fill=`"#f1f5f9`" stroke=`"#1e293b`" stroke-width=`"0.8`"/>")
        }
        foreach ($bz in @(-46.0, 0.0, 46.0)) {
            $sp = Iso $xPos $y1 $bz
            $lines.Add("    <circle cx=`"$(Fmt $sp[0])`" cy=`"$(Fmt $sp[1])`" r=`"1.9`" fill=`"#cbd5e1`" stroke=`"#1e293b`" stroke-width=`"0.8`"/>")
        }
    }
    return ($lines -join "`n")
}

function DuctSectionSvg([double]$xa, [double]$xb) {
    $faces = IsoBoxFaces $xa $xb $DUCT_Y0 $DUCT_Y1 $DUCT_Z0 $DUCT_Z1
    $top = $faces[0]; $fl = $faces[1]
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add("    <polygon points=`"$(PolyPts $top)`" fill=`"url(#ductTop)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $fl)`" fill=`"url(#ductSide)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")

    $xm = ($xa + $xb) / 2.0
    $tc = Iso $xm 0.0 $DUCT_Z1
    $t00 = Iso ($xa+2) ($DUCT_Y0+2) $DUCT_Z1
    $t10 = Iso ($xb-2) ($DUCT_Y0+2) $DUCT_Z1
    $t11 = Iso ($xb-2) ($DUCT_Y1-2) $DUCT_Z1
    $t01 = Iso ($xa+2) ($DUCT_Y1-2) $DUCT_Z1
    $lines.Add("    <polygon points=`"$(FmtPt $t00) $(FmtPt $t10) $(FmtPt $tc)`" fill=`"#ffffff`" opacity=`"0.22`"/>")
    $lines.Add("    <polygon points=`"$(FmtPt $t01) $(FmtPt $t11) $(FmtPt $tc)`" fill=`"#475569`" opacity=`"0.09`"/>")
    $lines.Add("    <line x1=`"$(Fmt $t00[0])`" y1=`"$(Fmt $t00[1])`" x2=`"$(Fmt $t11[0])`" y2=`"$(Fmt $t11[1])`" stroke=`"#94a3b8`" stroke-width=`"0.9`" opacity=`"0.55`"/>")
    $lines.Add("    <line x1=`"$(Fmt $t10[0])`" y1=`"$(Fmt $t10[1])`" x2=`"$(Fmt $t01[0])`" y2=`"$(Fmt $t01[1])`" stroke=`"#f8fafc`" stroke-width=`"0.9`" opacity=`"0.65`"/>")

    $sc = Iso $xm $DUCT_Y1 0.0
    $s00 = Iso ($xa+2) $DUCT_Y1 ($DUCT_Z1-2)
    $s10 = Iso ($xb-2) $DUCT_Y1 ($DUCT_Z1-2)
    $s11 = Iso ($xb-2) $DUCT_Y1 ($DUCT_Z0+2)
    $s01 = Iso ($xa+2) $DUCT_Y1 ($DUCT_Z0+2)
    $lines.Add("    <polygon points=`"$(FmtPt $s00) $(FmtPt $s10) $(FmtPt $sc)`" fill=`"#ffffff`" opacity=`"0.14`"/>")
    $lines.Add("    <polygon points=`"$(FmtPt $s01) $(FmtPt $s11) $(FmtPt $sc)`" fill=`"#0f172a`" opacity=`"0.10`"/>")
    $lines.Add("    <line x1=`"$(Fmt $s00[0])`" y1=`"$(Fmt $s00[1])`" x2=`"$(Fmt $s11[0])`" y2=`"$(Fmt $s11[1])`" stroke=`"#64748b`" stroke-width=`"0.9`" opacity=`"0.45`"/>")
    $lines.Add("    <line x1=`"$(Fmt $s10[0])`" y1=`"$(Fmt $s10[1])`" x2=`"$(Fmt $s01[0])`" y2=`"$(Fmt $s01[1])`" stroke=`"#e2e8f0`" stroke-width=`"0.9`" opacity=`"0.45`"/>")
    return ($lines -join "`n")
}

# ==============================================================================
# AHU Chamber Interior + Steel Inlet Partition Bulkhead & Venturi Inlet Cone
# ==============================================================================
function ChamberInteriorSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $xa = $CHAM_X0 + 3.5
    $xb = $CHAM_X1 - 3.5
    $y0 = $DUCT_Y0 + $WALL_T
    $y1 = $DUCT_Y1 - $WALL_T
    $z0 = $DUCT_Z0 + $WALL_T
    $z1 = $DUCT_Z1 - $WALL_T

    $lines.Add('  <g id="chamber-interior">')
    # Back-right interior wall (y = y0)
    $backWall = @(@($xa,$y0,$z1), @($xb,$y0,$z1), @($xb,$y0,$z0), @($xa,$y0,$z0))
    $lines.Add("    <polygon points=`"$(PolyPts $backWall)`" fill=`"url(#chamberBackWall)`" stroke=`"#0f172a`" stroke-width=`"1.3`"/>")

    # Rear duct intake opening (x = xa)
    $rearOpening = @(@($xa,$y0,$z1), @($xa,$y1,$z1), @($xa,$y1,$z0), @($xa,$y0,$z0))
    $lines.Add("    <polygon points=`"$(PolyPts $rearOpening)`" fill=`"url(#rearPassageGrad)`" stroke=`"#0f172a`" stroke-width=`"1.3`"/>")

    # Interior floor (z = z0)
    $floor = @(@($xa,$y0,$z0), @($xb,$y0,$z0), @($xb,$y1,$z0), @($xa,$y1,$z0))
    $lines.Add("    <polygon points=`"$(PolyPts $floor)`" fill=`"url(#chamberFloor)`" stroke=`"#0f172a`" stroke-width=`"1.3`"/>")

    # Subtle interior AHU panel seam lines
    foreach ($rx in @(-45.0, 20.0, 85.0)) {
        $p1 = Iso $rx $y0 $z1; $p2 = Iso $rx $y0 $z0; $p3 = Iso $rx $y1 $z0
        $lines.Add("    <line x1=`"$(Fmt $p1[0])`" y1=`"$(Fmt $p1[1])`" x2=`"$(Fmt $p2[0])`" y2=`"$(Fmt $p2[1])`" stroke=`"#334155`" stroke-width=`"1.0`" opacity=`"0.6`"/>")
        $lines.Add("    <line x1=`"$(Fmt $p2[0])`" y1=`"$(Fmt $p2[1])`" x2=`"$(Fmt $p3[0])`" y2=`"$(Fmt $p3[1])`" stroke=`"#475569`" stroke-width=`"1.0`" opacity=`"0.5`"/>")
    }

    # Incoming intake airflow wisps traveling along +X in the rear intake section before the bulkhead
    $lines.Add('    <g class="airflow-group" fill="none" stroke-linecap="round">')
    foreach ($st in @(@(-16.0, 14.0, "0s"), @(0.0, 2.0, "-0.35s"), @(16.0, -10.0, "-0.7s"))) {
        $p0 = Iso ($xa + 4.0) $st[0] $st[1]
        $p1 = Iso ($BULKHEAD_X - 2.0) $st[0] $st[1]
        $d = "M $(FmtPt $p0) L $(FmtPt $p1)"
        $lines.Add("      <path d=`"$d`" stroke=`"#38bdf8`" stroke-width=`"2.0`" opacity=`"0.24`"/>")
        $lines.Add("      <path d=`"$d`" class=`"airflow-line`" style=`"animation-delay:$($st[2])`" stroke=`"#38bdf8`" stroke-width=`"2.3`"/>")
    }
    $lines.Add('    </g>')

    # Soft cast shadows under the exposed plenum fan & motor pedestal on the AHU floor
    $fanSh = @(@(($DRUM_X0 - 4.0),-44.0,$z0), @(($DRUM_X1 + 6.0),-44.0,$z0), @(($DRUM_X1 + 6.0),44.0,$z0), @(($DRUM_X0 - 4.0),44.0,$z0))
    $motSh = @(@(($MOTOR_X0 - 6.0),-30.0,$z0), @(($MOTOR_X1 + 6.0),-30.0,$z0), @(($MOTOR_X1 + 6.0),30.0,$z0), @(($MOTOR_X0 - 6.0),30.0,$z0))
    $lines.Add("    <polygon points=`"$(PolyPts $fanSh)`" fill=`"#020617`" opacity=`"0.40`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $motSh)`" fill=`"#020617`" opacity=`"0.36`"/>")

    # Steel AHU Inlet Partition Bulkhead Wall (x = BULKHEAD_X, thickness 5)
    $bh = IsoBoxFaces ($BULKHEAD_X - 5.0) $BULKHEAD_X $y0 $y1 $z0 $z1
    $lines.Add("    <polygon points=`"$(PolyPts $bh[0])`" fill=`"#527ca3`" stroke=`"#0f172a`" stroke-width=`"1.3`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $bh[1])`" fill=`"#2c4e6e`" stroke=`"#0f172a`" stroke-width=`"1.3`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $bh[2])`" fill=`"url(#bulkheadFace)`" stroke=`"#0f172a`" stroke-width=`"1.4`" stroke-linejoin=`"round`"/>")

    # Rolled Venturi Inlet Cone protruding from bulkhead (+X) into the eye of the squirrel cage drum!
    foreach ($cone in @(
        @(0.0,  42.0, "#35618a", "#0f172a"),
        @(3.5,  39.0, "#4e7fae", "#0f172a"),
        @(7.0,  36.0, "#6b9cc9", "#1e293b"),
        @(8.5,  32.5, "#090e1a", "#0f172a")
    )) {
        $cc = Iso ($BULKHEAD_X + $cone[0]) $YC $ZC
        $lines.Add("    <g transform=`"translate($(Fmt $cc[0]),$(Fmt $cc[1])) $matYZ`"><circle cx=`"0`" cy=`"0`" r=`"$(Fmt $cone[1])`" fill=`"$($cone[2])`" stroke=`"$($cone[3])`" stroke-width=`"1.2`"/></g>")
    }
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

# ==============================================================================
# Exposed 3D Spinning Squirrel Cage Blower Wheel (Shaft along +X, CLOCKWISE!)
# ==============================================================================
$R_bladeOut = 45.5
$R_bladeIn  = 33.0
$N_blades   = 18

$bladeParts = New-Object System.Collections.Generic.List[string]
for ($i = 0; $i -lt $N_blades; $i++) {
    $a0   = ($i * 360.0 / $N_blades) * [Math]::PI / 180.0
    # Backward-curved (throwing) for CLOCKWISE rotation (+a direction in SVG local coords!)
    $aMid = $a0 - 4.0 * [Math]::PI / 180.0
    $aOut = $a0 - 14.0 * [Math]::PI / 180.0
    $th   = 4.8 * [Math]::PI / 180.0

    $rMid = ($R_bladeIn + $R_bladeOut) * 0.5
    $p0   = $R_bladeIn  * [Math]::Cos($a0);    $q0  = $R_bladeIn  * [Math]::Sin($a0)
    $pm1  = $rMid       * [Math]::Cos($aMid);  $qm1 = $rMid       * [Math]::Sin($aMid)
    $p1   = $R_bladeOut * [Math]::Cos($aOut);  $q1  = $R_bladeOut * [Math]::Sin($aOut)

    # Leading edge offset in +a direction
    $p1b  = $R_bladeOut * [Math]::Cos($aOut + $th);         $q1b = $R_bladeOut * [Math]::Sin($aOut + $th)
    $pm2  = $rMid       * [Math]::Cos($aMid + $th * 1.15);  $qm2 = $rMid       * [Math]::Sin($aMid + $th * 1.15)
    $p0b  = $R_bladeIn  * [Math]::Cos($a0   + $th * 0.95);  $q0b = $R_bladeIn  * [Math]::Sin($a0   + $th * 0.95)

    $bladeParts.Add("M $(Fmt $p0),$(Fmt $q0) Q $(Fmt $pm1),$(Fmt $qm1) $(Fmt $p1),$(Fmt $q1) L $(Fmt $p1b),$(Fmt $q1b) Q $(Fmt $pm2),$(Fmt $qm2) $(Fmt $p0b),$(Fmt $q0b) Z")
}
$bladesD = ($bladeParts -join ' ')

$iy0 = $DUCT_Y0 + 4.0; $iy1 = $DUCT_Y1 - 4.0
$iz0 = $DUCT_Z0 + 4.0; $iz1 = $DUCT_Z1 - 4.0
$openX = $DUCT_X_FRONT + 3.5
$openRect = @(@($openX,$iy0,$iz1), @($openX,$iy1,$iz1), @($openX,$iy1,$iz0), @($openX,$iy0,$iz0))

# Reusable steel drive shaft polygon (x = -65 -> MOTOR_X0) split at x = -49.5 inside the
# open eye of the wheel so upper-left front scroll blades pass IN FRONT of the inner shaft
# while the outer shaft passes IN FRONT of lower-right front scroll blades!
$rShaft = 5.6
$shBack = @(); $shFront = @()
$shSteps = 16
for ($i = 0; $i -le $shSteps; $i++) {
    $ang = (-45.0 + 180.0 * $i / $shSteps) * [Math]::PI / 180.0
    $sy = $YC + $rShaft * [Math]::Cos($ang)
    $sz = $ZC + $rShaft * [Math]::Sin($ang)
    $shBack  += ,@(-65.0, $sy, $sz)
    $shFront += ,@($MOTOR_X0, $sy, $sz)
}
[array]::Reverse($shFront)
$shaftPts = PolyPts ($shBack + $shFront)
$shaftSplitX = (Iso -49.5 $YC $ZC)[0]

$defsExtra = @"
    <clipPath id="openDuctClip">
      <polygon points="$(PolyPts $openRect)"/>
    </clipPath>
    <clipPath id="shaftInnerClip">
      <rect x="0" y="0" width="$(Fmt ($shaftSplitX + 0.4))" height="512"/>
    </clipPath>
    <clipPath id="shaftOuterClip">
      <rect x="$(Fmt ($shaftSplitX - 0.4))" y="0" width="512" height="512"/>
    </clipPath>
    <path id="bladeRingGeom" d="$bladesD"/>
    <polygon id="driveShaftGeom" points="$shaftPts" fill="url(#shaftGrad)" stroke="#0f172a" stroke-width="1.2" stroke-linejoin="round"/>
"@

function ExposedSquirrelCageSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add('  <g id="exposed-squirrel-cage">')

    # 1. Rear brushed-steel retaining shroud ring at x = DRUM_X0 (-98)
    $cBack = Iso $DRUM_X0 $YC $ZC
    $lines.Add("    <g transform=`"translate($(Fmt $cBack[0]),$(Fmt $cBack[1])) $matYZ`">")
    $lines.Add('      <g class="fan-spin">')
    $lines.Add("        <circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeOut + 0.5))`" fill=`"none`" stroke=`"#334155`" stroke-width=`"5.0`"/>")
    $lines.Add("        <circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeOut + 2.2))`" fill=`"none`" stroke=`"#0f172a`" stroke-width=`"1.3`"/>")
    $lines.Add('      </g>')
    $lines.Add('    </g>')

    # 2. Rear half of 3D extruded spinning squirrel cage barrel (x = -97 -> -69, 11 slices)
    $rearSlices = @(
        @(-97.0, "#334155", "#0f172a", "0.8"),
        @(-94.2, "#3b4b61", "#0f172a", "0.7"),
        @(-91.4, "#44566e", "#0f172a", "0.7"),
        @(-88.6, "#4d617b", "#1e293b", "0.7"),
        @(-85.8, "#576d89", "#1e293b", "0.7"),
        @(-83.0, "#627996", "#1e293b", "0.7"),
        @(-80.2, "#6e86a4", "#1e293b", "0.7"),
        @(-77.4, "#7b93b1", "#1e293b", "0.7"),
        @(-74.6, "#88a0bd", "#1e293b", "0.7"),
        @(-71.8, "#96adc9", "#334155", "0.7"),
        @(-69.0, "#a4bad4", "#334155", "0.7")
    )
    foreach ($sl in $rearSlices) {
        $cs = Iso $sl[0] $YC $ZC
        $lines.Add("    <g transform=`"translate($(Fmt $cs[0]),$(Fmt $cs[1])) $matYZ`">")
        $lines.Add("      <g class=`"fan-spin`" fill=`"$($sl[1])`" stroke=`"$($sl[2])`" stroke-width=`"$($sl[3])`">")
        $lines.Add('        <use href="#bladeRingGeom"/>')
        $lines.Add('      </g>')
        $lines.Add('    </g>')
    }

    # 3. Center structural spider-hub backplate inside the drum (x = -67)
    $cMid = Iso -67.0 $YC $ZC
    $lines.Add("    <g transform=`"translate($(Fmt $cMid[0]),$(Fmt $cMid[1])) $matYZ`">")
    $lines.Add('      <g class="fan-spin">')
    $lines.Add("        <circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeIn + 2.0))`" fill=`"url(#hubPlateGrad)`" stroke=`"#1e293b`" stroke-width=`"1.3`"/>")
    for ($k = 0; $k -lt 6; $k++) {
        $ang = ($k * 60.0) * [Math]::PI / 180.0
        $x1 = 12.0*[Math]::Cos($ang); $y1 = 12.0*[Math]::Sin($ang)
        $x2 = 32.0*[Math]::Cos($ang); $y2 = 32.0*[Math]::Sin($ang)
        $lines.Add("        <line x1=`"$(Fmt $x1)`" y1=`"$(Fmt $y1)`" x2=`"$(Fmt $x2)`" y2=`"$(Fmt $y2)`" stroke=`"#cbd5e1`" stroke-width=`"2.8`" stroke-linecap=`"round`"/>")
        $bx = 16.5*[Math]::Cos($ang + 0.52); $by = 16.5*[Math]::Sin($ang + 0.52)
        $lines.Add("        <circle cx=`"$(Fmt $bx)`" cy=`"$(Fmt $by)`" r=`"1.8`" fill=`"#e2e8f0`" stroke=`"#0f172a`" stroke-width=`"0.7`"/>")
    }
    $lines.Add('        <circle cx="0" cy="0" r="12.5" fill="#64748b" stroke="#0f172a" stroke-width="1.2"/>')
    $lines.Add('      </g>')
    $lines.Add('    </g>')

    # Center mid-drum stiffener ring band (authentic wide squirrel cage retaining band at x = -66)
    $cBand = Iso -66.0 $YC $ZC
    $lines.Add("    <g transform=`"translate($(Fmt $cBand[0]),$(Fmt $cBand[1])) $matYZ`"><circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeOut + 0.8))`" fill=`"none`" stroke=`"#cbd5e1`" stroke-width=`"2.6`" opacity=`"0.85`"/></g>")

    # 3b. Inner segment of drive shaft emerging from center hub (occluded by upper-left front scroll blades!)
    $lines.Add('    <g clip-path="url(#shaftInnerClip)"><use href="#driveShaftGeom"/></g>')

    # 4. Front half of 3D extruded spinning squirrel cage barrel (x = -64 -> -36, 11 slices)
    $frontSlices = @(
        @(-64.0, "#6c829e", "#1e293b", "0.7"),
        @(-61.2, "#778da8", "#1e293b", "0.7"),
        @(-58.4, "#8398b2", "#1e293b", "0.7"),
        @(-55.6, "#90a4bd", "#1e293b", "0.7"),
        @(-52.8, "#9db0c8", "#1e293b", "0.7"),
        @(-50.0, "#abbdd3", "#334155", "0.7"),
        @(-47.2, "#b9c9dd", "#334155", "0.7"),
        @(-44.4, "#c7d5e6", "#334155", "0.7"),
        @(-41.6, "#d5e1ef", "#334155", "0.8"),
        @(-38.8, "#e3ecf6", "#1e293b", "0.9"),
        @(-36.0, "#f1f6fb", "#1e293b", "1.1")
    )
    foreach ($sl in $frontSlices) {
        $cs = Iso $sl[0] $YC $ZC
        $lines.Add("    <g transform=`"translate($(Fmt $cs[0]),$(Fmt $cs[1])) $matYZ`">")
        $lines.Add("      <g class=`"fan-spin`" fill=`"$($sl[1])`" stroke=`"$($sl[2])`" stroke-width=`"$($sl[3])`">")
        $lines.Add('        <use href="#bladeRingGeom"/>')
        $lines.Add('      </g>')
        $lines.Add('    </g>')
    }

    # 5. Front brushed-steel retaining shroud ring + rivets + subtle motion-blur speed arcs (x = -35)
    $cFront = Iso -35.0 $YC $ZC
    $lines.Add("    <g transform=`"translate($(Fmt $cFront[0]),$(Fmt $cFront[1])) $matYZ`">")
    $lines.Add('      <g class="fan-spin">')
    $lines.Add("        <circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeOut - 0.8))`" fill=`"none`" stroke=`"#cbd5e1`" stroke-width=`"4.0`" opacity=`"0.95`"/>")
    $lines.Add("        <circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeOut + 1.2))`" fill=`"none`" stroke=`"#1e293b`" stroke-width=`"1.3`"/>")
    $lines.Add("        <circle cx=`"0`" cy=`"0`" r=`"$(Fmt ($R_bladeIn + 0.6))`" fill=`"none`" stroke=`"#f8fafc`" stroke-width=`"1.5`" opacity=`"0.88`"/>")
    $lines.Add('        <path d="M 39.0,0 A 39.0,39.0 0 0 1 12.1,37.1" fill="none" stroke="#e0f2fe" stroke-width="2.4" stroke-linecap="round" opacity="0.58"/>')
    $lines.Add('        <path d="M -19.5,33.8 A 39.0,39.0 0 0 1 -37.7,-10.1" fill="none" stroke="#e0f2fe" stroke-width="2.2" stroke-linecap="round" opacity="0.48"/>')
    $lines.Add('        <path d="M -12.1,-37.1 A 39.0,39.0 0 0 1 31.6,-22.9" fill="none" stroke="#bae6fd" stroke-width="2.3" stroke-linecap="round" opacity="0.52"/>')
    for ($k = 0; $k -lt 6; $k++) {
        $ang = ($k * 60.0 + 15.0) * [Math]::PI / 180.0
        $rx = ($R_bladeOut - 0.8) * [Math]::Cos($ang)
        $ry = ($R_bladeOut - 0.8) * [Math]::Sin($ang)
        $lines.Add("        <circle cx=`"$(Fmt $rx)`" cy=`"$(Fmt $ry)`" r=`"1.4`" fill=`"#334155`"/>")
    }
    $lines.Add('      </g>')
    $lines.Add('    </g>')
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

# ==============================================================================
# Exposed Coaxial Drive Shaft + Steel AHU Motor Pedestal + TEFC Drive Motor
# ==============================================================================
function DriveShaftAndMotorSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add('  <g id="drive-shaft-and-motor">')

    # 1. Steel AHU Motor Pedestal Frame bolted to duct floor (z = -60.8 -> -18)
    $zFloor = $DUCT_Z0 + $WALL_T
    # Base plate on floor
    $bp = IsoBoxFaces ($MOTOR_X0 - 8.0) ($MOTOR_X1 + 4.0) -28.0 28.0 $zFloor ($zFloor + 5.0)
    $lines.Add("    <polygon points=`"$(PolyPts $bp[0])`" fill=`"#475569`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $bp[1])`" fill=`"#334155`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $bp[2])`" fill=`"#1e293b`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")

    # Twin pedestal risers supporting motor frame
    foreach ($yb in @(@(-20.0, -9.0), @(9.0, 20.0))) {
        $leg = IsoBoxFaces ($MOTOR_X0 + 2.0) ($MOTOR_X1 - 6.0) $yb[0] $yb[1] ($zFloor + 5.0) ($ZC - 15.0)
        $lines.Add("    <polygon points=`"$(PolyPts $leg[0])`" fill=`"#52647a`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
        $lines.Add("    <polygon points=`"$(PolyPts $leg[1])`" fill=`"#3b4c61`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
        $lines.Add("    <polygon points=`"$(PolyPts $leg[2])`" fill=`"#273549`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    }

    # 2. Outer segment of exposed spinning steel drive shaft (passes in front of lower-right scroll blades -> MOTOR_X0)
    $lines.Add('    <g clip-path="url(#shaftOuterClip)"><use href="#driveShaftGeom"/></g>')

    # Rotation indicator / shaft coupling collar positioned right against the motor body
    $cCpl = Iso ($MOTOR_X0 - 13.5) $YC $ZC
    $lines.Add("    <g transform=`"translate($(Fmt $cCpl[0]),$(Fmt $cCpl[1])) $matYZ`">")
    $lines.Add('      <circle cx="0" cy="0" r="8.2" fill="#64748b" stroke="#0f172a" stroke-width="1.1"/>')
    $lines.Add('      <g class="fan-spin">')
    $lines.Add('        <rect x="2.2" y="-1.8" width="4.6" height="3.6" rx="0.6" fill="#0f172a"/>')
    $lines.Add('        <circle cx="-4.2" cy="0" r="1.5" fill="#e2e8f0"/>')
    $lines.Add('      </g>')
    $lines.Add('    </g>')

    # 3. Coaxial TEFC Electric Drive Motor (along X: x = MOTOR_X0 -> MOTOR_X1, radius = 19)
    $rm = 19.0
    $mBack = @(); $mFront = @()
    $mSteps = 22
    for ($i = 0; $i -le $mSteps; $i++) {
        $ang = (-45.0 + 180.0 * $i / $mSteps) * [Math]::PI / 180.0
        $my = $YC + $rm * [Math]::Cos($ang)
        $mz = $ZC + $rm * [Math]::Sin($ang)
        $mBack  += ,@($MOTOR_X0, $my, $mz)
        $mFront += ,@($MOTOR_X1, $my, $mz)
    }
    [array]::Reverse($mFront)
    $lines.Add("    <polygon points=`"$(PolyPts ($mBack + $mFront))`" fill=`"url(#motorBody)`" stroke=`"#0f172a`" stroke-width=`"1.5`" stroke-linejoin=`"round`"/>")

    # Cooling fins along motor barrel (parallel to X)
    foreach ($deg in @(-25, 0, 25, 50, 75, 100, 120)) {
        $ang = $deg * [Math]::PI / 180.0
        $my = $YC + $rm * [Math]::Cos($ang)
        $mz = $ZC + $rm * [Math]::Sin($ang)
        $p1 = Iso ($MOTOR_X0 + 6.0) $my $mz
        $p2 = Iso ($MOTOR_X1 - 8.0) $my $mz
        $sc = if ($deg -ge 40 -and $deg -le 105) { "#94a3b8" } else { "#0f172a" }
        $lines.Add("    <line x1=`"$(Fmt $p1[0])`" y1=`"$(Fmt $p1[1])`" x2=`"$(Fmt $p2[0])`" y2=`"$(Fmt $p2[1])`" stroke=`"$sc`" stroke-width=`"1.5`" opacity=`"0.68`" stroke-linecap=`"round`"/>")
    }

    # Motor rear end-cap facing front-right (+X) with synchronized spinning cooling-fan rotation indicator
    $cMotEnd = Iso $MOTOR_X1 $YC $ZC
    $lines.Add("    <g transform=`"translate($(Fmt $cMotEnd[0]),$(Fmt $cMotEnd[1])) $matYZ`">")
    $lines.Add("      <circle cx=`"0`" cy=`"0`" r=`"$(Fmt $rm)`" fill=`"#334155`" stroke=`"#0f172a`" stroke-width=`"1.5`"/>")
    $lines.Add('      <circle cx="0" cy="0" r="13.8" fill="#1e293b" stroke="#475569" stroke-width="1.0"/>')
    $lines.Add('      <g class="fan-spin">')
    $lines.Add('        <line x1="-11.5" y1="0" x2="11.5" y2="0" stroke="#64748b" stroke-width="2.2" stroke-linecap="round"/>')
    $lines.Add('        <line x1="0" y1="-11.5" x2="0" y2="11.5" stroke="#64748b" stroke-width="2.2" stroke-linecap="round"/>')
    $lines.Add('        <circle cx="0" cy="0" r="4.2" fill="#94a3b8" stroke="#0f172a" stroke-width="0.9"/>')
    $lines.Add('        <circle cx="2.0" cy="0" r="1.2" fill="#0f172a"/>')
    $lines.Add('      </g>')
    $lines.Add('      <circle cx="0" cy="0" r="9.0" fill="none" stroke="#475569" stroke-width="0.9"/>')
    $lines.Add('    </g>')

    # Electrical conduit junction box on top of motor
    $jb = IsoBoxFaces ($MOTOR_X0 + 12.0) ($MOTOR_X0 + 34.0) -9.5 9.5 ($ZC + $rm - 3.0) ($ZC + $rm + 11.0)
    $lines.Add("    <polygon points=`"$(PolyPts $jb[0])`" fill=`"#64748b`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $jb[1])`" fill=`"#475569`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $jb[2])`" fill=`"#334155`" stroke=`"#0f172a`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

# ==============================================================================
# Internal Plenum Airflow: Radial discharge off exposed wheel turning into +X!
# ==============================================================================
function PlenumAirflowSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add('  <g id="plenum-airflow" class="airflow-group" fill="none" stroke-linecap="round">')
    $ux = $COS30; $uy = $SIN30; $nx = -$uy; $ny = $ux

    # Radial-outward curves flinging off the top, front-left, and lower-left of the spinning wheel
    # and bending forward along +X through the pressurized AHU plenum toward the discharge duct!
    $plenumCurves = @(
        # Top radial throw -> sweeps forward over motor along +X
        @(@(-66.0, -8.0,  46.0), @(-13.0, -14.0,  56.0), @( 68.0, -14.0,  42.0), "0s"),
        # Upper front-left radial throw -> sweeps forward alongside motor
        @(@(-58.0, 44.0,  22.0), @( -3.0,  52.0,  20.0), @( 74.0,  40.0,  14.0), "-0.35s"),
        # Lower front-left radial throw -> sweeps forward past pedestal
        @(@(-56.0, 42.0, -24.0), @( -1.0,  50.0, -28.0), @( 70.0,  38.0, -26.0), "-0.7s")
    )
    foreach ($pc in $plenumCurves) {
        $s0 = Iso $pc[0][0] $pc[0][1] $pc[0][2]
        $sc = Iso $pc[1][0] $pc[1][1] $pc[1][2]
        $s1 = Iso $pc[2][0] $pc[2][1] $pc[2][2]
        $d = "M $(FmtPt $s0) Q $(FmtPt $sc) $(FmtPt $s1)"
        $lines.Add("    <path d=`"$d`" stroke=`"#38bdf8`" stroke-width=`"2.2`" opacity=`"0.24`"/>")
        $lines.Add("    <path d=`"$d`" class=`"airflow-line`" style=`"animation-delay:$($pc[3])`" stroke=`"url(#airFlowGrad)`" stroke-width=`"2.6`"/>")
        # Arrowhead tangent to end of quadratic curve (s1 - sc)
        $dx = $s1[0] - $sc[0]; $dy = $s1[1] - $sc[1]
        $len = [Math]::Sqrt($dx*$dx + $dy*$dy)
        $tx = $dx / $len; $ty = $dy / $len
        $tnx = -$ty; $tny = $tx
        $w1x = $s1[0] - $tx*6.5 + $tnx*3.3; $w1y = $s1[1] - $ty*6.5 + $tny*3.3
        $w2x = $s1[0] - $tx*6.5 - $tnx*3.3; $w2y = $s1[1] - $ty*6.5 - $tny*3.3
        $w1 = @($w1x, $w1y); $w2 = @($w2x, $w2y)
        $lines.Add("    <path d=`"M $(FmtPt $w1) L $(FmtPt $s1) L $(FmtPt $w2)`" stroke=`"#38bdf8`" stroke-width=`"2.0`" stroke-linejoin=`"round`" opacity=`"0.84`"/>")
    }
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

# ==============================================================================
# Foreground L-Shaped Galvanized Duct Cutaway Shell
# ==============================================================================
function ChamberCutawayShellSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $xa = $CHAM_X0 + 3.5
    $xb = $CHAM_X1 - 3.5
    $y0 = $DUCT_Y0; $y1 = $DUCT_Y1
    $z0 = $DUCT_Z0; $z1 = $DUCT_Z1
    $t  = $WALL_T

    $lines.Add('  <g id="duct-cutaway-shell">')
    # Exposed beveled sheet-metal cut edges
    $lipTopBack  = @(@($CUT_X0,$CUT_Y_BACK,$z1), @($CUT_X1,$CUT_Y_BACK,$z1), @($CUT_X1,$CUT_Y_BACK,($z1-$t)), @($CUT_X0,$CUT_Y_BACK,($z1-$t)))
    $lipLeftTop  = @(@($CUT_X0,$CUT_Y_BACK,$z1), @($CUT_X0,$y1,$z1), @($CUT_X0,$y1,($z1-$t)), @($CUT_X0,$CUT_Y_BACK,($z1-$t)))
    $lipLeftSide = @(@($CUT_X0,($y1-$t),$z1), @($CUT_X0,$y1,$z1), @($CUT_X0,$y1,$CUT_Z_SILL), @($CUT_X0,($y1-$t),$CUT_Z_SILL))
    $lipBotSill  = @(@($CUT_X0,($y1-$t),$CUT_Z_SILL), @($CUT_X1,($y1-$t),$CUT_Z_SILL), @($CUT_X1,$y1,$CUT_Z_SILL), @($CUT_X0,$y1,$CUT_Z_SILL))
    $lines.Add("    <polygon points=`"$(PolyPts $lipTopBack)`" fill=`"#e2e8f0`" stroke=`"#1e293b`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $lipLeftTop)`" fill=`"#f1f5f9`" stroke=`"#1e293b`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $lipLeftSide)`" fill=`"#cbd5e1`" stroke=`"#1e293b`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")
    $lines.Add("    <polygon points=`"$(PolyPts $lipBotSill)`" fill=`"#f8fafc`" stroke=`"#1e293b`" stroke-width=`"1.2`" stroke-linejoin=`"round`"/>")

    # Outer galvanized top frame
    $topFrame = @(
        @($xa,      $y0,         $z1),
        @($xb,      $y0,         $z1),
        @($xb,      $y1,         $z1),
        @($CUT_X1,  $y1,         $z1),
        @($CUT_X1,  $CUT_Y_BACK, $z1),
        @($CUT_X0,  $CUT_Y_BACK, $z1),
        @($CUT_X0,  $y1,         $z1),
        @($xa,      $y1,         $z1)
    )
    $lines.Add("    <polygon points=`"$(PolyPts $topFrame)`" fill=`"url(#ductTop)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")

    # Outer galvanized front-left frame
    $sideFrame = @(
        @($xa,     $y1, $z1),
        @($CUT_X0, $y1, $z1),
        @($CUT_X0, $y1, $CUT_Z_SILL),
        @($CUT_X1, $y1, $CUT_Z_SILL),
        @($CUT_X1, $y1, $z1),
        @($xb,     $y1, $z1),
        @($xb,     $y1, $z0),
        @($xa,     $y1, $z0)
    )
    $lines.Add("    <polygon points=`"$(PolyPts $sideFrame)`" fill=`"url(#ductSide)`" stroke=`"#1e293b`" stroke-width=`"1.6`" stroke-linejoin=`"round`"/>")

    $cutEdgeTop  = @(@($CUT_X0,$y1,$z1), @($CUT_X0,$CUT_Y_BACK,$z1), @($CUT_X1,$CUT_Y_BACK,$z1), @($CUT_X1,$y1,$z1))
    $cutEdgeSide = @(@($CUT_X0,$y1,$z1), @($CUT_X0,$y1,$CUT_Z_SILL), @($CUT_X1,$y1,$CUT_Z_SILL), @($CUT_X1,$y1,$z1))
    $lines.Add("    <path d=`"$(PathPts $cutEdgeTop $false)`" fill=`"none`" stroke=`"#f8fafc`" stroke-width=`"1.5`" opacity=`"0.9`"/>")
    $lines.Add("    <path d=`"$(PathPts $cutEdgeSide $false)`" fill=`"none`" stroke=`"#f8fafc`" stroke-width=`"1.3`" opacity=`"0.75`"/>")

    foreach ($rx in @(-84.0, -28.0, 28.0, 84.0)) {
        $sp = Iso $rx $y1 ($CUT_Z_SILL - 9.0)
        $lines.Add("    <circle cx=`"$(Fmt $sp[0])`" cy=`"$(Fmt $sp[1])`" r=`"1.5`" fill=`"#e2e8f0`" stroke=`"#1e293b`" stroke-width=`"0.7`"/>")
    }
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

function DamperHandleSvg() {
    $dx = ($CHAM_X1 + $DUCT_X_FRONT) / 2.0; $dy = $DUCT_Y1 + 1.0; $dz = 0.0
    $c = Iso $dx $dy $dz
    $qPts = @(@(($dx-9),$dy,($dz+11)), @(($dx+9),$dy,($dz+11)), @(($dx+9),$dy,($dz-9)), @(($dx-9),$dy,($dz-9)))
    $h1 = Iso $dx ($dy+3.0) $dz
    $h2 = Iso ($dx+18.0) ($dy+4.5) ($dz+9.0)
    return @"
  <g id="damper-handle">
    <polygon points="$(PolyPts $qPts)" fill="#64748b" stroke="#1e293b" stroke-width="1.2" stroke-linejoin="round"/>
    <circle cx="$(Fmt $c[0])" cy="$(Fmt $c[1])" r="3.4" fill="#cbd5e1" stroke="#1e293b" stroke-width="1.1"/>
    <line x1="$(Fmt $h1[0])" y1="$(Fmt $h1[1])" x2="$(Fmt $h2[0])" y2="$(Fmt $h2[1])" stroke="#1e293b" stroke-width="4.4" stroke-linecap="round"/>
    <line x1="$(Fmt $h1[0])" y1="$(Fmt $h1[1])" x2="$(Fmt $h2[0])" y2="$(Fmt $h2[1])" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round"/>
  </g>
"@
}

function RearAirflowSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add('  <g id="rear-airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">')
    $rearStreams = @(
        @(@(($DUCT_X_REAR - 54.0), -20.0,  22.0), @(($DUCT_X_REAR - 6.0), -20.0,  22.0), "0s"),
        @(@(($DUCT_X_REAR - 62.0),   0.0,   0.0), @(($DUCT_X_REAR - 6.0),   0.0,   0.0), "-0.35s"),
        @(@(($DUCT_X_REAR - 50.0),  20.0, -22.0), @(($DUCT_X_REAR - 6.0),  20.0, -22.0), "-0.7s")
    )
    $ux = $COS30; $uy = $SIN30; $nx = -$uy; $ny = $ux
    foreach ($rs in $rearStreams) {
        $s0 = Iso $rs[0][0] $rs[0][1] $rs[0][2]
        $s1 = Iso $rs[1][0] $rs[1][1] $rs[1][2]
        $d = "M $(FmtPt $s0) L $(FmtPt $s1)"
        $lines.Add("    <path d=`"$d`" stroke=`"#38bdf8`" stroke-width=`"2.2`" opacity=`"0.22`"/>")
        $lines.Add("    <path d=`"$d`" class=`"airflow-line`" style=`"animation-delay:$($rs[2])`" stroke=`"#38bdf8`" stroke-width=`"2.6`"/>")
        $w1x = $s1[0] - $ux*7.0 + $nx*3.5; $w1y = $s1[1] - $uy*7.0 + $ny*3.5
        $w2x = $s1[0] - $ux*7.0 - $nx*3.5; $w2y = $s1[1] - $uy*7.0 - $ny*3.5
        $w1 = @($w1x, $w1y); $w2 = @($w2x, $w2y)
        $lines.Add("    <path d=`"M $(FmtPt $w1) L $(FmtPt $s1) L $(FmtPt $w2)`" stroke=`"#38bdf8`" stroke-width=`"2.1`" stroke-linejoin=`"round`" opacity=`"0.78`"/>")
    }
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

function FrontAirflowSvg() {
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add('  <g id="airflow-indicators" class="airflow-group" fill="none" stroke-linecap="round">')
    $ux = $COS30; $uy = $SIN30; $nx = -$uy; $ny = $ux
    $outStreams = @(
        @(@(($DUCT_X_FRONT - 4.0), -24.0,  22.0), @(($DUCT_X_FRONT + 56.0), -24.0,  22.0), "0s"),
        @(@(($DUCT_X_FRONT - 4.0),   0.0,   0.0), @(($DUCT_X_FRONT + 68.0),   0.0,   0.0), "-0.35s"),
        @(@(($DUCT_X_FRONT - 4.0),  24.0, -22.0), @(($DUCT_X_FRONT + 52.0),  24.0, -22.0), "-0.7s")
    )
    foreach ($os in $outStreams) {
        $s0 = Iso $os[0][0] $os[0][1] $os[0][2]
        $s1 = Iso $os[1][0] $os[1][1] $os[1][2]
        $d = "M $(FmtPt $s0) L $(FmtPt $s1)"
        $lines.Add("    <path d=`"$d`" stroke=`"#38bdf8`" stroke-width=`"2.3`" opacity=`"0.22`"/>")
        $lines.Add("    <path d=`"$d`" class=`"airflow-line`" style=`"animation-delay:$($os[2])`" stroke=`"#38bdf8`" stroke-width=`"2.8`"/>")
        $w1x = $s1[0] - $ux*7.5 + $nx*3.8; $w1y = $s1[1] - $uy*7.5 + $ny*3.8
        $w2x = $s1[0] - $ux*7.5 - $nx*3.8; $w2y = $s1[1] - $uy*7.5 - $ny*3.8
        $w1 = @($w1x, $w1y); $w2 = @($w2x, $w2y)
        $lines.Add("    <path d=`"M $(FmtPt $w1) L $(FmtPt $s1) L $(FmtPt $w2)`" stroke=`"#38bdf8`" stroke-width=`"2.2`" stroke-linejoin=`"round`" opacity=`"0.84`"/>")
    }
    $lines.Add('  </g>')
    return ($lines -join "`n")
}

$zG = $DUCT_Z0 - 16.0
$shPoly = @(@(($DUCT_X_REAR-10),($DUCT_Y0-12),$zG), @(($DUCT_X_FRONT+14),($DUCT_Y0-12),$zG), @(($DUCT_X_FRONT+14),($DUCT_Y1+14),$zG), @(($DUCT_X_REAR-10),($DUCT_Y1+14),$zG))

$svg = @"
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-labelledby="title desc">
  <title id="title">Isometric Air Handler Unit Cutaway with Exposed Inline Supply Fan</title>
  <desc id="desc">An isometric vector illustration of galvanized rectangular HVAC air handler ductwork with an L-shaped cutaway exposing an unhoused inline centrifugal supply fan rotated 90 degrees along the duct axis, spinning clockwise with radial-to-axial airflow and a coaxial TEFC drive motor.</desc>
  <style>
    .fan-spin {
      transform-box: view-box;
      transform-origin: 0px 0px;
      animation: supplyFanSpin var(--fan-dur, 1.6s) linear infinite;
    }
    .airflow-line {
      stroke-dasharray: 16 26;
      animation: airFlowMove var(--flow-dur, 1.1s) linear infinite;
    }
    @keyframes supplyFanSpin {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }
    @keyframes airFlowMove {
      from { stroke-dashoffset: 42; }
      to   { stroke-dashoffset: 0; }
    }
  </style>
  <defs>
    <filter id="softShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>

    <!-- Galvanized Duct Gradients -->
    <linearGradient id="ductTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f1f5f9"/>
      <stop offset="50%" stop-color="#dce4ed"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </linearGradient>
    <linearGradient id="ductSide" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#b8c5d4"/>
      <stop offset="55%" stop-color="#94a3b8"/>
      <stop offset="100%" stop-color="#7c8ea3"/>
    </linearGradient>
    <linearGradient id="flangeTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </linearGradient>
    <linearGradient id="flangeSide" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#7c8ea3"/>
      <stop offset="100%" stop-color="#586a80"/>
    </linearGradient>
    <linearGradient id="flangeFront" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="ductInterior" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>

    <!-- AHU Chamber Interior & Steel Bulkhead Gradients -->
    <linearGradient id="chamberBackWall" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="60%" stop-color="#162032"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="chamberFloor" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#334155"/>
      <stop offset="55%" stop-color="#283548"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <linearGradient id="rearPassageGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090e1a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <linearGradient id="bulkheadFace" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4a79a5"/>
      <stop offset="55%" stop-color="#335d85"/>
      <stop offset="100%" stop-color="#21405e"/>
    </linearGradient>

    <!-- Exposed Impeller Hub, Shaft & Motor Gradients -->
    <radialGradient id="hubPlateGrad" cx="40%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#64748b"/>
      <stop offset="65%" stop-color="#3b4d63"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </radialGradient>
    <linearGradient id="shaftGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="45%" stop-color="#cbd5e1"/>
      <stop offset="100%" stop-color="#475569"/>
    </linearGradient>
    <linearGradient id="motorBody" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6b9cc9"/>
      <stop offset="35%" stop-color="#45739e"/>
      <stop offset="75%" stop-color="#2c5175"/>
      <stop offset="100%" stop-color="#1a344d"/>
    </linearGradient>

    <!-- Airflow Gradient -->
    <linearGradient id="airFlowGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0.35"/>
      <stop offset="55%" stop-color="#38bdf8" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#0ea5e9" stop-opacity="0.95"/>
    </linearGradient>

$defsExtra
  </defs>

  <!-- Soft Isometric Ground Shadow -->
  <polygon points="$(PolyPts $shPoly)" fill="#0f172a" opacity="0.14" filter="url(#softShadow)"/>

  <!-- Rear Intake Airflow Entering Back-Left Duct -->
$(RearAirflowSvg)

  <!-- Rear Intake Duct Section -->
  <g id="rear-duct">
$(DuctFlangeSvg $DUCT_X_REAR 7.0 8.0 $false)
$(DuctSectionSvg ($DUCT_X_REAR + 3.5) ($CHAM_X0 - 3.5))
$(DuctFlangeSvg $CHAM_X0 7.0 8.0 $false)
  </g>

  <!-- AHU Plenum Chamber Interior + Inlet Partition Bulkhead & Venturi Cone -->
$(ChamberInteriorSvg)

  <!-- Exposed Unhoused 3D Spinning Squirrel Cage Plenum Fan Wheel (Clockwise, Shaft Along +X) -->
$(ExposedSquirrelCageSvg)

  <!-- Coaxial Spinning Drive Shaft + Downstream TEFC Drive Motor on Steel Pedestal -->
$(DriveShaftAndMotorSvg)

  <!-- Internal Plenum Radial-to-Axial Airflow Action -->
$(PlenumAirflowSvg)

  <!-- Foreground L-Shaped Galvanized Duct Cutaway Shell -->
$(ChamberCutawayShellSvg)

  <!-- Front Discharge Duct Section & Open Flanged End -->
  <g id="front-duct">
$(DuctFlangeSvg $CHAM_X1 7.0 8.0 $false)
$(DuctSectionSvg ($CHAM_X1 + 3.5) ($DUCT_X_FRONT - 3.5))
$(DuctFlangeSvg $DUCT_X_FRONT 7.0 8.0 $true)
  </g>

  <!-- Balancing Damper Handle on Front Duct -->
$(DamperHandleSvg)

  <!-- Front Discharge Airflow Exiting Open Duct End -->
$(FrontAirflowSvg)
</svg>
"@

$outDir = Split-Path -Parent $PSScriptRoot
$outPath = Join-Path $outDir "supply-fan.svg"
[System.IO.File]::WriteAllText($outPath, $svg, [System.Text.UTF8Encoding]::new($false))
Write-Host "Wrote $($svg.Length) chars to $outPath"
