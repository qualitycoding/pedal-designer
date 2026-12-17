# Prints the OpenGL version, renderer and vendor that a plain window gets on this machine, as GitHub notices (D-018).
# Windows only: it creates a window, picks a pixel format, makes a context current and asks opengl32 for its strings.
$ErrorActionPreference = 'Stop'
try {
# With PD_MESA_DIR set (the software OpenGL step), load Mesa's opengl32.dll from there first: a later import of
# "opengl32.dll" then reuses it, as pluginval does from its own folder.
if ($env:PD_MESA_DIR) {
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class PdLoad {
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
  public static extern IntPtr LoadLibraryEx(string path, IntPtr file, uint flags);
}
"@
  $mesa = [PdLoad]::LoadLibraryEx((Join-Path $env:PD_MESA_DIR 'opengl32.dll'), [IntPtr]::Zero, 8)
  if ($mesa -eq [IntPtr]::Zero) { throw "LoadLibraryEx of Mesa opengl32.dll failed: $([Runtime.InteropServices.Marshal]::GetLastWin32Error())" }
}
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class PdGl {
  [StructLayout(LayoutKind.Sequential)]
  public struct PFD {
    public ushort nSize, nVersion; public uint dwFlags;
    public byte iPixelType, cColorBits, cRedBits, cRedShift, cGreenBits, cGreenShift, cBlueBits, cBlueShift, cAlphaBits, cAlphaShift;
    public byte cAccumBits, cAccumRedBits, cAccumGreenBits, cAccumBlueBits, cAccumAlphaBits;
    public byte cDepthBits, cStencilBits, cAuxBuffers, iLayerType, bReserved;
    public uint dwLayerMask, dwVisibleMask, dwDamageMask;
  }
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr CreateWindowEx(int ex, string cls, string name, int style, int x, int y, int w, int h, IntPtr parent, IntPtr menu, IntPtr inst, IntPtr param);
  [DllImport("user32.dll")] public static extern IntPtr GetDC(IntPtr hwnd);
  [DllImport("gdi32.dll")] public static extern int ChoosePixelFormat(IntPtr dc, ref PFD pfd);
  [DllImport("gdi32.dll")] public static extern bool SetPixelFormat(IntPtr dc, int format, ref PFD pfd);
  [DllImport("opengl32.dll")] public static extern IntPtr wglCreateContext(IntPtr dc);
  [DllImport("opengl32.dll")] public static extern bool wglMakeCurrent(IntPtr dc, IntPtr rc);
  [DllImport("opengl32.dll")] public static extern IntPtr glGetString(uint name);
  public static string Get(uint name) { return Marshal.PtrToStringAnsi(glGetString(name)); }
}
"@
$window = [PdGl]::CreateWindowEx(0, 'STATIC', 'pd-gl', 0, 0, 0, 16, 16, [IntPtr]::Zero, [IntPtr]::Zero, [IntPtr]::Zero, [IntPtr]::Zero)
if ($window -eq [IntPtr]::Zero) { throw 'CreateWindowEx failed' }
$dc = [PdGl]::GetDC($window)
$pfd = New-Object PdGl+PFD
$pfd.nSize = 40; $pfd.nVersion = 1; $pfd.dwFlags = 0x25; $pfd.iPixelType = 0; $pfd.cColorBits = 32; $pfd.cDepthBits = 24
$format = [PdGl]::ChoosePixelFormat($dc, [ref]$pfd)
if ($format -eq 0) { throw 'ChoosePixelFormat failed' }
if (-not [PdGl]::SetPixelFormat($dc, $format, [ref]$pfd)) { throw 'SetPixelFormat failed' }
$rc = [PdGl]::wglCreateContext($dc)
if ($rc -eq [IntPtr]::Zero) { throw 'wglCreateContext failed' }
if (-not [PdGl]::wglMakeCurrent($dc, $rc)) { throw 'wglMakeCurrent failed' }
$text = "version=$([PdGl]::Get(0x1F02)) renderer=$([PdGl]::Get(0x1F01)) vendor=$([PdGl]::Get(0x1F00))"
Write-Output $text
Write-Output "::notice title=opengl::$text"
} catch {
  $message = ($_ | Out-String) -replace "`r", '' -replace "`n", ' // '
  Write-Output "::error title=opengl::$message"
  exit 1
}
