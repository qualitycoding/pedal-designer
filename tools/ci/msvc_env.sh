#!/usr/bin/env bash
# Put the Visual Studio C++ environment into the GitHub Actions environment (plan/PLAN.md S-009 action 4a).
# cl.exe needs the variables vcvars64.bat sets (knowledge item K-20261009T092107Z). PATH itself is never overwritten: only
# the entries that belong to Visual Studio or the Windows Kits are added to $GITHUB_PATH. Windows only.
# A failure is reported as an error annotation, which can be read through the check-run API when the job log cannot.
set -euo pipefail

fail() {
  echo "::error title=msvc_env::$1"
  echo "msvc_env: $1" >&2
  exit 1
}
trap 'fail "stopped at line $LINENO (exit $?)"' ERR

vswhere="/c/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe"
[ -e "$vswhere" ] || fail "vswhere.exe not found at $vswhere"
install=$("$vswhere" -latest -property installationPath | tr -d '\r')
[ -n "$install" ] || fail "vswhere found no Visual Studio"
vcvars="$install\\VC\\Auxiliary\\Build\\vcvars64.bat"

# A batch file avoids the quoting of a command line passed through cmd //c.
bat="$(mktemp --suffix=.bat)"
printf '@echo off\r\ncall "%s" >nul\r\nif errorlevel 1 exit /b 1\r\nset\r\n' "$vcvars" > "$bat"
dump=$(cmd //c "$(cygpath -w "$bat")" | tr -d '\r') || fail "running $vcvars failed"
rm -f "$bat"
[ -n "$dump" ] || fail "vcvars64.bat produced no environment ($vcvars)"

for name in INCLUDE LIB LIBPATH; do
  value=$(printf '%s\n' "$dump" | grep -i "^$name=" | head -n1 | cut -d= -f2- || true)
  [ -n "$value" ] || fail "vcvars64.bat did not set $name"
  echo "$name=$value" >> "$GITHUB_ENV"
done

path=$(printf '%s\n' "$dump" | grep -i '^PATH=' | head -n1 | cut -d= -f2- || true)
added=0
IFS=';' read -ra entries <<< "$path"
for entry in "${entries[@]}"; do
  case "$entry" in
    *"Microsoft Visual Studio"*|*"Windows Kits"*)
      echo "$entry" >> "$GITHUB_PATH"
      added=$((added + 1))
      ;;
  esac
done
[ "$added" -gt 0 ] || fail "no Visual Studio or Windows Kits entry in the PATH vcvars64.bat set"
# The compiler's version goes into EXECUTION_LOG.md with each Windows result (PM4-13).
tools=$(printf '%s\n' "$dump" | grep -i '^VCToolsVersion=' | head -n1 | cut -d= -f2- || true)
vsver=$(printf '%s\n' "$dump" | grep -i '^VisualStudioVersion=' | head -n1 | cut -d= -f2- || true)
echo "::notice title=msvc_env::$install, $added PATH entries added, VCToolsVersion=${tools:-unknown}, VisualStudioVersion=${vsver:-unknown}"
