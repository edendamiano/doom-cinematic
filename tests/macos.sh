#!/bin/bash
# Offline checks. Integration is opt-in because it runs disposable AppKit apps.
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
src="$dir/../studio/desk"
root="$(mktemp -d "${TMPDIR:-/tmp}/doom-mac-tests.XXXXXXXX")"
trap 'rm -R "$root"' EXIT
flags=(-O -warnings-as-errors -module-cache-path "${SWIFT_MODULE_CACHE:-$root/modules}" -target "$(uname -m)-apple-macos13.0" -framework AppKit)
for name in ClickSequence PetTarget SessionGate; do
    swiftc "${flags[@]}" "$src/$name.swift" "$dir/${name}Tests.swift" -o "$root/$name"
    "$root/$name"
done
swiftc "${flags[@]}" "$src"/{ClickSequence,PetTarget,MagicRipple,RuneArt,PetGestures}.swift "$dir/PetGesturesTests.swift" -o "$root/gestures"
"$root/gestures"
swiftc "${flags[@]}" "$src"/{PetTarget,MagicRipple,RuneArt}.swift "$dir/ViewportTests.swift" -o "$root/viewports"
"$root/viewports"
swiftc "${flags[@]}" -typecheck "$src"/{ClientFollower,SessionGate,WorkspacePresence}.swift
swiftc "${flags[@]}" -typecheck -framework ServiceManagement "$src"/{main,SceneDriver,ClickSequence,PetTarget,MagicRipple,RuneArt,PetGestures,WorkspacePresence,FollowService}.swift
swiftc "${flags[@]}" "$src"/{PetTarget,MagicRipple,RuneArt,WorkspacePresence,SceneDriver}.swift "$dir/SceneTests.swift" -o "$root/scenes"
"$root/scenes" "$src/Spells.bin"
plutil -lint "$src/Info.plist" "$src/studio.doomcinematic.follow.plist"
echo "PASS · both native executables typechecked"
if [[ "${1:-}" == "--integration" ]]; then
    SWIFT_MODULE_CACHE="${SWIFT_MODULE_CACHE:-$root/modules}" bash "$dir/session-integration.sh" "${2:-5}"
fi
if [[ "${1:-}" == "--live" ]]; then
    swiftc "${flags[@]}" "$src/PetTarget.swift" "$dir/LiveSelection.swift" -o "$root/live"
    "$root/live"
fi
