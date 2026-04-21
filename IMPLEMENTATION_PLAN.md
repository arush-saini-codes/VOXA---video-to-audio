# Voxa Implementation Plan

This document outlines the phase-wise build order to construct Voxa incrementally, moving from the current scaffolding into a fully functional application.

## Phase-wise Build Order

### Phase 1 — MVP (Minimum Viable Product)
**Goal:** End-to-end functionality for a single file.
1. App shell creation (`main.py`, basic `MainWindow`).
2. Drag-and-drop file upload (`UploadPanel`).
3. Core FFmpeg wrapping (`FFmpegService`, `AudioExtractor`).
4. Basic transcription using base model (`FasterWhisperService`).
5. Simple TXT exporting (`TxtExporter`) and local path saving (`PathManager`).
6. UI connections: `MediaWorker`, `TranscriptionWorker`, `ProgressPanel`, `ResultsArea`.

### Phase 2 — Usability
**Goal:** Polished UI and diverse export options.
1. `TranscriptOptionsDialog` for configurations.
2. Full export support (`DocxExporter`, `SrtExporter`).
3. Mid-job cancellation logic.
4. Transcript preview within the UI (`TranscriptTab`).

### Phase 3 — Accuracy Upgrade
**Goal:** Word-level precision and speaker separation.
1. Implement forced alignment (`AlignmentService`).
2. Implement speaker diarization (`DiarizationService`).
3. Quick vs. Accurate mode toggles.

## MVP Priorities

To get Voxa off the ground, prioritize these modules:
- **`app/main.py` & `ui/main_window.py`**: A running application loop is strictly necessary to test background threads.
- **`core/pipeline.py` & `core/state.py`**: Establishing the State Machine and pipeline flow early guarantees that workers don't act randomly.
- **`services/media/ffmpeg_service.py`**: The application fundamentally relies on getting valid audio out of incoming video.

## Immediate Next Steps (Post-Scaffold)

Now that the architecture is scaffolded, **DO NOT jump into transcription yet.** The exact next steps are:
1. Write the PySide6 boilerplate in `app/main.py`.
2. Connect `ui/widgets/file_drop_widget.py` to `core/job_manager.py`.
3. Stub the workers to emit fake progress signals to verify the `ProgressPanel` updates correctly.

## Dependency Order Between Modules

Implement the modules from the inside out (no UI dependencies → pure logic → UI triggers):
1. **Models & State** (`core/models.py`, `core/state.py`, `app/constants.py`) — Base structures.
2. **Services** (`services/media/ffmpeg_service.py`, `services/export/txt_exporter.py`) — Pure logic.
3. **Workers** (`workers/media_worker.py`) — Thread wrappers around services.
4. **Core Management** (`core/job_manager.py`, `core/pipeline.py`) — Worker orchestration.
5. **UI Components** (`ui/main_window.py`, `ui/upload_panel.py`) — Visuals that trigger the JobManager.
