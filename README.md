# Aegis AI

Aegis AI is a production-ready, highly scalable Windows AI Desktop Operating Assistant. Built using a Clean Architecture with a strict decoupling between its Electron-based React frontend and its Python FastAPI backend, it provides a comprehensive suite of tools for OS automation, natural speech/hearing, visual awareness, cognitive memory, and modular capability expansion.

## Architecture Overview

```
                          +-------------------------------------------------+
                          |             Electron Main Process               |
                          |   (Window Manager, IPC Handler, System Tray)    |
                          +--------+-------------------------------+---------+
                                   |                               |
                                   | IPC Bridge                    | HTTP / WS
                                   |                               |
                                   v                               v
                     +-------------+-------------+      +----------+----------+
                     |  Electron Preload Script  |      |   React UI Frontend  |
                     |  (Context Isolation Layer)|      | (Zustand, Tailwind)  |
                     +---------------------------+      +---------------------+
                                                                   ^
                                                                   | REST & WebSockets
                                                                   v
+------------------------------------------------------------------+------------------+
|                                    FastAPI Backend                                  |
|                                                                                     |
|   +-----------------------------------------------------------------------------+   |
|   |                              API & WS Routers                               |   |
|   +-----------------------+-----------------------------+-----------------------+   |
|                           |                             |                           |
|                           v                             v                           |
|                  +--------+--------+           +--------+--------+                  |
|                  | Core Services   |           | Custom Modules  |                  |
|                  | (AI, Speech,    |           | (Registry &     |                  |
|                  |  Vision, etc.)  |           |  Base Loader)   |                  |
|                  +--------+--------+           +-----------------+                  |
|                           |                                                         |
|                           v                                                         |
|                  +--------+--------+                                                |
|                  | Database/FAISS  |                                                |
|                  | (SQLite, WAL)   |                                                |
|                  +-----------------+                                                |
+-------------------------------------------------------------------------------------+
```

## Tech Stack

- **Frontend**: Electron (30+), React 18, TypeScript, TailwindCSS, Framer Motion, React Query, Zustand
- **Backend**: Python 3.12, FastAPI, WebSockets, SQLite (via SQLAlchemy), Pydantic v2
- **Speech**: Faster Whisper (speech-to-text), Edge TTS (text-to-speech)
- **AI**: OpenAI API (online GPT planner) & Ollama (offline local LLM capability)
- **Memory**: FAISS (vector semantic database) & SQLite (relational storage)
- **Automation**: Win32 API (`pywin32`), UI Automation API (`comtypes`), `pyautogui` for mouse/keyboard inputs, and `psutil` for process telemetry.
- **Vision**: OpenCV (visual layout match) & EasyOCR (optical character recognition)

## Project Structure

Aegis AI uses a Clean Architecture structured layout to support more than 100 modules. All business logic is strictly decoupled into independent service layers, and the dynamic modules registry allows runtime plugin activation.

Refer to the source directories for implementation files and stubs.
