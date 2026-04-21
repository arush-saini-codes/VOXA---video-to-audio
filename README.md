# Voxa

Voxa is a beautiful, high-performance, local-first desktop application designed for transcribing meeting recordings, screen recordings, and lecture videos. It runs entirely offline on your hardware, ensuring no cloud APIs are used and absolute data privacy is maintained. 

**Core Pipeline**: Drop in a video or audio file → get a clean MP3 copy → generate a high-accuracy, word-level aligned transcript → export directly to your source folder.

![Voxa Loading UI](assets/themes/dark.qss) *(Using our sleek Dark/Neon theme)*

---

## 🌟 Key Features

- **Beautiful Local UI**: Built on PySide6 featuring a fully responsive, modern dark theme with neon accents and seamless state transitions.
- **WhisperX Integration**: Powered by `WhisperX` under the hood for highly accurate speech-to-text, outperforming standard models via integrated forced alignment (`Wav2Vec2`) and Voice Activity Detection (VAD).
- **Hinglish Optimized**: Includes a dedicated "Optimize for Hinglish" mode designed specifically for Hindi+English code-switching in corporate meetings.
- **100% Asynchronous**: Heavy machine learning tasks and FFmpeg processing run on dedicated worker threads so the UI never freezes or stutters.
- **Local-First**: No data ever leaves your machine. Designed specifically to leverage powerful local CPUs (like the Intel Core i7 14th Gen HX) and GPUs.

---

## 🏗️ Architecture

The project enforces a strict separation of concerns:
- **UI Layer (`app/`, `ui/`)**: Non-blocking Qt components using `QStackedWidget` for workflow routing.
- **Worker Layer (`workers/`)**: `QThread` components (`MediaWorker`, `TranscriptionWorker`, `ExportWorker`) that process intensive operations and emit precise `ProgressEvent` signals.
- **Service Layer (`services/`)**: Pure Python modules wrapping system calls like `subprocess.run` (for FFmpeg) and the `WhisperX` transcription pipeline.
- **Core Layer (`core/`)**: Data models (`JobSettings`, `TranscriptData`) and centralized state management via `JobManager`.

---

## 🚀 How to Run

Voxa requires a specific Python 3.11 virtual environment because of strict ML library requirements. The environment is already fully pre-configured in the `venv` directory.

### Quick Start
Simply run the included batch script from your terminal or double-click it in Windows Explorer:
```bash
.\run_voxa.bat
```

### Manual Start (Alternative)
If you prefer to start it manually from the command line:
```powershell
.\venv\Scripts\activate
python app/main.py
```

---

## ⚙️ Requirements & Dependencies
- **Python 3.11** (Required by PyTorch/WhisperX compatibility)
- **FFmpeg** (Must be installed and accessible in your system `PATH`)
- **PySide6** (For the GUI)
- **WhisperX / PyTorch** (For machine learning inference)

*Note: The first time you use a specific AI Model Size (e.g., `Large-v3`), WhisperX will download the model weights to your machine. This happens transparently in the background and only occurs once.*
