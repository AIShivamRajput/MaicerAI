<div align="center">

# 🎙️ Maicer

### Speak your code. Get it in your editor.

**A local-first voice-to-code assistant for Windows.**
Hold a key, describe what you want, release. Maicer writes it into the app you're already using.

[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](#-installation)
[![License](https://img.shields.io/badge/license-MIT-2ea44f?style=for-the-badge)](LICENSE)
[![Local](https://img.shields.io/badge/runs-100%25%20local-8A2BE2?style=for-the-badge)](#-privacy)
[![Status](https://img.shields.io/badge/status-early%20release-orange?style=for-the-badge)](#-project-status)

[**Quick Start**](#-quick-start) · [**Features**](#-features) · [**Privacy**](#-privacy) · [**Install**](#-installation) · [**Contribute**](#-contributing)

<br>

<img src="docs/demo.gif" alt="Maicer demo: holding Right Ctrl, speaking a request, and code appearing in the editor" width="800">

</div>

---

## ✨ Why Maicer?

| | |
|---|---|
| 🔒 **Local by default** | Speech recognition and code generation run on your PC. No cloud, no API keys. |
| 🧠 **Context-aware** | Detects code editors, terminals, and regular apps and responds accordingly. |
| ✏️ **Voice refactoring** | Select code, say what should change, and Maicer rewrites it in place. |
| 🧹 **Clean dictation** | Removes filler words and fixes punctuation so plain text reads naturally. |
| 🛡️ **Safe by design** | Terminal commands are pasted for you to review. They are never executed automatically. |

---

## 🚀 Quick Start

```mermaid
flowchart LR
    A["🎤 Hold<br/><b>Right Ctrl</b>"] --> B["🗣️ Speak<br/>naturally"]
    B --> C["⏹️ Release<br/>the key"]
    C --> D["📝 Whisper<br/>transcribes locally"]
    D --> E["🤖 Qwen2.5-Coder<br/>generates the result"]
    E --> F["📋 Pasted into<br/>your active app"]

    style A fill:#8A2BE2,color:#fff,stroke:none
    style F fill:#2ea44f,color:#fff,stroke:none
```

1. **Install** Maicer (see [Installation](#-installation)).
2. **Open** any editor, terminal, or text field.
3. **Hold `Right Ctrl`**, say what you want, and **release**.
4. **Review** the result, then keep coding.

> 💡 **Try this:** Open a Python file, hold `Right Ctrl`, and say *"write a function that reads a CSV and returns the rows as dictionaries."*

---

## 🎯 Modes

Maicer has three ways to listen. Switch between them from the system tray.

| Mode | How to use it | What it does |
|---|---|---|
| **Smart Routing** *(default for `Right Ctrl`)* | Hold `Right Ctrl` | Picks code generation or plain text based on the active app and your spoken trigger words. |
| **Code Mode** | Hold `Right Alt` | Always generates code. Spoken trigger words are ignored. |
| **Plain Dictation** | Tray → *Plain Dictation* | Pastes your raw words, no AI processing. Fast and simple. |

**Language detection:** Maicer reads the active window title and file extension to pick a language. Say *"in Python"* or *"in Rust"* to override it.

**Follow-ups:** While holding Code Mode, a follow-up instruction replaces the last inserted block, so you can iterate by voice.

---

## 🪄 Features

<details open>
<summary><b>Voice-to-Code</b></summary>

Describe logic in plain speech and get working code in your editor, in the language your file uses.

</details>

<details open>
<summary><b>Voice Refactoring</b></summary>

1. Select the code you want to change.
2. Hold `Right Ctrl` and describe the change.
3. Release. The selection is replaced with the rewritten version.

Selection detection is turned off in terminals so a running command is never interrupted.

</details>

<details open>
<summary><b>Terminal Commands</b></summary>

Say what you need, such as *"list all files larger than 100 MB"*, and the command is pasted at your prompt. You decide whether to run it.

</details>

<details>
<summary><b>Live Streaming</b></summary>

Watch transcription and generated code appear as they are produced.

</details>

<details>
<summary><b>Undo and Replay</b></summary>

- **Undo** the last paste with a configurable shortcut.
- **Re-run** the most recent audio with a configurable shortcut.

</details>

<details>
<summary><b>Custom Models</b></summary>

- Choose a larger local Qwen model for better output, at the cost of more RAM.
- Or point Maicer at any **OpenAI-compatible endpoint** if you prefer a server you control.

</details>

<details>
<summary><b>System Tray Controls</b></summary>

Switch modes, select your microphone, pick model sizes, change the indicator style, or exit from the tray menu. Hotkeys are configurable in **Settings**.

</details>

---

## 🔒 Privacy

Maicer is built around one rule: **your speech and code stay on your machine unless you choose otherwise.**

| Component | Where it runs | Notes |
|---|---|---|
| 🎙️ **Whisper** (speech) | Local | Handles all speech recognition on-device. |
| 🤖 **Qwen2.5-Coder** (code) | Local | Used unless you configure an OpenAI-compatible endpoint. |
| 🌐 **Optional endpoint** | Your choice | Receives only the prompts and transcripts needed for inference. The API key is stored with **Windows DPAPI**. |
| 🎧 **Audio** | — | Recordings are not saved to a library. |

**Internet is needed only for** installation, dependencies, and first-time model downloads.

Models are stored in `%LOCALAPPDATA%\Maicer\models`.

---

## 📦 Installation

### Requirements

| | Minimum | Recommended |
|---|---|---|
| **OS** | Windows 10 | Windows 11 |
| **RAM** | 6 GB | 8 GB or more |
| **GPU** | Not required | — |
| **Microphone** | Any working mic | — |
| **Disk** | Enough for model downloads | — |
| **Network** | Required for first setup | — |

### Option 1: One-line installer *(recommended)*

Open **PowerShell** as your normal user (not as administrator) and run:

```powershell
$ErrorActionPreference='Stop'; Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $installer=Join-Path $env:TEMP ('maicer-install-'+[guid]::NewGuid().ToString('N')+'.ps1'); try { Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/AIShivamRajput/Maicer-First-Version/main/install.ps1' -OutFile $installer; & $installer } finally { Remove-Item -LiteralPath $installer -Force -ErrorAction SilentlyContinue }
```

The installer will:
- Download Maicer to `%USERPROFILE%\Maicer`
- Set up Python and dependencies
- Create Desktop and Start Menu shortcuts
- Launch the app

On first launch, Maicer downloads its AI models. This can take a while.

<details>
<summary><b>Want to read the script first?</b></summary>

Open [`install.ps1`](https://github.com/AIShivamRajput/Maicer-First-Version/blob/main/install.ps1) in your browser before running anything. It is plain PowerShell.

</details>

### Option 2: Manual install

1. [Download the repository ZIP](https://github.com/AIShivamRajput/Maicer-First-Version/archive/refs/heads/main.zip).
2. Extract it to a folder of your choice.
3. Follow the setup steps in [`docs/manual-install.md`](docs/manual-install.md).

> 🔁 **Upgrading from VoxCode?** Existing installs in `%USERPROFILE%\VoxCode` and their models are detected automatically.

---

## ⚙️ Configuration

Open **Settings** from the tray icon to change:

- Push-to-talk keys (default: `Right Ctrl` for dictation, `Right Alt` for Code Mode)
- Microphone
- Whisper model size: `tiny.en`, `base.en`, or `small.en`
- Qwen model tier
- Indicator style
- Undo and replay shortcuts

---

## ⚠️ Limitations

- **English only** for speech recognition.
- **Generated code can contain errors.** Always review before running or committing it.
- **Terminal commands are never executed automatically.**
- **Rich clipboard formats** (images, styled text) may not be preserved during paste.

---

## 🧭 Project Status

Maicer is an **early release**. The core app and installer are implemented, but full end-to-end testing across Windows versions and third-party apps is still in progress.

**Help us test:** Try it in your editor or terminal and [report what works and what doesn't](https://github.com/AIShivamRajput/Maicer-First-Version/issues). Bug reports with your Windows version and steps to reproduce are the most useful.

### Roadmap

- [ ] Windows end-to-end test matrix (Windows 10 and 11, common editors and terminals)
- [ ] One-click `.exe` installer on the Releases page
- [ ] Improved app-specific integrations
- [ ] Additional speech languages

---

## 🤝 Contributing

Contributions of all sizes are welcome.

1. **Star** the repo to follow progress.
2. **Test** on your setup and open an issue with details.
3. **Fix** something from the [good first issue](https://github.com/AIShivamRajput/Maicer-First-Version/labels/good%20first%20issue) list.
4. **Suggest** a feature in Discussions or an issue.

Please include your Windows version, reproduction steps, and relevant error messages. **Don't share private code or sensitive recordings in issues.**

---

## 📄 License

Maicer's source code is released under the [MIT License](LICENSE).

Whisper and Qwen models are distributed under their own licenses. Check each model's terms before commercial use.

---

<div align="center">

**Built to make coding fun. Shipping everyday.**

If Maicer saves you typing, consider giving it a ⭐

</div>
