# Uji exe asli dengan mouse + keyboard Windows sungguhan: klik Mulai, jalan, jeda, klik Keluar. Mengambil alih mouse sekitar 10 detik.
param($Exe = "$PSScriptRoot\..\Build\FindingNeko\FindingNeko.exe", $Foto = "$PSScriptRoot\..\Logs")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class W { public struct R { public int L,T,Rt,B; }
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
[DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
[DllImport("user32.dll")] public static extern void mouse_event(uint f,int x,int y,uint d,UIntPtr e);
[DllImport("user32.dll")] public static extern void keybd_event(byte v,byte s,uint f,UIntPtr e); }
"@
[void][W]::SetProcessDPIAware()
$p = Start-Process $Exe -PassThru; Start-Sleep 14; $p.Refresh(); $h = $p.MainWindowHandle; [void][W]::SetForegroundWindow($h); Start-Sleep 1
$r = New-Object W+R; [void][W]::GetWindowRect($h, [ref]$r); $w = $r.Rt - $r.L; $t = $r.B - $r.T; "jendela ${w}x${t} judul '$($p.MainWindowTitle)'"
function Test-Depan { if ([W]::GetForegroundWindow() -ne $h) { "GAGAL: game tidak di depan, berhenti tanpa mengklik"; if (!$p.HasExited) { $p.Kill() }; exit 4 } }
function Send-Klik($dy) { Test-Depan; [void][W]::SetCursorPos($r.L + $w / 2, $r.T + $t / 2 + $dy * $t / 1080); Start-Sleep -Milliseconds 400; Test-Depan; [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 120; [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero); Start-Sleep 1 }
function Send-Tombol($v, $s, $ms) { Test-Depan; [W]::keybd_event($v,$s,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds $ms; [W]::keybd_event($v,$s,2,[UIntPtr]::Zero); Start-Sleep -Milliseconds 500 }
function Save-Layar($n) { Test-Depan; $b = New-Object Drawing.Bitmap $w,$t; $g = [Drawing.Graphics]::FromImage($b); $g.CopyFromScreen($r.L,$r.T,0,0,$b.Size); $k = New-Object Drawing.Bitmap $b,960,([int](960*$t/$w)); $k.Save("$Foto\exe_$n.jpg",[Drawing.Imaging.ImageFormat]::Jpeg) }
Save-Layar 1_menu; Send-Klik 80; Save-Layar 2_mulai; Send-Tombol 0x57 0x11 1500; Save-Layar 3_jalan; Send-Tombol 0x1B 0x01 120; Save-Layar 4_jeda; Send-Klik 140
if ($p.WaitForExit(5000)) { "LULUS: klik Mulai, jeda, dan klik Keluar bekerja" } else { "GAGAL: game tidak tertutup lewat tombol Keluar"; $p.Kill(); exit 4 }
