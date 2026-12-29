#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "The macOS app and DMG must be built on a macOS runner." >&2
    exit 1
fi
if ! command -v uv >/dev/null 2>&1; then
    echo "Install uv before building Maicer for macOS." >&2
    exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
ARCH="$(uname -m)"
export CMAKE_ARGS="${CMAKE_ARGS:--DGGML_METAL=on}"

echo "Installing Maicer and macOS build dependencies..."
if ! uv sync --python 3.12 --extra cpp --extra build; then
    echo "The optional whisper.cpp backend failed to build; using faster-whisper." >&2
    uv sync --python 3.12 --extra build
fi

echo "Building Maicer.app..."
uv run --extra build pyinstaller \
    --noconfirm \
    --clean \
    --windowed \
    --name Maicer \
    --osx-bundle-identifier com.maicer.ai \
    --collect-all llama_cpp \
    --collect-all faster_whisper \
    --collect-all ctranslate2 \
    --collect-all pystray \
    --collect-all sounddevice \
    --collect-all keyring \
    --hidden-import AppKit \
    --hidden-import ApplicationServices \
    --hidden-import AVFoundation \
    --hidden-import Quartz \
    --hidden-import objc \
    --hidden-import keyring.backends.macOS \
    main.py

APP="$ROOT/dist/Maicer.app"
PLIST="$APP/Contents/Info.plist"
set_plist_value() {
    local key="$1"
    local type="$2"
    local value="$3"
    if /usr/libexec/PlistBuddy -c "Print :$key" "$PLIST" >/dev/null 2>&1; then
        /usr/libexec/PlistBuddy -c "Set :$key $value" "$PLIST"
    elif [[ "$type" == "string" ]]; then
        /usr/libexec/PlistBuddy -c "Add :$key $type \"$value\"" "$PLIST"
    else
        /usr/libexec/PlistBuddy -c "Add :$key $type $value" "$PLIST"
    fi
}
set_plist_value NSMicrophoneUsageDescription string \
    "Maicer uses the microphone only while you hold a recording hotkey."
set_plist_value LSUIElement bool true

# An ad-hoc signature lets macOS associate privacy permissions with this app bundle.
codesign --force --deep --sign - "$APP"

DMG_ROOT="$ROOT/build/macos-dmg-root"
DMG_PATH="$ROOT/dist/Maicer-macos-${ARCH}.dmg"
ZIP_PATH="$ROOT/dist/Maicer-macos-${ARCH}.zip"
mkdir -p "$DMG_ROOT" "$ROOT/dist"
rm -rf "$DMG_ROOT/Maicer.app" "$DMG_ROOT/Applications"
cp -R "$APP" "$DMG_ROOT/Maicer.app"
ln -s /Applications "$DMG_ROOT/Applications"
rm -f "$DMG_PATH"
hdiutil create \
    -volname Maicer \
    -srcfolder "$DMG_ROOT" \
    -ov \
    -format UDZO \
    "$DMG_PATH"
rm -f "$ZIP_PATH"
ditto -c -k --sequesterRsrc --keepParent "$APP" "$ZIP_PATH"

echo "Created $APP, $ZIP_PATH, and $DMG_PATH"
