# A.R.C. - Adaptive Response Core

A JARVIS-inspired personal AI assistant for Windows, built step by step in Python.
It runs a local AI model, listens for a wake word, speaks back, controls your PC, and has a futuristic particle-orb dashboard.

Creator: Sanskar

## Features

- Local AI brain using Ollama (qwen2.5:7b), streaming replies sentence by sentence
- Voice output: online neural voice (edge-tts) with offline fallback (pyttsx3)
- Voice input with SpeechRecognition and offline wake word ("Hey ARC") using Vosk
- Windows control: open and close approved apps, websites and folders (safe whitelist)
- Memory: notes stored in SQLite and used by the AI when answering
- Security: startup passphrase (stored as a salted hash), delete confirmation, emergency stop
- Dashboard: PySide6 GUI with an animated 3D particle orb, chat panel and lock screen
- Background optimization: AI model unloads when idle, animation slows down when idle

## Requirements

- Windows 10 or 11
- Python 3.13
- Ollama (https://ollama.com) with the model pulled: `ollama pull qwen2.5:7b`
- Vosk model `vosk-model-small-en-in-0.4`, extracted into the `models` folder
- A microphone (for voice features)

## Setup

~~~
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
~~~

Copy `.env.example` to `.env` and adjust settings if needed.
On first run A.R.C. asks you to set a passphrase.

## Run

Text and voice mode in the terminal:

~~~
python main.py
~~~

Dashboard (GUI):

~~~
python interface\gui.py
~~~

## Project structure

~~~
ai/          local AI (Ollama)
commands/    app control, command engine, memory commands
config/      settings
core/        main engine and response manager
interface/   dashboard, orb, lock screen
memory/      SQLite notes store
security/    passphrase and emergency stop
voice/       speech input, speech output, wake word
tests/       small test scripts
~~~

## Roadmap

- [x] Core engine and text chat
- [x] Voice input and output
- [x] Wake word
- [x] Local AI with Ollama
- [x] Windows app and folder control
- [x] Memory
- [x] Security
- [x] Dashboard
- [x] Background optimization
- [ ] Android integration (ADB)
- [ ] Safe uninstall with passphrase