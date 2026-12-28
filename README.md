# SIKA 2.2 — Windows Desktop Assistant

SIKA 2.2 is a native Windows desktop assistant foundation built with Python and PySide6.

## Current foundation

- Floating, draggable, always-on-top status orb.
- Desktop chat window that opens and hides from the orb.
- Push-to-talk microphone input for English and Bangla. Recognition uses Google's hosted speech service and needs an internet connection.
- Optional text-to-speech output through the Windows-installed voice engine (install the voice extra).
- Safe launching of Notepad, Calculator, and File Explorer through fixed executable allowlists.
- Local SQLite memory with explicit `remember title: details` and `recall keyword` commands.
- Default-deny permission policy: allowlisted low-risk actions, confirmation for consequential actions, and blocked unknown commands.
- No arbitrary shell execution.

## Requirements

- Windows 10 or 11 (Windows 11 recommended)
- Python 3.11 or newer

## Install and run

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m sika
```

Install optional voice dependencies for microphone recognition and speech output:

```powershell
python -m pip install -e ".[voice]"
```

## AI provider configuration

The chat interface can use OpenAI, Anthropic, or Gemini. Configure the provider and its API key in your Windows user environment; SIKA does not commit or persist API keys.

Example PowerShell configuration for the current terminal:

```powershell
$env:SIKA_AI_PROVIDER = "openai"
$env:OPENAI_API_KEY = "your-api-key"
$env:SIKA_OPENAI_MODEL = "gpt-4o-mini"
python -m sika
```

For Anthropic, set `SIKA_AI_PROVIDER=anthropic`, `ANTHROPIC_API_KEY`, and optionally `SIKA_ANTHROPIC_MODEL`. For Gemini, set `SIKA_AI_PROVIDER=gemini`, `GEMINI_API_KEY`, and optionally `SIKA_GEMINI_MODEL`. API usage is billed by the provider and is separate from a ChatGPT subscription. AI responses are text-only: the model is not allowed to execute arbitrary commands.

## Tests and quality checks

```powershell
pytest
ruff check .
python -m build
```

## Safety model

- Unknown actions are never executed; ordinary unknown prompts are sent to the configured AI provider for text responses only.
- Arbitrary shell commands are not executed.
- Moving files, sending messages, and typing into other applications require confirmation.
- Deleting files, installing software, purchases, and security-setting changes always require explicit approval.
- Secrets and provider credentials must be stored in Windows Credential Manager or another OS-backed secure store, never committed to Git.

## Roadmap

1. Floating orb and desktop foundation — implemented in this initial scaffold.
2. Voice engine: wake-word option and offline speech recognition.
3. AI provider manager: user-configured OpenAI, Claude, Gemini, and optional local model adapters.
4. Reviewed Windows skills: app launching, browser workflows, scoped file operations, screen understanding.
5. Approval center, action history, and verification.
6. Persistent memory controls, startup settings, installer, and release automation.

This is the first SIKA 2.2 foundation, not a claim that every roadmap feature is complete. Hardware-dependent microphone and Windows UI behavior must be tested on the target PC.
