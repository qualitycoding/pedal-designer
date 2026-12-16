#!/usr/bin/env bash
# Put the Visual Studio C++ environment into the GitHub Actions environment (plan/PLAN.md S-009 action 4a).
# cl.exe needs the variables vcvars64.bat sets (knowledge item K-20261009T092107Z). PATH itself is never overwritten: only
# the entries that belong to Visual Studio or the Windows Kits are added to $GITHUB_PATH. Windows only.
set -euo pipefail

vswhere="/c/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe"
[ -x "$vswhere" ] || { echo "msvc_env: vswhere.exe not found at $vswhere" >&2; exit 1; }
install=$("$vswhere" -latest -property installationPath | tr -d '\r')
[ -n "$install" ] || { echo "msvc_env: vswhere found no Visual Studio" >&2; exit 1; }
vcvars="$install\\VC\\Auxiliary\\Build\\vcvars64.bat"

dump=$(cmd //c "call \"$vcvars\" >nul && set" | tr -d '\r')
[ -n "$dump" ] || { echo "msvc_env: vcvars64.bat produced no environment" >&2; exit 1; }

for name in INCLUDE LIB LIBPATH; do
  value=$(printf '%s\n' "$dump" | grep -i "^$name=" | head -n1 | cut -d= -f2-)
  [ -n "$value" ] || { echo "msvc_env: vcvars64.bat did not set $name" >&2; exit 1; }
  echo "$name=$value" >> "$GITHUB_ENV"
done

path=$(printf '%s\n' "$dump" | grep -i '^PATH=' | head -n1 | cut -d= -f2-)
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
[ "$added" -gt 0 ] || { echo "msvc_env: no Visual Studio or Windows Kits entry in the PATH vcvars64.bat set" >&2; exit 1; }
echo "msvc_env: $install, $added PATH entries added"
