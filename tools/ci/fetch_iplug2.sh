#!/usr/bin/env bash
# Fetch iPlug2 and the VST3 SDK at the pinned commits into the cache, and print IPLUG2_DIR=<dir>.
#
# The SDK is cloned with plain git, not with iPlug2's own download script, because that script deletes the SDK's
# .git folders and so its commit could not be checked (plan/DECISIONS.md D-004). Everything is fetched into a
# temporary folder first and renamed into place, so a half-finished fetch is never taken for a complete one. This
# script takes no lock: CI runs it once per job (pd's own fetch locks; D-008 Cache).
#
# Environment: PD_CACHE_DIR (default $HOME/.cache/pedal-designer); GITHUB_ENV, when set, receives IPLUG2_DIR.
set -euo pipefail

IPLUG2_URL=https://github.com/iPlug2/iPlug2
IPLUG2_COMMIT=533d99def597952eb046becd70c86adc34090ff2
VST3_URL=https://github.com/steinbergmedia/vst3sdk
VST3_TAG=v3.8.1_build_84
VST3_COMMIT=3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96

cache="${PD_CACHE_DIR:-$HOME/.cache/pedal-designer}"
dir="$cache/iPlug2-${IPLUG2_COMMIT:0:7}"

note() {
  if [ -n "${GITHUB_ACTIONS:-}" ]; then
    local text="${2//$'\n'/%0A}"
    echo "::notice title=$1::$text"
  fi
}

# What a complete copy has: iPlug2 at its commit, and the SDK files that iPlug2's CMake looks for (VST3.cmake).
verify() {
  local d="$1"
  test "$(git -C "$d" rev-parse HEAD)" = "$IPLUG2_COMMIT" || { echo "fetch_iplug2: $d is not at $IPLUG2_COMMIT" >&2; return 1; }
  local sdk="$d/Dependencies/IPlug/VST3_SDK"
  for f in base/source/fobject.h pluginterfaces/vst/ivstaudioprocessor.h public.sdk/source/vst/vstsinglecomponenteffect.h \
           public.sdk/source/main/pluginfactory.cpp cmake; do
    test -e "$sdk/$f" || { echo "fetch_iplug2: the VST3 SDK in $d lacks $f" >&2; return 1; }
  done
  test "$(git -C "$sdk" rev-parse HEAD)" = "$VST3_COMMIT" || { echo "fetch_iplug2: the VST3 SDK in $d is not at $VST3_COMMIT" >&2; return 1; }
}

if [ -d "$dir" ]; then
  verify "$dir" || { echo "fetch_iplug2: $dir is incomplete; delete it and run again" >&2; exit 1; }
else
  mkdir -p "$cache"
  tmp="$(mktemp -d "$cache/iPlug2-fetch.XXXXXX")"
  trap 'rm -rf "$tmp"' EXIT
  git -c core.longpaths=true clone --quiet "$IPLUG2_URL" "$tmp/iPlug2"
  git -C "$tmp/iPlug2" checkout --quiet "$IPLUG2_COMMIT"
  sdk_tmp="$tmp/iPlug2/Dependencies/IPlug/VST3_SDK.tmp"
  git -c core.longpaths=true clone --quiet --branch "$VST3_TAG" "$VST3_URL" "$sdk_tmp"
  if ! test "$(git -C "$sdk_tmp" rev-parse HEAD)" = "$VST3_COMMIT"; then
    echo "fetch_iplug2: the VST3 SDK tag $VST3_TAG is at $(git -C "$sdk_tmp" rev-parse HEAD), not $VST3_COMMIT" >&2
    exit 1
  fi
  git -C "$sdk_tmp" -c core.longpaths=true submodule update --quiet --init base pluginterfaces public.sdk cmake
  status="$(git -C "$sdk_tmp" submodule status)"
  echo "VST3 SDK submodules:"
  echo "$status"
  note vst3-sdk-submodules "$status"
  # iPlug2 keeps a placeholder README in VST3_SDK; the verified folder takes its place.
  rm -rf "$tmp/iPlug2/Dependencies/IPlug/VST3_SDK"
  mv "$sdk_tmp" "$tmp/iPlug2/Dependencies/IPlug/VST3_SDK"
  verify "$tmp/iPlug2"
  mv "$tmp/iPlug2" "$dir"
  trap - EXIT
  rm -rf "$tmp"
fi

out="$dir"
if [ "${OS:-}" = "Windows_NT" ] && command -v cygpath >/dev/null 2>&1; then
  out="$(cygpath -m "$dir")"
fi
echo "IPLUG2_DIR=$out"
if [ -n "${GITHUB_ENV:-}" ]; then
  echo "IPLUG2_DIR=$out" >> "$GITHUB_ENV"
fi
