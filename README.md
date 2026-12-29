Maicer

Speak in plain english. Get the full code. 
Fastest way to turn code logic into complete code in your favourite apps.

Maicer is a local-first desktop voice-to-code assistant for Windows and macOS that turns your speech into code, terminal commands, and clean text.

Simply hold Right Ctrl, speak naturally, and release. Maicer understands the context of your active application, processes your speech, and pastes the result wherever you're working.

Features

- Voice-to-Code: Generate code using natural speech.
- Smart Routing: Automatically detects code editors, terminals, and ordinary applications.
- Voice Refactoring: Select existing code, describe your changes, and let Maicer rewrite it.
- Clean Dictation: Automatically cleans up punctuation, filler words, and formatting.
- Terminal Commands: Generate commands directly through speech.
- Local AI: Whisper and Qwen process your speech and text on your device.
- System Tray / menu bar: Configure hotkeys, microphone, models, indicator, or exit Maicer.
- Streaming: See live transcription and code as it is generated.
- Custom Models: Select a larger local Qwen model or an OpenAI-compatible endpoint.
- Speech Fallback: Supports faster-whisper when the primary C++ backend is unavailable.

How It Works

1. Hold Right Ctrl and start speaking.
2. Release the key to finish recording.
3. Whisper transcribes your speech locally.
4. Qwen2.5-Coder processes your request based on the active application.
5. Maicer pastes the result into your application.

If you have selected text, Maicer can also use your spoken instruction to refactor it.

Installation

Requirements:

- Windows 10/11 or a Mac with Apple silicon or an Intel processor
- Internet connection for installation and initial model downloads.
- Working microphone.
- Approximately 3–4 GB RAM may be needed for model inference, depending on context size and runtime configuration.
- 6-8 GB system RAM is a practical starting recommendation, not a tested minimum.
- GPU not required.

### Windows

Open PowerShell as your normal user and run:

$ErrorActionPreference='Stop'; Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $installer=Join-Path $env:TEMP ('maicer-install-'+[guid]::NewGuid().ToString('N')+'.ps1'); try { Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/AIShivamRajput/Maicer-First-Version/main/install.ps1' -OutFile $installer; & $installer } finally { Remove-Item -LiteralPath $installer -Force -ErrorAction SilentlyContinue }

The installer automatically downloads Maicer, prepares Python and dependencies, creates Desktop and Start Menu shortcuts, and launches the application.

On first launch, Maicer downloads its AI models. This requires an internet connection and may take some time.

### macOS

Build and run the development version from a Mac (Intel or Apple silicon):

```sh
git clone https://github.com/AIShivamRajput/Maicer-First-Version.git
cd Maicer-First-Version
git switch mac-under-development
```

Install the prerequisites. If Xcode Command Line Tools are not already installed, run the first command and approve the macOS installer prompt. `uv` manages the project's Python 3.12 environment.

```sh
xcode-select --install
curl --fail --location --silent --show-error https://astral.sh/uv/install.sh | sh
```

Build the app and its disk image:

```sh
bash scripts/build_macos.sh
```

The build uses Python 3.12, installs the project dependencies, and creates `dist/Maicer.app` plus architecture-specific `.dmg` and `.zip` files under `dist/`. It must be run on macOS. Start the app with:

```sh
open dist/Maicer.app
```

On first use, Maicer downloads its speech and code models, so an internet connection is required. The first time you hold a recording hotkey, allow Microphone access. Maicer also needs Accessibility permission for global hotkeys, selected-text reading, and text insertion; if needed, enable it under System Settings > Privacy & Security > Accessibility and restart the app. Microphone permission can be managed under System Settings > Privacy & Security > Microphone.

**Troubleshooting**

- If Xcode Command Line Tools are missing, run `xcode-select --install`, approve the prompt, then retry the build.
- If the build says `uv` is missing after installation, open a new Terminal window and run `uv --version`; make sure `uv` is on your `PATH` before retrying.
- The optional `pywhispercpp` backend may fail to build; the build script automatically retries without it and uses the `faster-whisper` fallback.
- The app is ad-hoc signed, not notarized. If Gatekeeper blocks it, Control-click `Maicer.app` and choose Open.
- If recording or hotkeys do not work, check the corresponding Microphone or Accessibility permission above.
- Initial model downloads need an internet connection; if they fail, check the connection and restart Maicer.

Windows installs to `%USERPROFILE%\Maicer` (and detects existing models under `%USERPROFILE%\VoxCode` as a fallback). macOS settings and models are stored in `~/Library/Application Support/Maicer`; optional endpoint API keys are stored in the macOS Keychain.

Using Maicer

Push-to-Talk Modes

- Hold Right Ctrl for Plain Dictation.
- Hold Right Alt for Code Mode, which bypasses spoken trigger words.
- Switch Right Ctrl to Smart Routing from the tray menu. Smart Routing chooses code generation based on the active application and spoken trigger words.
- Hotkeys and action shortcuts can be changed in the tray's Settings window.

Maicer uses the active window title and file extension to choose a programming language. Spoken overrides such as "in Python" take precedence. While holding Code Mode, a follow-up instruction can replace Maicer's last inserted block. The configured shortcuts can undo the last paste or re-run the most recent audio.

Voice Refactoring

1. Select the code or text you want to modify.
2. Hold Right Ctrl and describe the changes.
3. Release the key.

Maicer processes your selection and replaces it with the result.

Selection detection is disabled in recognized terminal applications to avoid interrupting running commands.

Plain Dictation Mode

Use the system-tray menu to switch Right Ctrl between Smart Routing and Plain Dictation, or open Settings to configure hotkeys, microphone, Whisper size, Qwen tier, and indicator style.

Plain Dictation bypasses Qwen for ordinary speech and uses the raw Whisper transcription. Selected-text refactoring still uses Qwen.

Privacy

By default, your speech stays on your device.

- Whisper handles speech recognition locally.
- Qwen handles code generation and text processing locally unless an OpenAI-compatible endpoint is configured.
- The optional endpoint receives prompts and transcripts needed for inference. Its API key is stored using Windows DPAPI or the macOS Keychain.
- Audio is not stored as a recording library.
- Internet access is needed for installation, dependencies, and model downloads.

Models are stored locally in:

Windows: `%LOCALAPPDATA%\Maicer\models`

macOS: ~/Library/Application Support/Maicer/models

Limitations

- English speech recognition only (selectable tiny.en, base.en, or small.en models).
- Push-to-talk keys and microphone input are configurable in Settings.
- No GPU support is required or configured.
- Generated code and commands may contain errors; always review them.
- Terminal commands are pasted, never executed automatically.
- Rich and non-text clipboard formats are not guaranteed to be preserved.

Project status: Windows and macOS packaging are provided. Complete end-to-end testing on both operating systems and application integrations still need validation.

Contributing & Bug Reports

Found a bug or want to help test Maicer?

"Report an issue on GitHub" (https://github.com/AIShivamRajput/Maicer-First-Version/issues).

Please include your operating system and version, reproduction steps, and any relevant error messages. Avoid sharing private code or sensitive recordings.

License

The application source is licensed under the "MIT License" (./LICENSE). Whisper and Qwen models have separate licenses and terms.

---

Built to make coding and everyday computer work more natural through voice.