$ErrorActionPreference='Stop'
$root='D:\IOT\presentation'
$work=Join-Path $root '.working'
$renderDir=Join-Path $work 'rendered'
New-Item -ItemType Directory -Path $renderDir -Force | Out-Null
$model=Get-Content -LiteralPath (Join-Path $root 'deck-model.json') -Raw -Encoding UTF8 | ConvertFrom-Json

function RgbValue([string]$hex) {
    $red=[Convert]::ToInt32($hex.Substring(0,2),16)
    $green=[Convert]::ToInt32($hex.Substring(2,2),16)
    $blue=[Convert]::ToInt32($hex.Substring(4,2),16)
    return $red+256*$green+65536*$blue
}
function P([double]$value) { return [single]($value*0.75) }

$app=$null
$pres=$null
$check=$null
try {
    $app=New-Object -ComObject PowerPoint.Application
    $app.DisplayAlerts=1
    $pres=$app.Presentations.Add(0)
    $pres.PageSetup.SlideWidth=1200
    $pres.PageSetup.SlideHeight=675
    $slideNumber=0
    foreach($item in $model) {
        $slideNumber++
        $slide=$pres.Slides.Add($slideNumber,12)
        $slide.FollowMasterBackground=0
        $slide.Background.Fill.Solid()
        $slide.Background.Fill.ForeColor.RGB=RgbValue '101B2E'
        foreach($sh in $item.shapes) {
            if($sh.kind -eq 'rect') {
                $shapeType=if($sh.radius -gt 0){5}else{1}
                $shape=$slide.Shapes.AddShape($shapeType,(P $sh.x),(P $sh.y),(P $sh.w),(P $sh.h))
                $shape.Fill.Solid()
                $shape.Fill.ForeColor.RGB=RgbValue $sh.fill
                if($sh.line) {
                    $shape.Line.Visible=-1
                    $shape.Line.ForeColor.RGB=RgbValue $sh.line
                    $shape.Line.Weight=0.75
                } else { $shape.Line.Visible=0 }
                if($shapeType -eq 5) { $shape.Adjustments.Item(1)=0.08 }
            } elseif($sh.kind -eq 'line') {
                $shape=$slide.Shapes.AddLine((P $sh.x),(P $sh.y),(P $sh.x2),(P $sh.y2))
                $shape.Line.ForeColor.RGB=RgbValue $sh.color
                $shape.Line.Weight=P $sh.width
                $shape.Line.BeginArrowheadStyle=1
                $shape.Line.EndArrowheadStyle=if($sh.arrow){2}else{1}
            } elseif($sh.kind -eq 'text') {
                $shape=$slide.Shapes.AddTextbox(1,(P $sh.x),(P $sh.y),(P $sh.w),(P $sh.h))
                $shape.TextFrame.MarginLeft=0
                $shape.TextFrame.MarginRight=0
                $shape.TextFrame.MarginTop=0
                $shape.TextFrame.MarginBottom=0
                $shape.TextFrame.WordWrap=0
                $shape.TextFrame.AutoSize=0
                $shape.TextFrame.VerticalAnchor=1
                $range=$shape.TextFrame.TextRange
                $range.Text=($sh.lines -join "`r")
                $range.Font.Name='Arial'
                $range.Font.Size=P $sh.size
                $range.Font.Bold=if($sh.bold){-1}else{0}
                $range.Font.Color.RGB=RgbValue $sh.color
                $range.LanguageID=1066
                $range.ParagraphFormat.Alignment=switch($sh.align){'center'{2};'right'{3};default{1}}
                $range.ParagraphFormat.SpaceBefore=0
                $range.ParagraphFormat.SpaceAfter=0
                $range.ParagraphFormat.LineRuleWithin=-1
                $range.ParagraphFormat.SpaceWithin=1.2
                # WordWrap changes can shrink an empty textbox in PowerPoint.
                # Restore explicit geometry after applying all text formatting.
                $shape.TextFrame2.AutoSize=0
                $shape.TextFrame2.WordWrap=0
                $shape.Left=P $sh.x
                $shape.Top=P $sh.y
                $shape.Width=P $sh.w
                $shape.Height=P $sh.h
                if([Math]::Abs($shape.Width-(P $sh.w)) -gt 0.1) { throw 'Textbox width changed unexpectedly' }
            }
        }
        $notesBody=$null
        foreach($notesShape in $slide.NotesPage.Shapes) {
            if($notesShape.Type -eq 14 -and $notesShape.PlaceholderFormat.Type -eq 2) {
                $notesBody=$notesShape
                break
            }
        }
        if(-not $notesBody) { throw "No speaker notes placeholder on slide $slideNumber" }
        $notesBody.TextFrame.TextRange.Text=('THOI LUONG: '+$item.seconds+" giay`r"+$item.notes)
        $notesBody.TextFrame.TextRange.Font.Name='Arial'
        $notesBody.TextFrame.TextRange.Font.Size=12
    }
    $native=Join-Path $work 'Bao_cao_IoT_native.pptx'
    $pdf=Join-Path $work 'Bao_cao_IoT_native.pdf'
    $pres.SaveAs($native,24)
    $pres.SaveAs($pdf,32)
    for($i=1;$i -le $pres.Slides.Count;$i++) {
        $pres.Slides.Item($i).Export((Join-Path $renderDir ('slide-{0:D2}.png' -f $i)),'PNG',1600,900)
    }
    $pres.Close()
    $pres=$null
    # Reopen the native file to verify PowerPoint accepts the saved result.
    $check=$app.Presentations.Open($native,-1,0,0)
    if($check.Slides.Count -ne 8) { throw 'Unexpected number of slides after reopen' }
    $notesCount=0
    for($i=1;$i -le $check.Slides.Count;$i++) {
        foreach($shape in $check.Slides.Item($i).Shapes) {
            if($shape.HasTextFrame -and $shape.TextFrame.HasText) {
                $value=$shape.TextFrame.TextRange.Text
                if($value -match 'BẰNG CHỨNG HOẠT ĐỘNG|KỊCH BẢN TRÌNH DIỄN|ADC1') { throw "Removed content found on slide $i" }
            }
        }
        foreach($shape in $check.Slides.Item($i).NotesPage.Shapes) {
            if($shape.Type -eq 14 -and $shape.PlaceholderFormat.Type -eq 2 -and $shape.TextFrame.HasText) { $notesCount++ }
        }
    }
    if($notesCount -ne 8) { throw 'Speaker notes verification failed' }
    $check.Close()
    $check=$null
    $pptxTarget=Join-Path $root 'Bao_cao_IoT_ESP32_MQ3_Blynk_10_phut.pptx'
    $pdfTarget=Join-Path $root 'Bao_cao_IoT_ESP32_MQ3_Blynk_10_phut.pdf'
    $backup=Join-Path $work 'original-before-update.pptx'
    if((Test-Path -LiteralPath $pptxTarget) -and -not (Test-Path -LiteralPath $backup)) {
        Copy-Item -LiteralPath $pptxTarget -Destination $backup
    }
    Copy-Item -LiteralPath $native -Destination $pptxTarget -Force
    Copy-Item -LiteralPath $pdf -Destination $pdfTarget -Force
    [PSCustomObject]@{Slides=8;SpeakerNotes=$notesCount;PowerPointVersion=$app.Version;ReopenVerified=$true;Pptx=$pptxTarget;Pdf=$pdfTarget} | ConvertTo-Json -Compress
} finally {
    if($check) { try {$check.Close()}catch{} }
    if($pres) { try {$pres.Close()}catch{} }
    if($app) {
        if($app.Presentations.Count -eq 0) { $app.Quit() }
        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
    }
}
