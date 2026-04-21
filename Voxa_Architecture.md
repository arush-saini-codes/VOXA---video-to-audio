# Voxa — Industrial-Grade Technical Architecture

> **Version:** 1.0.0 | **Stack:** Python · PySide6 · FFmpeg · faster-whisper | **Target:** Windows Desktop (Phase 1)

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [High-Level Architecture Diagram](#2-high-level-architecture-diagram)
3. [Technology Stack](#3-technology-stack)
4. [Folder & Module Structure](#4-folder--module-structure)
5. [Module Responsibilities](#5-module-responsibilities)
6. [Data Flow & Pipeline](#6-data-flow--pipeline)
7. [State Machine Design](#7-state-machine-design)
8. [Data Models](#8-data-models)
9. [Service Layer Contracts](#9-service-layer-contracts)
10. [Worker & Threading Architecture](#10-worker--threading-architecture)
11. [UI Component Map](#11-ui-component-map)
12. [Error Handling Strategy](#12-error-handling-strategy)
13. [Progress System Design](#13-progress-system-design)
14. [Export System](#14-export-system)
15. [Configuration & Constants](#15-configuration--constants)
16. [Testing Strategy](#16-testing-strategy)
17. [Build & Packaging](#17-build--packaging)
18. [Phase-wise Delivery Plan](#18-phase-wise-delivery-plan)
19. [Dependency Map](#19-dependency-map)
20. [Prompt for AI Code Generation](#20-prompt-for-ai-code-generation)

---

## 1. System Overview

Voxa is a **local-first desktop application** for transcribing meeting recordings, screen recordings, and lecture videos. It runs entirely offline — no cloud APIs, no data leaving the machine.

### Core Promise
> Drop in a video or audio file → get a clean MP3 and/or a high-accuracy transcript → export in your preferred format.

### Architectural Principles
- **Separation of concerns** — UI, business logic, and services are strictly isolated
- **Non-blocking UI** — all heavy work runs in background QThread workers
- **Fail gracefully** — every failure surface has a defined error state and user-facing message
- **Single responsibility** — each service module does exactly one thing
- **Testable core** — all `core/` and `services/` logic is pure Python, no Qt dependencies

---

## 2. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        VOXA DESKTOP APP                         │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                      UI LAYER (PySide6)                  │   │
│  │                                                          │   │
│  │  MainWindow                                              │   │
│  │  ├── UploadPanel (drag/drop + browse)                    │   │
│  │  ├── OptionsPanel (MP3 / transcript toggles)             │   │
│  │  ├── TranscriptOptionsDialog (settings modal)            │   │
│  │  ├── ProgressPanel (live stage + bar)                    │   │
│  │  └── ResultsArea                                         │   │
│  │       ├── AudioTab                                       │   │
│  │       └── TranscriptTab                                  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          │  Qt Signals/Slots                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   WORKER LAYER (QThread)                 │   │
│  │  MediaWorker  ·  TranscriptionWorker  ·  ExportWorker    │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          │  Python calls                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    CORE LAYER                            │   │
│  │  JobManager  ·  Pipeline  ·  State  ·  Models            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          │                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                  SERVICE LAYER                           │   │
│  │                                                          │   │
│  │  media/                  transcription/    export/       │   │
│  │  ├── ffmpeg_service      ├── transcriber   ├── txt       │   │
│  │  ├── audio_extractor     ├── fw_service    ├── docx      │   │
│  │  ├── audio_converter     ├── alignment     ├── srt       │   │
│  │  └── media_probe         ├── diarization   └── paths     │   │
│  │                          └── formatter                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          │                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │               EXTERNAL TOOLS / ENGINES                   │   │
│  │          FFmpeg  ·  faster-whisper  ·  pyannote           │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Technology Stack

| Layer | Technology | Reason |
|---|---|---|
| UI Framework | PySide6 (Qt6) | Native desktop feel, drag-drop, tabs, dialogs |
| Language | Python 3.11+ | Best ecosystem for ML/audio tooling |
| Media Processing | FFmpeg (subprocess) | Industry-standard audio/video extraction |
| Speech-to-Text | faster-whisper | Fast local transcription, CTranslate2 backend |
| Alignment | WhisperX-style forced alignment | Better word-level timestamps |
| Diarization | pyannote.audio (Phase 3) | Speaker separation |
| DOCX export | python-docx | Word document generation |
| SRT export | Custom generator | Subtitle format output |
| Packaging | PyInstaller | Windows .exe bundling |
| Testing | pytest + pytest-qt | Unit and integration tests |

---

## 4. Folder & Module Structure

```
voxa/
│
├── app/
│   ├── main.py                  # Entry point — creates QApplication, launches MainWindow
│   ├── launcher.py              # Splash screen, dependency checks, first-run setup
│   ├── config.py                # Runtime config object (paths, model choices, user prefs)
│   ├── constants.py             # All string literals, stage names, format lists
│   └── utils.py                 # Shared helpers (file size, duration format, safe paths)
│
├── ui/
│   ├── main_window.py           # Root QMainWindow, layout orchestration
│   ├── upload_panel.py          # Drop zone + browse button
│   ├── options_panel.py         # MP3 / Transcript toggle cards
│   ├── transcript_options_dialog.py  # Modal: format, timestamps, speakers, language
│   ├── progress_panel.py        # Progress bar + stage label + elapsed time
│   ├── results_area.py          # QTabWidget wrapper for audio + transcript tabs
│   ├── audio_tab.py             # Audio player, file info, export row
│   ├── transcript_tab.py        # Transcript preview, copy, multi-format export
│   └── widgets/
│       ├── file_drop_widget.py  # Custom QWidget with dragEnterEvent / dropEvent
│       ├── toggle_card.py       # Styled checkbox card component
│       ├── progress_card.py     # Segmented progress component
│       └── export_row.py        # Reusable export button + open-folder button row
│
├── core/
│   ├── job_manager.py           # Owns the active Job, starts/stops workers
│   ├── pipeline.py              # Defines stage sequence, calls services in order
│   ├── state.py                 # AppState enum + StateManager (observable)
│   ├── models.py                # Pydantic/dataclass models: JobSettings, JobResult
│   └── errors.py                # All custom exception types
│
├── services/
│   ├── media/
│   │   ├── ffmpeg_service.py    # Low-level FFmpeg subprocess wrapper
│   │   ├── audio_extractor.py   # Extracts audio stream from video files
│   │   ├── audio_converter.py   # Converts to MP3 or transcription-ready WAV
│   │   └── media_probe.py       # Reads duration, codec, bitrate via ffprobe
│   │
│   ├── transcription/
│   │   ├── transcriber.py       # Orchestrates the full STT pipeline
│   │   ├── faster_whisper_service.py  # Loads model, runs transcription, returns segments
│   │   ├── alignment_service.py       # Forced alignment for word timestamps
│   │   ├── diarization_service.py     # Speaker identification (Phase 3)
│   │   └── transcript_formatter.py    # Converts raw segments → formatted text
│   │
│   └── export/
│       ├── txt_exporter.py      # Writes .txt transcript
│       ├── docx_exporter.py     # Writes .docx via python-docx
│       ├── srt_exporter.py      # Writes .srt subtitle file
│       └── path_manager.py      # Resolves output paths, handles naming conflicts
│
├── workers/
│   ├── media_worker.py          # QThread: runs audio extraction + MP3 conversion
│   ├── transcription_worker.py  # QThread: runs transcription pipeline
│   └── export_worker.py         # QThread: runs all file exports
│
├── assets/
│   ├── icons/                   # SVG/PNG icons for buttons and file types
│   └── themes/
│       └── dark.qss             # Qt stylesheet (dark theme)
│
├── tests/
│   ├── conftest.py              # Shared fixtures, sample audio/video files
│   ├── test_ffmpeg_service.py
│   ├── test_audio_extractor.py
│   ├── test_transcriber.py
│   ├── test_exporters.py
│   ├── test_pipeline.py
│   ├── test_path_manager.py
│   └── test_state.py
│
├── temp/                        # Runtime temp files (cleared on app exit)
├── output/                      # Fallback output dir if no source folder available
├── requirements.txt
├── requirements-dev.txt         # pytest, black, mypy, etc.
├── README.md
├── build.spec                   # PyInstaller spec file
└── .env.example                 # Optional: model path overrides
```

---

## 5. Module Responsibilities

### `app/main.py`
```python
# Responsibilities:
# - Create QApplication instance
# - Apply Qt stylesheet from assets/themes/
# - Instantiate and show MainWindow
# - Start Qt event loop

def main():
    app = QApplication(sys.argv)
    apply_stylesheet(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
```

### `app/config.py`
```python
@dataclass
class AppConfig:
    ffmpeg_path: str          # Path to FFmpeg binary
    model_size: str           # "base", "small", "medium", "large"
    temp_dir: Path            # Working directory for intermediate files
    default_output_mode: str  # "source_folder" | "custom"
    theme: str                # "dark" | "light"
    language: str             # Default language for transcription
```

### `core/models.py`
```python
@dataclass
class JobSettings:
    source_file_path: Path
    output_directory: Path
    export_mp3: bool
    export_transcript: bool
    transcript_formats: list[str]   # ["txt", "docx", "srt"]
    include_timestamps: bool
    include_speakers: bool
    language_mode: str              # "auto" | "en" | "hi" | ...
    accuracy_mode: str              # "quick" | "accurate"

@dataclass
class JobResult:
    mp3_path: Path | None
    txt_path: Path | None
    docx_path: Path | None
    srt_path: Path | None
    transcript_preview_text: str
    processing_time_seconds: float
    detected_language: str
    speaker_count: int
    word_count: int
```

### `core/state.py`
```python
class AppState(Enum):
    IDLE         = "idle"
    FILE_LOADED  = "file_loaded"
    PROCESSING   = "processing"
    COMPLETED    = "completed"
    ERROR        = "error"
    CANCELLED    = "cancelled"
```

### `core/pipeline.py`
```
Pipeline stage sequence:
  1. validate_input()         → FileValidationError
  2. prepare_workspace()      → DiskSpaceError
  3. extract_audio()          → FFmpegError
  4. convert_to_mp3()         → FFmpegError          [if export_mp3]
  5. prepare_wav()            → FFmpegError          [if export_transcript]
  6. transcribe()             → TranscriptionError   [if export_transcript]
  7. align_timestamps()       → AlignmentError       [if accurate mode]
  8. diarize_speakers()       → DiarizationError     [if speakers enabled]
  9. format_transcript()      → FormatterError
  10. export_files()          → ExportError
  11. cleanup_temp()
```

---

## 6. Data Flow & Pipeline

```
User drops file
      │
      ▼
UploadPanel.file_dropped(path)
      │
      ▼
MainWindow validates extension
      │
      ▼
JobSettings assembled from UI state
      │
      ▼
JobManager.start_job(settings)
      │
      ├──── MediaWorker (QThread)
      │         │
      │         ├── ffmpeg_service.extract_audio()
      │         ├── audio_converter.to_mp3()        [if requested]
      │         └── audio_converter.to_wav_16k()    [if transcript]
      │
      ├──── TranscriptionWorker (QThread)
      │         │
      │         ├── faster_whisper_service.transcribe(wav_path)
      │         │         → returns List[Segment(start, end, text)]
      │         ├── alignment_service.align(segments)   [accurate mode]
      │         ├── diarization_service.diarize()       [if speakers]
      │         └── transcript_formatter.format(segments, settings)
      │                   → returns TranscriptData
      │
      └──── ExportWorker (QThread)
                │
                ├── txt_exporter.write(transcript_data, path)
                ├── docx_exporter.write(transcript_data, path)
                ├── srt_exporter.write(transcript_data, path)
                └── path_manager.resolve_output_paths(settings)

Each worker emits Qt signals:
  - progress_updated(stage: str, percent: int)
  - stage_changed(stage_name: str)
  - completed(result: JobResult)
  - error_occurred(error: VoxaError)
```

---

## 7. State Machine Design

```
                    ┌─────────┐
                    │  IDLE   │◄──────────────────────────┐
                    └────┬────┘                           │
                         │ file dropped / browsed         │
                         ▼                                │
                  ┌─────────────┐                         │
                  │ FILE_LOADED │                         │
                  └──────┬──────┘                         │
                         │ user clicks Start              │
                         ▼                                │
                  ┌─────────────┐                         │
                  │  PROCESSING │                         │
                  └──┬──────┬───┘                         │
                     │      │                             │
              success│      │error / cancel               │
                     │      │                             │
                     ▼      ▼                             │
              ┌──────────┐ ┌──────────────┐              │
              │ COMPLETED│ │ERROR/CANCELLED│              │
              └──────────┘ └──────────────┘              │
                     │              │                     │
                     └──────────────┴─────────────────────┘
                              user clicks Reset / New File
```

Transitions are managed by `StateManager` which emits a `state_changed(AppState)` signal. All UI panels subscribe to this signal to show/hide themselves.

---

## 8. Data Models

### `TranscriptSegment`
```python
@dataclass
class TranscriptSegment:
    start: float          # seconds
    end: float            # seconds
    text: str             # raw transcribed text
    speaker: str | None   # "SPEAKER_00", "SPEAKER_01", etc.
    words: list[WordToken] | None   # word-level alignment
    confidence: float | None
```

### `WordToken`
```python
@dataclass
class WordToken:
    word: str
    start: float
    end: float
    probability: float
```

### `TranscriptData`
```python
@dataclass
class TranscriptData:
    segments: list[TranscriptSegment]
    detected_language: str
    duration_seconds: float
    speaker_count: int
    plain_text: str           # pre-rendered full text
    formatted_srt: str        # pre-rendered SRT string
```

### `ProgressEvent`
```python
@dataclass
class ProgressEvent:
    stage: PipelineStage       # enum
    stage_label: str           # human-readable
    percent: int               # 0–100 overall
    elapsed_seconds: float
    estimated_remaining: float | None
```

---

## 9. Service Layer Contracts

### `ffmpeg_service.py`
```python
class FFmpegService:
    def run_command(self, args: list[str], on_progress=None) -> CompletedProcess
    def check_available(self) -> bool
    def get_version(self) -> str
```

### `audio_extractor.py`
```python
class AudioExtractor:
    def extract(self, source_path: Path, output_path: Path) -> Path
    # Raises: FFmpegError, UnsupportedFormatError
```

### `audio_converter.py`
```python
class AudioConverter:
    def to_mp3(self, source_path: Path, output_path: Path, bitrate="192k") -> Path
    def to_wav_16k_mono(self, source_path: Path, output_path: Path) -> Path
    # Raises: FFmpegError, ConversionError
```

### `media_probe.py`
```python
class MediaProbe:
    def probe(self, file_path: Path) -> MediaInfo
    # Returns: MediaInfo(duration, codec, bitrate, has_video, has_audio, file_size)
```

### `faster_whisper_service.py`
```python
class FasterWhisperService:
    def load_model(self, size: str, device="cpu", compute_type="int8") -> None
    def transcribe(self, audio_path: Path, language=None, task="transcribe") -> list[TranscriptSegment]
    # Raises: ModelLoadError, TranscriptionError
```

### `transcript_formatter.py`
```python
class TranscriptFormatter:
    def to_plain_text(self, segments: list[TranscriptSegment], timestamps=False, speakers=False) -> str
    def to_srt(self, segments: list[TranscriptSegment]) -> str
    def to_docx_paragraphs(self, segments: list[TranscriptSegment], settings: JobSettings) -> list[dict]
```

### `path_manager.py`
```python
class PathManager:
    def resolve_output_dir(self, source_path: Path, settings: JobSettings) -> Path
    def build_output_paths(self, source_path: Path, output_dir: Path, formats: list[str]) -> dict[str, Path]
    def ensure_no_conflict(self, path: Path) -> Path   # appends _1, _2 if file exists
```

---

## 10. Worker & Threading Architecture

All workers extend `QThread` and communicate with the UI exclusively via Qt signals.

### Signal Definitions
```python
class BaseWorker(QThread):
    progress_updated  = Signal(ProgressEvent)
    stage_changed     = Signal(str)
    completed         = Signal(object)         # JobResult or partial result
    error_occurred    = Signal(VoxaError)
    cancelled         = Signal()
```

### `MediaWorker`
```python
class MediaWorker(BaseWorker):
    # Input: JobSettings
    # Calls: AudioExtractor, AudioConverter
    # Emits: progress 0–30%
    # Output: MediaPrepResult(wav_path, mp3_path)
```

### `TranscriptionWorker`
```python
class TranscriptionWorker(BaseWorker):
    # Input: wav_path, JobSettings
    # Calls: FasterWhisperService, AlignmentService, DiarizationService, Formatter
    # Emits: progress 30–90%
    # Output: TranscriptData
```

### `ExportWorker`
```python
class ExportWorker(BaseWorker):
    # Input: TranscriptData, JobResult paths, JobSettings
    # Calls: TxtExporter, DocxExporter, SrtExporter
    # Emits: progress 90–100%
    # Output: JobResult (all final paths populated)
```

### Cancellation Pattern
```python
# In worker:
self._cancel_flag = False

def run(self):
    for stage in stages:
        if self._cancel_flag:
            self.cancelled.emit()
            return
        stage.execute()

def cancel(self):
    self._cancel_flag = True
```

---

## 11. UI Component Map

```
MainWindow (QMainWindow)
│
├── central_widget (QWidget)
│   └── main_layout (QVBoxLayout)
│
├── header_bar
│   ├── app_title_label          "Voxa"
│   └── subtitle_label           "Local audio & transcription"
│
├── upload_panel (UploadPanel)
│   ├── file_drop_widget         Custom QWidget — drag/drop target
│   ├── browse_button            QPushButton → QFileDialog
│   └── file_info_label          Shows loaded file name + duration
│
├── options_panel (OptionsPanel)
│   ├── mp3_toggle_card          ToggleCard — "Extract MP3"
│   ├── transcript_toggle_card   ToggleCard — "Generate Transcript"
│   └── settings_link_button     Opens TranscriptOptionsDialog
│
├── transcript_options_dialog (QDialog — modal)
│   ├── format_buttons           QButtonGroup: TXT / DOCX / SRT (multi-select)
│   ├── timestamp_toggle
│   ├── speaker_toggle
│   ├── language_dropdown        QComboBox
│   ├── accuracy_radio           QRadioButton: Quick / Accurate
│   └── output_location_selector Browse folder or "Same as source"
│
├── action_bar
│   ├── start_button             QPushButton → triggers JobManager.start_job()
│   └── cancel_button            QPushButton → triggers worker.cancel()
│
├── progress_panel (ProgressPanel) — hidden until processing
│   ├── overall_progress_bar     QProgressBar (0–100)
│   ├── stage_label              Current stage text
│   └── elapsed_time_label       "Elapsed: 00:43"
│
└── results_area (QTabWidget) — hidden until completed
    ├── audio_tab (AudioTab)
    │   ├── audio_player         QMediaPlayer + QAudioOutput
    │   ├── file_name_label
    │   ├── duration_label
    │   └── export_row           ExportRow (export MP3 + open folder)
    │
    └── transcript_tab (TranscriptTab)
        ├── transcript_preview   QTextEdit (read-only)
        ├── copy_button
        └── export_row           ExportRow (TXT / DOCX / SRT + open folder)
```

---

## 12. Error Handling Strategy

### Custom Exception Hierarchy
```python
class VoxaError(Exception):
    def __init__(self, message: str, reason: str, suggestion: str):
        self.message    = message     # What failed
        self.reason     = reason      # Why it likely failed
        self.suggestion = suggestion  # What user can do

class FFmpegNotFoundError(VoxaError): ...
class UnsupportedFormatError(VoxaError): ...
class ModelLoadError(VoxaError): ...
class TranscriptionError(VoxaError): ...
class InsufficientDiskSpaceError(VoxaError): ...
class ExportPermissionError(VoxaError): ...
class UserCancelledError(VoxaError): ...
```

### Error UX Rule
Every error must surface three things in the UI:
```
┌──────────────────────────────────────┐
│  ✗  Transcription Failed             │
│                                      │
│  What failed: Could not load model   │
│  Likely reason: Model file missing   │
│  What to do: Re-download the model   │
│              from Settings           │
│                                      │
│           [ OK ]  [ Open Settings ]  │
└──────────────────────────────────────┘
```

### Error Handling in Workers
```python
def run(self):
    try:
        self._execute_pipeline()
    except VoxaError as e:
        self.error_occurred.emit(e)
    except Exception as e:
        wrapped = VoxaError(
            message=f"Unexpected error: {e}",
            reason="An internal error occurred",
            suggestion="Please restart Voxa and try again"
        )
        self.error_occurred.emit(wrapped)
```

---

## 13. Progress System Design

### Weighted Stage Map
```python
STAGE_WEIGHTS = {
    PipelineStage.FILE_VALIDATION:     5,
    PipelineStage.AUDIO_EXTRACTION:   20,
    PipelineStage.AUDIO_PREPROCESSING: 10,
    PipelineStage.TRANSCRIBING:        40,
    PipelineStage.ALIGNMENT:           10,
    PipelineStage.SPEAKER_LABELING:     5,
    PipelineStage.EXPORT_WRITING:       10,
}

STAGE_LABELS = {
    PipelineStage.FILE_VALIDATION:     "Analyzing media file...",
    PipelineStage.AUDIO_EXTRACTION:    "Extracting audio from video...",
    PipelineStage.AUDIO_PREPROCESSING: "Preparing transcription audio...",
    PipelineStage.TRANSCRIBING:        "Transcribing speech...",
    PipelineStage.ALIGNMENT:           "Applying timestamps...",
    PipelineStage.SPEAKER_LABELING:    "Applying speaker labels...",
    PipelineStage.EXPORT_WRITING:      "Exporting transcript files...",
}
```

### Progress Accumulation Logic
```python
class ProgressTracker:
    def __init__(self, stage_weights: dict):
        self.stage_weights = stage_weights
        self.completed_weight = 0
        self.current_stage = None

    def begin_stage(self, stage: PipelineStage) -> ProgressEvent:
        self.current_stage = stage
        return self._emit_event(0)

    def update_stage(self, stage_fraction: float) -> ProgressEvent:
        # stage_fraction: 0.0 – 1.0 within current stage
        partial = self.stage_weights[self.current_stage] * stage_fraction
        overall = self.completed_weight + partial
        return self._emit_event(int(overall))

    def complete_stage(self, stage: PipelineStage):
        self.completed_weight += self.stage_weights[stage]
```

---

## 14. Export System

### Output Naming Convention
```
Source:  D:/Meetings/team_sync.mp4

Outputs:
  D:/Meetings/team_sync.mp3
  D:/Meetings/team_sync_transcript.txt
  D:/Meetings/team_sync_transcript.docx
  D:/Meetings/team_sync_subtitles.srt
```

### `txt_exporter.py`
```python
def write(self, transcript: TranscriptData, path: Path, settings: JobSettings):
    lines = []
    for seg in transcript.segments:
        if settings.include_speakers and seg.speaker:
            lines.append(f"[{seg.speaker}]")
        if settings.include_timestamps:
            lines.append(f"[{format_timestamp(seg.start)} --> {format_timestamp(seg.end)}]")
        lines.append(seg.text.strip())
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
```

### `srt_exporter.py`
```python
def write(self, transcript: TranscriptData, path: Path):
    blocks = []
    for i, seg in enumerate(transcript.segments, 1):
        blocks.append(str(i))
        blocks.append(f"{srt_time(seg.start)} --> {srt_time(seg.end)}")
        blocks.append(seg.text.strip())
        blocks.append("")
    path.write_text("\n".join(blocks), encoding="utf-8")
```

### `docx_exporter.py`
```python
def write(self, transcript: TranscriptData, path: Path, settings: JobSettings):
    doc = Document()
    doc.add_heading("Transcript", level=1)
    for seg in transcript.segments:
        if settings.include_speakers and seg.speaker:
            doc.add_paragraph(seg.speaker, style="Heading 2")
        para = doc.add_paragraph()
        if settings.include_timestamps:
            run = para.add_run(f"[{format_timestamp(seg.start)}]  ")
            run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
        para.add_run(seg.text.strip())
    doc.save(str(path))
```

---

## 15. Configuration & Constants

### `app/constants.py`
```python
SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".mp3", ".wav", ".m4a"}
TRANSCRIPT_FORMATS   = ["txt", "docx", "srt"]
WHISPER_MODELS       = ["tiny", "base", "small", "medium", "large-v2", "large-v3"]
LANGUAGES            = {"auto": "Auto Detect", "en": "English", "hi": "Hindi", "fr": "French", ...}
ACCURACY_MODES       = ["quick", "accurate"]
WAV_SAMPLE_RATE      = 16000
WAV_CHANNELS         = 1
MP3_BITRATE          = "192k"
MAX_FILE_SIZE_GB     = 10
MIN_FREE_DISK_GB     = 2
TEMP_DIR_NAME        = "voxa_temp"
APP_VERSION          = "1.0.0"
```

---

## 16. Testing Strategy

### Unit Tests
```
tests/
├── test_ffmpeg_service.py        Mock subprocess.run, test arg construction
├── test_audio_extractor.py       Test with sample MP4, verify WAV output
├── test_audio_converter.py       Test MP3 and WAV conversion
├── test_media_probe.py           Test duration/codec parsing
├── test_transcriber.py           Mock faster-whisper, test segment structure
├── test_transcript_formatter.py  Test TXT/SRT formatting edge cases
├── test_exporters.py             Write to temp dir, verify file contents
├── test_path_manager.py          Test naming, conflict resolution
├── test_pipeline.py              Integration: full pipeline mock run
└── test_state.py                 Test state transitions and guard conditions
```

### Test Fixtures
```python
# conftest.py
@pytest.fixture
def sample_mp4(tmp_path) -> Path:
    # 5-second silent test video generated with FFmpeg

@pytest.fixture
def sample_wav(tmp_path) -> Path:
    # 5-second 16kHz mono WAV

@pytest.fixture
def mock_segments() -> list[TranscriptSegment]:
    return [
        TranscriptSegment(start=0.0, end=3.5, text="Hello world", speaker="SPEAKER_00"),
        TranscriptSegment(start=3.5, end=7.2, text="This is a test", speaker="SPEAKER_01"),
    ]
```

---

## 17. Build & Packaging

### `build.spec` (PyInstaller)
```python
a = Analysis(
    ['app/main.py'],
    pathex=['.'],
    binaries=[('path/to/ffmpeg.exe', '.')],
    datas=[
        ('assets/', 'assets/'),
        ('app/constants.py', 'app/'),
    ],
    hiddenimports=[
        'faster_whisper',
        'PySide6.QtMultimedia',
        'docx',
    ],
    ...
)

exe = EXE(
    pyz,
    a.scripts,
    name='Voxa',
    icon='assets/icons/voxa.ico',
    console=False,
    onefile=True,
)
```

### `requirements.txt`
```
PySide6>=6.6.0
faster-whisper>=1.0.0
python-docx>=1.1.0
ffmpeg-python>=0.2.0
pyinstaller>=6.0.0
```

### `requirements-dev.txt`
```
pytest>=8.0.0
pytest-qt>=4.4.0
black>=24.0.0
mypy>=1.9.0
ruff>=0.4.0
```

---

## 18. Phase-wise Delivery Plan

### Phase 1 — MVP (Weeks 1–3)
**Goal:** Single-file end-to-end workflow working

- [ ] App shell: `main.py`, `MainWindow`, theme
- [ ] `UploadPanel` with drag-drop and browse
- [ ] `OptionsPanel` with MP3 / transcript toggles
- [ ] `FFmpegService` + `AudioExtractor` + `AudioConverter`
- [ ] `FasterWhisperService` (base model, no alignment)
- [ ] `TxtExporter`
- [ ] `PathManager` (same-folder export)
- [ ] `MediaWorker` + `TranscriptionWorker`
- [ ] `ProgressPanel` with real stage updates
- [ ] `ResultsArea` with `AudioTab` + `TranscriptTab`

---

### Phase 2 — Usability (Weeks 4–5)
**Goal:** Polish and full export options

- [ ] `TranscriptOptionsDialog` (modal)
- [ ] `DocxExporter` + `SrtExporter`
- [ ] Timestamps on/off in all formats
- [ ] Cancel job mid-processing
- [ ] Better error dialogs
- [ ] Transcript preview in UI
- [ ] Custom output folder support

---

### Phase 3 — Accuracy Upgrade (Weeks 6–7)
**Goal:** Word-level timestamps and speaker labels

- [ ] `AlignmentService` (forced alignment)
- [ ] `DiarizationService` (pyannote.audio)
- [ ] Quick vs Accurate mode toggle
- [ ] Language selection improvements
- [ ] Confidence score display

---

### Phase 4 — Productivity (Weeks 8–10)
**Goal:** Power-user features

- [ ] Transcript search
- [ ] LLM-powered summary generation
- [ ] Action item extraction
- [ ] Section headings
- [ ] Batch file queue processing

---

## 19. Dependency Map

```
main.py
  └── MainWindow
        ├── UploadPanel
        │     └── FileDropWidget
        ├── OptionsPanel
        │     └── ToggleCard (x2)
        ├── TranscriptOptionsDialog
        ├── ProgressPanel
        ├── JobManager ──────────────────────┐
        │     ├── MediaWorker                │
        │     │     ├── AudioExtractor       │
        │     │     │     └── FFmpegService  │
        │     │     └── AudioConverter       │
        │     │           └── FFmpegService  │
        │     ├── TranscriptionWorker        │
        │     │     ├── FasterWhisperService │
        │     │     ├── AlignmentService     │
        │     │     ├── DiarizationService   │
        │     │     └── TranscriptFormatter  │
        │     └── ExportWorker               │
        │           ├── TxtExporter          │
        │           ├── DocxExporter         │
        │           ├── SrtExporter          │
        │           └── PathManager          │
        └── ResultsArea ◄────────────────────┘
              ├── AudioTab
              └── TranscriptTab
```

---

## 20. Prompt for AI Code Generation

Use the following prompt when feeding this architecture to an AI code generator (Claude, GPT-4, Cursor, etc.):

---

```
You are building Voxa — a local desktop transcription app.

Tech stack: Python 3.11, PySide6, FFmpeg (subprocess), faster-whisper, python-docx, PyInstaller.

Architecture rules:
- Strict separation: UI layer never calls services directly — only through workers
- All heavy work (FFmpeg, transcription, export) runs in QThread workers
- Workers communicate with UI only via Qt signals (progress_updated, completed, error_occurred)
- All service functions are pure Python, no Qt imports
- All custom exceptions extend VoxaError(message, reason, suggestion)
- Progress is real — use STAGE_WEIGHTS dict to calculate genuine percent
- State is managed by StateManager using AppState enum

Folder structure: [paste Section 4]
Data models: [paste Section 8]
Service contracts: [paste Section 9]
Pipeline stages: [paste Section 6]

Build Phase 1 MVP first. Start with:
1. app/main.py — QApplication, MainWindow shell
2. ui/widgets/file_drop_widget.py — drag/drop
3. services/media/ffmpeg_service.py — subprocess wrapper
4. services/media/audio_extractor.py
5. workers/media_worker.py — QThread
6. core/models.py — JobSettings, JobResult, TranscriptSegment
7. core/state.py — AppState, StateManager

Follow the contracts exactly. Every function must have type hints.
Every service must raise the correct VoxaError subclass on failure.
Every worker must check self._cancel_flag between pipeline stages.
```

---

*End of Voxa Technical Architecture v1.0.0*
