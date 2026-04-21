# Voxa Architecture Overview

This document provides a high-level explanation of the architecture designed for Voxa, ensuring clean separation between the visual interface, state management, and media processing.

## Top-Level Architecture

Voxa is built using a strict layer separation:
1. **UI Layer (PySide6)**: Renders the visual components. Has zero knowledge of audio extraction or AI processing.
2. **Core Layer**: Manages `JobSettings`, pipeline orchestration, and central application state (`StateManager`).
3. **Worker Layer (QThread)**: Connects the core/UI to the service layer. Prevents the UI from freezing by running intense tasks on background threads. Communicates exclusively via Qt signals.
4. **Service Layer**: Pure Python modules wrapping system binaries (FFmpeg) or heavy ML libraries (faster-whisper). 

## UI Flow

1. The application starts in an `IDLE` state. The `MainWindow` shows the `UploadPanel`.
2. A user drag-and-drops a file. The `StateManager` transitions to `FILE_LOADED`.
3. The UI shifts, showing the `OptionsPanel`. The user can adjust settings.
4. The user clicks "Start". The `StateManager` goes to `PROCESSING`. The `ProgressPanel` appears.
5. Upon completion, state becomes `COMPLETED`, and the UI displays the `ResultsArea` with media and text previews.

## Backend Pipeline Flow

When the user clicks "Start", the `JobManager` generates a `JobSettings` model and kicks off a sequence of workers:
1. **MediaWorker**: Calls `audio_extractor.py` and `audio_converter.py` to prepare MP3/WAV files using FFmpeg.
2. **TranscriptionWorker**: Consumes the WAV file. Calls `faster_whisper_service.py` to generate raw segments, followed by `transcript_formatter.py` to prepare the data.
3. **ExportWorker**: Takes the finalized `TranscriptData` and writes out the desired formats.

## Progress-Bar Flow

The progress bar is highly accurate, avoiding "fake" indeterminate loading.
- `core/pipeline.py` defines `STAGE_WEIGHTS` (e.g., Transcribing = 40%, Extraction = 20%).
- As workers execute, they emit a `progress_updated` Qt signal containing a `ProgressEvent`.
- The `ProgressTracker` accumulates the completed weight of finished stages, adding the fractional progress of the current stage, emitting a 0-100% value to the `ProgressPanel`.

## Export Flow

1. The `PathManager` resolves the original file's location to determine the output directory.
2. If conflicts exist (e.g., `file.txt` already exists), it safely appends integers (e.g., `file_1.txt`).
3. The `ExportWorker` invokes specific exporters (`TxtExporter`, `DocxExporter`, `SrtExporter`) passing the `TranscriptData`.
4. Exporters write directly to disk, formatting timestamps and speaker tags if enabled.

## Connecting Transcription Options to the Pipeline

The user's choices in the `TranscriptOptionsDialog` directly shape the pipeline's execution path:
- **Language Mode / Accuracy Mode**: Passed directly to `FasterWhisperService.load_model()` and `.transcribe()`.
- **Include Speakers**: If true, the `TranscriptionWorker` adds the `DiarizationService` step to the pipeline before formatting.
- **Include Timestamps**: Checked inside the exporters (e.g., `TxtExporter`) to decide whether to print `[00:15]` prefixes per line.
