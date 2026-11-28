Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class BlynkUnicode {
 [StructLayout(LayoutKind.Sequential)] struct K { public ushort vk,scan; public uint flags,time; public UIntPtr extra; }
 [StructLayout(LayoutKind.Explicit, Size=32)] struct U { [FieldOffset(0)] public K key; }
 [StructLayout(LayoutKind.Sequential)] struct I { public uint type; public U data; }
 [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint count,I[] inputs,int size);
 public static void Type(string text) {
  foreach(char c in text) {
   I[] inputs = new I[2];
   inputs[0].type=1; inputs[0].data.key.scan=c; inputs[0].data.key.flags=4;
   inputs[1].type=1; inputs[1].data.key.scan=c; inputs[1].data.key.flags=6;
   if(SendInput(2, inputs, Marshal.SizeOf(typeof(I)))!=2) throw new Exception("Unicode input failed");
  }
 }
}
'@
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class BlynkMouse { [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint x,uint y,uint d,UIntPtr extra); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern void keybd_event(byte key,byte scan,uint flags,UIntPtr extra); }'

function Send-BlynkKey([byte]$Key) {
    [BlynkMouse]::keybd_event($Key,0,0,[UIntPtr]::Zero)
    [BlynkMouse]::keybd_event($Key,0,2,[UIntPtr]::Zero)
    Start-Sleep -Milliseconds 100
}

function Focus-BlynkWindow {
    $browser = Get-Process chrome | Where-Object { $_.MainWindowTitle -like '*Blynk*' -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if (-not $browser) { throw 'Blynk window not found' }
    [BlynkMouse]::SetForegroundWindow($browser.MainWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 200
    if ([BlynkMouse]::GetForegroundWindow() -ne $browser.MainWindowHandle) { throw 'Blynk is not foreground; input cancelled' }
}

function Click-BlynkControl($Control) {
    Focus-BlynkWindow
    $rect = $Control.Current.BoundingRectangle
    if ($rect.IsEmpty -or $rect.Top -lt 61 -or $rect.Bottom -gt 1080) { throw 'Control is outside visible Blynk page' }
    [BlynkMouse]::SetCursorPos([int]($rect.Left + $rect.Width / 2), [int]($rect.Top + $rect.Height / 2)) | Out-Null
    [BlynkMouse]::mouse_event(2,0,0,0,[UIntPtr]::Zero)
    [BlynkMouse]::mouse_event(4,0,0,0,[UIntPtr]::Zero)
    Start-Sleep -Milliseconds 200
}

function Get-BlynkRoot {
    $browser = Get-Process chrome | Where-Object { $_.MainWindowTitle -like '*Blynk*' -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if (-not $browser) { throw 'Blynk window not found' }
    [System.Windows.Automation.AutomationElement]::FromHandle($browser.MainWindowHandle)
}

function Find-BlynkControl([string]$Name, [string]$Type, $Root = (Get-BlynkRoot)) {
    $all = $Root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    $matches = @(foreach ($item in $all) {
        if ($item.Current.Name -eq $Name -and (!$Type -or $item.Current.ControlType.ProgrammaticName -eq "ControlType.$Type") -and -not $item.Current.IsOffscreen) { $item }
    })
    if ($matches.Count -ne 1) { throw "Expected one visible $Type '$Name'; found $($matches.Count)" }
    $matches[0]
}

function Invoke-BlynkControl($Control) {
    $pattern = $Control.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
    $pattern.Invoke()
}

function Set-BlynkValue($Control, [string]$Value) {
    $pattern = $Control.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern)
    $pattern.SetValue($Value)
}

function Set-BlynkText($Control, [string]$Value) {
    Click-BlynkControl $Control
    Start-Sleep -Milliseconds 150
    $textPattern = $null
    if ($Control.TryGetCurrentPattern([System.Windows.Automation.TextPattern]::Pattern, [ref]$textPattern)) {
        $Control.SetFocus()
        $textPattern.DocumentRange.Select()
    } else {
        [BlynkMouse]::keybd_event(17,0,0,[UIntPtr]::Zero)
        Send-BlynkKey 65
        [BlynkMouse]::keybd_event(17,0,2,[UIntPtr]::Zero)
        Send-BlynkKey 8
    }
    [BlynkUnicode]::Type($Value)
    Start-Sleep -Milliseconds 150
    Send-BlynkKey 9
    Start-Sleep -Milliseconds 150
    $pattern = $null
    if ($Control.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$pattern)) {
        for ($retry=0; $retry -lt 15 -and $pattern.Current.Value -ne $Value; $retry++) { Start-Sleep -Milliseconds 100 }
        if ($pattern.Current.Value -ne $Value) { throw "Input validation failed for '$($Control.Current.Name)'" }
    }
}

function Show-BlynkValues($Root) {
    $all = $Root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($item in $all) {
        if ($item.Current.ControlType.ProgrammaticName -in @('ControlType.Edit', 'ControlType.Spinner', 'ControlType.ComboBox')) {
            $pattern = $null
            if ($item.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$pattern)) {
                [PSCustomObject]@{Name=$item.Current.Name; Value=$pattern.Current.Value}
            }
        }
    }
}

function Select-BlynkPin([string]$Pin, $Modal) {
    Click-BlynkControl (Find-BlynkControl 'General' 'Button' $Modal)
    Start-Sleep -Milliseconds 500
    $combo = Find-BlynkControl 'VIRTUAL PIN' 'ComboBox' $Modal
    $rect = $combo.Current.BoundingRectangle
    $all = $Modal.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    $selected = @($all | Where-Object {$_.Current.Name -eq $Pin -and [Math]::Abs($_.Current.BoundingRectangle.Top - $rect.Top) -lt 5})
    if ($selected.Count -eq 1) { return }
    Click-BlynkControl $combo
    Start-Sleep -Milliseconds 400
    $all = (Get-BlynkRoot).FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    $options = @($all | Where-Object {
        $_.Current.Name -eq $Pin -and $_.Current.ControlType.ProgrammaticName -eq 'ControlType.Text' -and
        $_.Current.BoundingRectangle.Top -gt $rect.Bottom -and $_.Current.BoundingRectangle.Top -lt 915
    })
    if ($options.Count -ne 1) { throw "Pin option $Pin not uniquely available" }
    Click-BlynkControl $options[0]
    $all = $Modal.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    $rect = (Find-BlynkControl 'VIRTUAL PIN' 'ComboBox' $Modal).Current.BoundingRectangle
    $selected = @($all | Where-Object {$_.Current.Name -eq $Pin -and [Math]::Abs($_.Current.BoundingRectangle.Top - $rect.Top) -lt 5})
    if ($selected.Count -ne 1) { throw "Pin selection $Pin was not confirmed" }
}

function Show-BlynkControls($Root = (Get-BlynkRoot)) {
    $all = $Root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    $rows = @(foreach ($item in $all) {
        if (-not $item.Current.IsOffscreen -and $item.Current.Name) {
            [PSCustomObject]@{Type=$item.Current.ControlType.ProgrammaticName;Name=$item.Current.Name;Bounds=$item.Current.BoundingRectangle.ToString();Enabled=$item.Current.IsEnabled}
        }
    })
    $rows | ConvertTo-Json -Compress
}
