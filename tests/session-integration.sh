#!/bin/bash
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
src="$dir/../studio/desk"
root="$(mktemp -d "${TMPDIR:-/tmp}/doom-session-check.XXXXXXXX")"
trap 'rm -R "$root"' EXIT
mkdir -p "$root/Actions.app/Contents/MacOS" "$root/Actions.app/Contents/Helpers" "$root/Fixture.app/Contents/MacOS"
flags=(-O -D DOOM_SESSION_FIXTURE -module-cache-path "${SWIFT_MODULE_CACHE:-$root/modules}" -framework AppKit)
for kind in Fixture Actions; do
    if [[ "$kind" == Fixture ]]; then id=client; else id=actions; fi
    file="$root/$kind.app/Contents/Info.plist"
    cp -X "$src/Info.plist" "$file"
    /usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier studio.doomcinematic.testing.$id" "$file"
    /usr/libexec/PlistBuddy -c "Set :CFBundleExecutable DoomTest$kind" "$file"
    /usr/libexec/PlistBuddy -c "Set :CFBundleName Test$kind" "$file"
    /usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName Test$kind" "$file"
done
cat > "$root/test-client.swift" <<'SWIFT'
import AppKit
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
app.run()
SWIFT
swiftc "${flags[@]}" "$root/test-client.swift" -o "$root/Fixture.app/Contents/MacOS/DoomTestFixture"
swiftc "${flags[@]}" "$src/ClientFollower.swift" "$src/SessionGate.swift" "$src/WorkspacePresence.swift" -o "$root/Actions.app/Contents/Helpers/DoomSessionTest"
swiftc "${flags[@]}" -framework ServiceManagement "$src/main.swift" "$src/SceneDriver.swift" "$src/ClickSequence.swift" "$src/MagicRipple.swift" "$src/RuneArt.swift" "$src/PetTarget.swift" "$src/PetGestures.swift" "$src/WorkspacePresence.swift" "$src/FollowService.swift" -o "$root/Actions.app/Contents/MacOS/DoomTestActions"
swiftc "${flags[@]}" "$dir/SessionDriver.swift" "$src/WorkspacePresence.swift" -o "$root/check-session"
codesign --force --timestamp=none --sign - "$root/Fixture.app"
codesign --force --timestamp=none --sign - "$root/Actions.app/Contents/Helpers/DoomSessionTest"
codesign --force --timestamp=none --sign - "$root/Actions.app"
"$root/check-session" "$root" "${1:-4}"
