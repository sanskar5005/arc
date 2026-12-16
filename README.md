# A.R.C. - Adaptive Response Core

A JARVIS-inspired personal AI assistant for Windows, built step by step in Python with the help of AI tools (Claude) while learning. It runs a local AI model, listens for a wake word, speaks back, controls your PC, and has a futuristic particle-orb dashboard.

Creator: Sanskar

## Features

* Local AI brain using Ollama (qwen2.5:7b), streaming replies sentence by sentence
* Thinking layer: private step-by-step notes for hard questions before answering
* Voice output: online neural voice (edge-tts) with offline fallback (pyttsx3)
* Voice input with SpeechRecognition and offline wake word ("Hey ARC") using Vosk
* Windows control: open and close approved apps, websites and folders (safe whitelist)
* System control: volume up/down/mute, screenshot, lock
* Quick answers: time, date and calculator without using the AI
* Memory: notes stored in SQLite, plus facts the assistant learns from chats automatically
* Web search: search online and get a short summary with the source
* Reminders and timers
* Task planner: "plan to <goal>" creates steps from approved commands, asks yes/no, then runs them
* Startup greeting with a system check (Ollama, AI model, microphone, internet, battery, RAM, disk, GPU)
* Security: delete confirmation, emergency stop, activity log, passphrase-protected uninstall
* Dashboard: PySide6 GUI with an animated 3D particle orb and chat panel
* Background optimization: AI model unloads when idle, animation slows down when idle

## Requirements

* Windows 10 or 11
* Python 3.13
* Ollama (https://ollama.com) with the model pulled: `ollama pull qwen2.5:7b`
* Vosk model `vosk-model-small-en-in-0.4`, extracted into the `models` folder
* A microphone (for voice features)

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and adjust settings if needed. The passphrase is used to protect the uninstall command.

## Run

Text and voice mode in the terminal:

```
python main.py
```

Dashboard (GUI):

```
python interface\gui.py
```

## Project structure

```
ai/          local AI (Ollama), thinking layer, fact extractor
commands/    app control, system control, memory, web search, reminders, task planner
config/      settings
core/        main engine, response manager, system check
interface/   dashboard, orb, lock screen
memory/      SQLite notes and facts store
security/    passphrase, emergency stop, activity log, uninstall
voice/       speech input, speech output, wake word
tests/       small test scripts
```

## Roadmap

* [x] Core engine and text chat
* [x] Voice input and output
* [x] Wake word
* [x] Local AI with Ollama
* [x] Windows app, folder and system control
* [x] Memory and learned facts
* [x] Security (emergency stop, activity log, safe uninstall)
* [x] Dashboard
* [x] Web search, reminders, task planner
* [x] Startup greeting with system check
* [ ] MCP (Model Context Protocol) integration
* [ ] Computer vision / OCR
* [ ] Android integration (ADB)
