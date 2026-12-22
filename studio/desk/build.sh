#!/bin/bash
set -euo pipefail

if [[ $# != 2 || "$1" != /* || "$2" != /*.app ]]; then
    printf 'Usage: bash build.sh /absolute/assets /absolute/DoomActions.app\n' >&2
    exit 2
fi

desk_source="$(cd "$(dirname "$0")" && pwd)"
assets_dir="$1"
output_app="$2"
output_dir="$(dirname "$output_app")"

if [[ -e "$output_app" || -L "$output_app" ]]; then
    printf 'Output already exists: %s\n' "$output_app" >&2
    exit 2
fi

mkdir -p "$output_dir"
build_dir="$(mktemp -d "$output_dir/.doom-build.XXXXXX")"
trap 'rm -R "$build_dir"' EXIT
bundle="$build_dir/DoomActions.app"
mkdir -p "$bundle/Contents/Helpers" "$bundle/Contents/Library/LaunchAgents" "$bundle/Contents/MacOS" "$bundle/Contents/Resources" "$build_dir/swift-cache"
cp -X "$desk_source/Info.plist" "$bundle/Contents/Info.plist"
agent_plist="studio.doomcinematic.follow.plist"
cp -X "$desk_source/$agent_plist" "$bundle/Contents/Library/LaunchAgents/$agent_plist"
cp -X "$desk_source/Spells.bin" "$bundle/Contents/Resources/Spells.bin"
for source in SceneDriver ClickSequence main PetTarget PetGestures MagicRipple RuneArt WorkspacePresence FollowService SessionGate ClientFollower; do
    cp -X "$desk_source/$source.swift" "$build_dir/$source.swift"
done
if [[ -f "$assets_dir/Doom.icns" ]]; then
    cp -X "$assets_dir/Doom.icns" "$bundle/Contents/Resources/Doom.icns"
    /usr/libexec/PlistBuddy -c 'Add :CFBundleIconFile string Doom.icns' "$bundle/Contents/Info.plist"
fi

plutil -lint "$bundle/Contents/Info.plist" "$bundle/Contents/Library/LaunchAgents/$agent_plist"
swift_options=(-O -target "$(uname -m)-apple-macos13.0" -module-cache-path "${SWIFT_MODULE_CACHE:-$build_dir/swift-cache}" -framework AppKit)
swiftc "${swift_options[@]}" "$build_dir/ClientFollower.swift" "$build_dir/SessionGate.swift" "$build_dir/WorkspacePresence.swift" \
    -o "$bundle/Contents/Helpers/DoomSession"
swiftc "${swift_options[@]}" -framework ServiceManagement "$build_dir/SceneDriver.swift" "$build_dir/MagicRipple.swift" "$build_dir/RuneArt.swift" "$build_dir/PetTarget.swift" "$build_dir/PetGestures.swift" \
    "$build_dir/main.swift" "$build_dir/ClickSequence.swift" "$build_dir/WorkspacePresence.swift" "$build_dir/FollowService.swift" \
    -o "$bundle/Contents/MacOS/DoomActions"
codesign --sign - --force --timestamp=none --identifier studio.doomcinematic.follow "$bundle/Contents/Helpers/DoomSession"
# File Provider can add a FinderInfo record when a new .app first appears
# inside a synced folder. codesign rejects that metadata on app bundles.
clear_finder_metadata() {
    local attribute
    for attribute in com.apple.FinderInfo com.apple.ResourceFork; do
        if /usr/bin/xattr "$1" | /usr/bin/grep -Fxq "$attribute"; then
            /usr/bin/xattr -d "$attribute" "$1"
        fi
    done
}
clear_finder_metadata "$bundle"
codesign --sign - --force --timestamp=none "$bundle"
codesign --verify --deep --strict "$bundle"
if [[ -e "$output_app" || -L "$output_app" ]]; then
    printf 'Output appeared during build: %s\n' "$output_app" >&2
    exit 2
fi
mv -n "$bundle" "$output_app"
if [[ -d "$bundle" ]]; then
    printf 'Output appeared during build: %s\n' "$output_app" >&2
    exit 2
fi
clear_finder_metadata "$output_app"
codesign --verify --deep --strict "$output_app"
printf 'Built %s\n' "$output_app"
