import os

directories = [
    "app",
    "ui/widgets",
    "core",
    "services/media",
    "services/transcription",
    "services/export",
    "workers",
    "assets/icons",
    "assets/themes",
    "tests",
    "temp",
    "output"
]

files = {
    "app/__init__.py": "",
    "app/main.py": '''"""
Entry point for Voxa application.
"""
import sys

# Optional: from PySide6.QtWidgets import QApplication
# from ui.main_window import MainWindow

def main():
    pass
    # app = QApplication(sys.argv)
    # apply_stylesheet(app)
    # window = MainWindow()
    # window.show()
    # sys.exit(app.exec())

if __name__ == "__main__":
    main()
''',
    "app/launcher.py": '"""Splash screen and dependency checks."""\n',
    "app/config.py": '''"""Runtime config object."""
from dataclasses import dataclass
from pathlib import Path

@dataclass
class AppConfig:
    ffmpeg_path: str
    model_size: str
    temp_dir: Path
    default_output_mode: str
    theme: str
    language: str
''',
    "app/constants.py": '''"""All string literals, stage names, format lists."""
SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".mp3", ".wav", ".m4a"}
TRANSCRIPT_FORMATS   = ["txt", "docx", "srt"]
WHISPER_MODELS       = ["tiny", "base", "small", "medium", "large-v2", "large-v3"]
LANGUAGES            = {"auto": "Auto Detect", "en": "English", "hi": "Hindi", "fr": "French"}
ACCURACY_MODES       = ["quick", "accurate"]
WAV_SAMPLE_RATE      = 16000
WAV_CHANNELS         = 1
MP3_BITRATE          = "192k"
MAX_FILE_SIZE_GB     = 10
MIN_FREE_DISK_GB     = 2
TEMP_DIR_NAME        = "voxa_temp"
APP_VERSION          = "1.0.0"
''',
    "app/utils.py": '"""Shared helpers (file size, duration format, safe paths)."""\n',

    "ui/__init__.py": "",
    "ui/main_window.py": '"""Root QMainWindow, layout orchestration."""\n',
    "ui/upload_panel.py": '"""Drop zone + browse button."""\n',
    "ui/options_panel.py": '"""MP3 / Transcript toggle cards."""\n',
    "ui/transcript_options_dialog.py": '"""Modal: format, timestamps, speakers, language."""\n',
    "ui/progress_panel.py": '"""Progress bar + stage label + elapsed time."""\n',
    "ui/results_area.py": '"""QTabWidget wrapper for audio + transcript tabs."""\n',
    "ui/audio_tab.py": '"""Audio player, file info, export row."""\n',
    "ui/transcript_tab.py": '"""Transcript preview, copy, multi-format export."""\n',

    "ui/widgets/__init__.py": "",
    "ui/widgets/file_drop_widget.py": '"""Custom QWidget with dragEnterEvent / dropEvent."""\n',
    "ui/widgets/toggle_card.py": '"""Styled checkbox card component."""\n',
    "ui/widgets/progress_card.py": '"""Segmented progress component."""\n',
    "ui/widgets/export_row.py": '"""Reusable export button + open-folder button row."""\n',

    "core/__init__.py": "",
    "core/job_manager.py": '"""Owns the active Job, starts/stops workers."""\n',
    "core/pipeline.py": '''"""Defines pipeline stages and weights."""
from enum import Enum

class PipelineStage(Enum):
    FILE_VALIDATION = "file_validation"
    AUDIO_EXTRACTION = "audio_extraction"
    AUDIO_PREPROCESSING = "audio_preprocessing"
    TRANSCRIBING = "transcribing"
    ALIGNMENT = "alignment"
    SPEAKER_LABELING = "speaker_labeling"
    EXPORT_WRITING = "export_writing"

STAGE_WEIGHTS = {
    PipelineStage.FILE_VALIDATION:     5,
    PipelineStage.AUDIO_EXTRACTION:   20,
    PipelineStage.AUDIO_PREPROCESSING: 10,
    PipelineStage.TRANSCRIBING:        40,
    PipelineStage.ALIGNMENT:           10,
    PipelineStage.SPEAKER_LABELING:     5,
    PipelineStage.EXPORT_WRITING:       10,
}
''',
    "core/state.py": '''"""AppState enum + StateManager (observable)."""
from enum import Enum

class AppState(Enum):
    IDLE         = "idle"
    FILE_LOADED  = "file_loaded"
    PROCESSING   = "processing"
    COMPLETED    = "completed"
    ERROR        = "error"
    CANCELLED    = "cancelled"
''',
    "core/models.py": '''"""Pydantic/dataclass models."""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

@dataclass
class JobSettings:
    source_file_path: Path
    output_directory: Path
    export_mp3: bool
    export_transcript: bool
    transcript_formats: list[str]
    include_timestamps: bool
    include_speakers: bool
    language_mode: str
    accuracy_mode: str

@dataclass
class JobResult:
    mp3_path: Optional[Path]
    txt_path: Optional[Path]
    docx_path: Optional[Path]
    srt_path: Optional[Path]
    transcript_preview_text: str
    processing_time_seconds: float
    detected_language: str
    speaker_count: int
    word_count: int

@dataclass
class WordToken:
    word: str
    start: float
    end: float
    probability: float

@dataclass
class TranscriptSegment:
    start: float
    end: float
    text: str
    speaker: Optional[str]
    words: Optional[list[WordToken]]
    confidence: Optional[float]

@dataclass
class TranscriptData:
    segments: list[TranscriptSegment]
    detected_language: str
    duration_seconds: float
    speaker_count: int
    plain_text: str
    formatted_srt: str

@dataclass
class ProgressEvent:
    stage: str # Enum reference
    stage_label: str
    percent: int
    elapsed_seconds: float
    estimated_remaining: Optional[float]
''',
    "core/errors.py": '''"""All custom exception types."""

class VoxaError(Exception):
    def __init__(self, message: str, reason: str, suggestion: str):
        self.message = message
        self.reason = reason
        self.suggestion = suggestion
        super().__init__(self.message)

class FFmpegNotFoundError(VoxaError): pass
class UnsupportedFormatError(VoxaError): pass
class ModelLoadError(VoxaError): pass
class TranscriptionError(VoxaError): pass
class InsufficientDiskSpaceError(VoxaError): pass
class ExportPermissionError(VoxaError): pass
class UserCancelledError(VoxaError): pass
''',

    "services/__init__.py": "",
    
    "services/media/__init__.py": "",
    "services/media/ffmpeg_service.py": '''"""Low-level FFmpeg subprocess wrapper."""
import subprocess

class FFmpegService:
    def run_command(self, args: list[str], on_progress=None) -> subprocess.CompletedProcess:
        pass
    def check_available(self) -> bool:
        return True
    def get_version(self) -> str:
        return "1.0.0"
''',
    "services/media/audio_extractor.py": '''"""Extracts audio stream from video files."""
from pathlib import Path

class AudioExtractor:
    def extract(self, source_path: Path, output_path: Path) -> Path:
        return output_path
''',
    "services/media/audio_converter.py": '''"""Converts to MP3 or transcription-ready WAV."""
from pathlib import Path

class AudioConverter:
    def to_mp3(self, source_path: Path, output_path: Path, bitrate="192k") -> Path:
        return output_path
    def to_wav_16k_mono(self, source_path: Path, output_path: Path) -> Path:
        return output_path
''',
    "services/media/media_probe.py": '''"""Reads duration, codec, bitrate via ffprobe."""
from pathlib import Path

class MediaInfo:
    pass

class MediaProbe:
    def probe(self, file_path: Path) -> MediaInfo:
        return MediaInfo()
''',

    "services/transcription/__init__.py": "",
    "services/transcription/transcriber.py": '"""Orchestrates the full STT pipeline."""\n',
    "services/transcription/faster_whisper_service.py": '''"""Loads model, runs transcription, returns segments."""
from pathlib import Path

class FasterWhisperService:
    def load_model(self, size: str, device="cpu", compute_type="int8") -> None:
        pass
    def transcribe(self, audio_path: Path, language=None, task="transcribe") -> list:
        return []
''',
    "services/transcription/alignment_service.py": '"""Forced alignment for word timestamps (Phase 3)."""\n',
    "services/transcription/diarization_service.py": '"""Speaker identification (Phase 3)."""\n',
    "services/transcription/transcript_formatter.py": '''"""Converts raw segments to formatted text."""
class TranscriptFormatter:
    def to_plain_text(self, segments: list, timestamps=False, speakers=False) -> str:
        return ""
    def to_srt(self, segments: list) -> str:
        return ""
    def to_docx_paragraphs(self, segments: list, settings) -> list:
        return []
''',

    "services/export/__init__.py": "",
    "services/export/txt_exporter.py": '''"""Writes .txt transcript."""
from pathlib import Path

class TxtExporter:
    def write(self, transcript, path: Path, settings):
        pass
''',
    "services/export/docx_exporter.py": '''"""Writes .docx via python-docx."""
from pathlib import Path

class DocxExporter:
    def write(self, transcript, path: Path, settings):
        pass
''',
    "services/export/srt_exporter.py": '''"""Writes .srt subtitle file."""
from pathlib import Path

class SrtExporter:
    def write(self, transcript, path: Path):
        pass
''',
    "services/export/path_manager.py": '''"""Resolves output paths, handles naming conflicts."""
from pathlib import Path

class PathManager:
    def resolve_output_dir(self, source_path: Path, settings) -> Path:
        return source_path.parent
    def build_output_paths(self, source_path: Path, output_dir: Path, formats: list[str]) -> dict[str, Path]:
        return {}
    def ensure_no_conflict(self, path: Path) -> Path:
        return path
''',

    "workers/__init__.py": "",
    "workers/media_worker.py": '''"""QThread: runs audio extraction + MP3 conversion."""
# from PySide6.QtCore import QThread, Signal

class MediaWorker: # (QThread)
    pass
''',
    "workers/transcription_worker.py": '''"""QThread: runs transcription pipeline."""
# from PySide6.QtCore import QThread, Signal

class TranscriptionWorker: # (QThread)
    pass
''',
    "workers/export_worker.py": '''"""QThread: runs all file exports."""
# from PySide6.QtCore import QThread, Signal

class ExportWorker: # (QThread)
    pass
''',

    "assets/themes/dark.qss": "/* Qt stylesheet (dark theme) */\n",
    
    "tests/__init__.py": "",
    "tests/conftest.py": '"""Shared fixtures, sample audio/video files."""\n',
    "tests/test_ffmpeg_service.py": "",
    "tests/test_audio_extractor.py": "",
    "tests/test_transcriber.py": "",
    "tests/test_exporters.py": "",
    "tests/test_pipeline.py": "",
    "tests/test_path_manager.py": "",
    "tests/test_state.py": "",
    
    ".gitignore": """# Python
__pycache__/
*.py[cod]
*$py.class
*.so

# Environments
.env
.venv
env/
venv/
ENV/

# PyInstaller
build/
dist/
*.spec

# Project specific
temp/
output/
.idea/
.vscode/
""",
    "requirements.txt": """PySide6>=6.6.0
faster-whisper>=1.0.0
python-docx>=1.1.0
ffmpeg-python>=0.2.0
pyinstaller>=6.0.0
""",
    "requirements-dev.txt": """pytest>=8.0.0
pytest-qt>=4.4.0
black>=24.0.0
mypy>=1.9.0
ruff>=0.4.0
"""
}

def build_scaffold():
    base_dir = r"d:\VOXA"
    
    # Create dirs
    for d in directories:
        os.makedirs(os.path.join(base_dir, d), exist_ok=True)
        
    # Create files
    for filepath, content in files.items():
        full_path = os.path.join(base_dir, filepath)
        # Create missing parent dirs if any
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

if __name__ == "__main__":
    build_scaffold()
    print("Scaffold built successfully.")
