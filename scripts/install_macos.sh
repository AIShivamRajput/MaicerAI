#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "This installer must be run on macOS." >&2
    exit 1
fi

case "$(uname -m)" in
    arm64|x86_64)
        ARCH="$(uname -m)"
        ;;
    *)
        echo "Unsupported Mac architecture: $(uname -m)" >&2
        exit 1
        ;;
esac

for command_name in curl tar xcode-select ditto open; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "Required macOS command not found: $command_name" >&2
        exit 1
    fi
done

REPOSITORY="AIShivamRajput/Maicer-First-Version"
MAICER_BRANCH="${MAICER_BRANCH:-main}"
if [[ ! "$MAICER_BRANCH" =~ ^[A-Za-z0-9._/-]+$ || "$MAICER_BRANCH" == *..* ]]; then
    echo "Invalid branch name: $MAICER_BRANCH" >&2
    exit 1
fi
TEMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/maicer-install.XXXXXX")"
SOURCE_ROOT="$TEMP_ROOT/source"
ARCHIVE_PATH="$TEMP_ROOT/maicer-source.tar.gz"

cleanup() {
    rm -rf "$TEMP_ROOT"
}
trap cleanup EXIT

if ! xcode-select -p >/dev/null 2>&1; then
    echo "Maicer needs the Xcode Command Line Tools to build its local AI dependencies."
    echo "Requesting the macOS tools installer; approve its prompt to continue."
    if ! xcode-select --install; then
        echo "Could not start the Xcode Command Line Tools installer. Run 'xcode-select --install' and retry." >&2
        exit 1
    fi
    attempts=0
    until xcode-select -p >/dev/null 2>&1; do
        if (( attempts >= 540 )); then
            echo "Xcode Command Line Tools were not installed. Run 'xcode-select --install' and retry." >&2
            exit 1
        fi
        sleep 10
        ((attempts += 1))
    done
fi

SCRIPT_PATH="${BASH_SOURCE[0]:-}"
LOCAL_SOURCE_ROOT=""
if [[ -n "$SCRIPT_PATH" && -f "$SCRIPT_PATH" ]]; then
    SCRIPT_DIRECTORY="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
    CHECKOUT_ROOT="$(cd "$SCRIPT_DIRECTORY/.." && pwd)"
    if [[ -f "$CHECKOUT_ROOT/pyproject.toml" &&
        -f "$CHECKOUT_ROOT/main.py" &&
        -f "$CHECKOUT_ROOT/scripts/build_macos.sh" ]]; then
        LOCAL_SOURCE_ROOT="$CHECKOUT_ROOT"
    fi
fi

if [[ -n "$LOCAL_SOURCE_ROOT" ]]; then
    echo "Using Maicer source from $LOCAL_SOURCE_ROOT..."
    SOURCE_ROOT="$LOCAL_SOURCE_ROOT"
else
    ARCHIVE_URL="https://github.com/${REPOSITORY}/archive/refs/heads/${MAICER_BRANCH}.tar.gz"
    mkdir -p "$SOURCE_ROOT"
    echo "Downloading Maicer source from branch ${MAICER_BRANCH}..."
    curl --fail --location --silent --show-error "$ARCHIVE_URL" --output "$ARCHIVE_PATH"
    tar -xzf "$ARCHIVE_PATH" --strip-components=1 -C "$SOURCE_ROOT"
fi

for required_file in pyproject.toml main.py scripts/build_macos.sh; do
    if [[ ! -f "$SOURCE_ROOT/$required_file" ]]; then
        echo "The Maicer source is missing $required_file." >&2
        exit 1
    fi
done

if ! command -v uv >/dev/null 2>&1; then
    echo "Installing uv..."
    mkdir -p "$TEMP_ROOT/uv"
    curl --fail --location --silent --show-error https://astral.sh/uv/install.sh \
        | env UV_INSTALL_DIR="$TEMP_ROOT/uv" sh
    export PATH="$TEMP_ROOT/uv:$PATH"
fi
if ! command -v uv >/dev/null 2>&1; then
    echo "uv was installed but could not be found." >&2
    exit 1
fi

echo "Building Maicer.app for ${ARCH}. This can take several minutes..."
(
    cd "$SOURCE_ROOT"
    bash scripts/build_macos.sh
)

APPLICATIONS_DIRECTORY="$HOME/Applications"
APP_PATH="$APPLICATIONS_DIRECTORY/Maicer.app"
if [[ -L "$APP_PATH" ]]; then
    echo "Refusing to overwrite an application symlink at $APP_PATH." >&2
    exit 1
fi

mkdir -p "$APPLICATIONS_DIRECTORY"
echo "Installing Maicer to $APP_PATH..."
ditto --rsrc --extattr "$SOURCE_ROOT/dist/Maicer.app" "$APP_PATH"

echo "Maicer is installed. Starting the app..."
if ! open "$APP_PATH"; then
    echo "Maicer was installed, but macOS could not open it automatically." >&2
    echo "Open $APP_PATH manually. If blocked by Gatekeeper, Control-click Maicer.app and choose Open." >&2
fi
