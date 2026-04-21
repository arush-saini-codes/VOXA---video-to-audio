import os

files = {
    "assets/themes/dark.qss": """
/* Beautiful Dark Theme */
* {
    font-family: 'Segoe UI', Inter, sans-serif;
    color: #E0E0E0;
}

QMainWindow, QWidget#central_widget {
    background-color: #0b0b0d;
}

QLabel {
    color: #E0E0E0;
}

QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4A00E0, stop:1 #8E2DE2);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-weight: bold;
    font-size: 15px;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #5C00FF, stop:1 #A03BFF);
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3A00B0, stop:1 #6E1DB2);
}

QPushButton:disabled {
    background: #222222;
    color: #555555;
}

QWidget#card {
    background-color: #16161a;
    border: 1px solid #2a2a35;
    border-radius: 12px;
}

QWidget#card:hover {
    border: 1px solid #8E2DE2;
    background-color: #1c1c22;
}

QProgressBar {
    background-color: #1a1a24;
    border-radius: 6px;
    text-align: center;
    color: transparent;
    height: 12px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00E676, stop:1 #1DE9B6);
    border-radius: 6px;
}

QTabWidget::pane {
    border: 1px solid #2a2a35;
    background-color: #16161a;
    border-radius: 8px;
    top: -1px;
}

QTabBar::tab {
    background-color: #0b0b0d;
    color: #888;
    padding: 12px 24px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 14px;
    font-weight: bold;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #16161a;
    color: #1DE9B6;
    border: 1px solid #2a2a35;
    border-bottom-color: #16161a;
}

QTextEdit {
    background-color: #121214;
    border: 1px solid #2a2a35;
    border-radius: 8px;
    padding: 16px;
    font-size: 14px;
    line-height: 1.6;
}
""",

    "ui/options_panel.py": """
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QCheckBox
from PySide6.QtCore import Qt, Signal
from core.models import JobSettings
from pathlib import Path

class OptionsPanel(QWidget):
    start_job = Signal(JobSettings)
    cancel_job = Signal()
    
    def __init__(self):
        super().__init__()
        self.file_path = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(30)
        
        self.title_label = QLabel("File loaded: None")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1DE9B6;")
        self.title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_label)
        
        # Cards container
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        # MP3 Card
        self.mp3_card = QWidget()
        self.mp3_card.setObjectName("card")
        mp3_layout = QVBoxLayout(self.mp3_card)
        self.cb_mp3 = QCheckBox("Extract MP3")
        self.cb_mp3.setChecked(True)
        self.cb_mp3.setStyleSheet("font-size: 18px; font-weight: bold;")
        mp3_desc = QLabel("Save a clean audio copy of the media")
        mp3_desc.setStyleSheet("color: #888; font-size: 13px;")
        mp3_layout.addWidget(self.cb_mp3)
        mp3_layout.addWidget(mp3_desc)
        cards_layout.addWidget(self.mp3_card)
        
        # Transcript Card
        self.txt_card = QWidget()
        self.txt_card.setObjectName("card")
        txt_layout = QVBoxLayout(self.txt_card)
        self.cb_txt = QCheckBox("Generate Transcript")
        self.cb_txt.setChecked(True)
        self.cb_txt.setStyleSheet("font-size: 18px; font-weight: bold;")
        txt_desc = QLabel("AI-powered speech to text (TXT & SRT)")
        txt_desc.setStyleSheet("color: #888; font-size: 13px;")
        txt_layout.addWidget(self.cb_txt)
        txt_layout.addWidget(txt_desc)
        cards_layout.addWidget(self.txt_card)
        
        layout.addLayout(cards_layout)
        
        # Actions
        action_layout = QHBoxLayout()
        self.btn_back = QPushButton("Go Back")
        self.btn_back.setStyleSheet("background: #2a2a35; color: white;")
        self.btn_back.clicked.connect(self.cancel_job.emit)
        
        self.btn_start = QPushButton("Start Processing")
        self.btn_start.clicked.connect(self._on_start)
        
        action_layout.addWidget(self.btn_back)
        action_layout.addWidget(self.btn_start)
        layout.addLayout(action_layout)

    def load_file(self, file_path: str):
        self.file_path = Path(file_path)
        self.title_label.setText(f"Loaded: {self.file_path.name}")

    def _on_start(self):
        settings = JobSettings(
            source_file_path=self.file_path,
            output_directory=self.file_path.parent,
            export_mp3=self.cb_mp3.isChecked(),
            export_transcript=self.cb_txt.isChecked(),
            transcript_formats=["txt", "srt"],
            include_timestamps=True,
            include_speakers=False,
            language_mode="auto",
            accuracy_mode="quick"
        )
        self.start_job.emit(settings)
""",

    "ui/progress_panel.py": """
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar
from PySide6.QtCore import Qt

class ProgressPanel(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(25)
        
        self.stage_label = QLabel("Initializing pipeline...")
        self.stage_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #E0E0E0;")
        self.stage_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.stage_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumWidth(500)
        layout.addWidget(self.progress_bar)
        
        self.detail_label = QLabel("Please wait. Intensive AI operations may take a while.")
        self.detail_label.setStyleSheet("color: #888; font-size: 14px;")
        self.detail_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.detail_label)

    def update_progress(self, event):
        self.stage_label.setText(event.stage_label)
        self.progress_bar.setValue(event.percent)
        self.detail_label.setText(f"Elapsed: {int(event.elapsed_seconds)}s")
""",

    "ui/results_area.py": """
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QPushButton, QTextEdit
from PySide6.QtCore import Qt, Signal
import os

class ResultsArea(QWidget):
    reset_app = Signal()
    
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.header = QLabel("Processing Complete ✨")
        self.header.setStyleSheet("font-size: 28px; font-weight: bold; color: #1DE9B6;")
        layout.addWidget(self.header)
        
        self.tabs = QTabWidget()
        self.transcript_tab = QWidget()
        self.audio_tab = QWidget()
        
        # Transcript viewer
        t_layout = QVBoxLayout(self.transcript_tab)
        self.transcript_text = QTextEdit()
        self.transcript_text.setReadOnly(True)
        self.transcript_text.setPlaceholderText("No transcript generated.")
        t_layout.addWidget(self.transcript_text)
        
        # Audio tab
        a_layout = QVBoxLayout(self.audio_tab)
        self.audio_text = QLabel("MP3 extracted successfully.\\nCheck your output folder.")
        self.audio_text.setStyleSheet("font-size: 16px; color: #ccc;")
        self.audio_text.setAlignment(Qt.AlignCenter)
        a_layout.addWidget(self.audio_text)
        
        self.tabs.addTab(self.transcript_tab, "Transcript")
        self.tabs.addTab(self.audio_tab, "Audio")
        layout.addWidget(self.tabs)
        
        # Action row
        action_layout = QHBoxLayout()
        self.btn_open_folder = QPushButton("Open Output Folder")
        self.btn_open_folder.clicked.connect(self._open_folder)
        
        self.btn_new = QPushButton("Process Another File")
        self.btn_new.setStyleSheet("background: #2a2a35; color: white;")
        self.btn_new.clicked.connect(self.reset_app.emit)
        
        action_layout.addWidget(self.btn_open_folder)
        action_layout.addWidget(self.btn_new)
        layout.addLayout(action_layout)
        
        self.output_dir = None

    def display_results(self, result):
        if result.txt_path:
            with open(result.txt_path, 'r', encoding='utf-8') as f:
                self.transcript_text.setText(f.read())
            self.output_dir = str(result.txt_path.parent)
        elif result.mp3_path:
            self.output_dir = str(result.mp3_path.parent)
            
    def _open_folder(self):
        if self.output_dir and os.path.exists(self.output_dir):
            os.startfile(self.output_dir)
""",

    "core/job_manager.py": """
from PySide6.QtCore import QObject, Signal
from core.models import JobResult, ProgressEvent
from workers.media_worker import MediaWorker
from workers.transcription_worker import TranscriptionWorker
from workers.export_worker import ExportWorker

class JobManager(QObject):
    progress_updated = Signal(ProgressEvent)
    completed = Signal(JobResult)
    error_occurred = Signal(Exception)
    
    def __init__(self):
        super().__init__()
        self.settings = None
        
    def start_job(self, settings):
        self.settings = settings
        self._start_media_phase()
        
    def _start_media_phase(self):
        self.media_worker = MediaWorker(self.settings)
        self.media_worker.progress_updated.connect(self.progress_updated.emit)
        self.media_worker.error_occurred.connect(self.error_occurred.emit)
        self.media_worker.completed.connect(self._on_media_completed)
        self.media_worker.start()
        
    def _on_media_completed(self, media_result):
        if self.settings.export_transcript and media_result.get("wav_path"):
            self._start_transcription_phase(media_result["wav_path"], media_result.get("mp3_path"))
        else:
            result = JobResult(
                mp3_path=media_result.get("mp3_path"),
                txt_path=None, docx_path=None, srt_path=None,
                transcript_preview_text="", processing_time_seconds=0,
                detected_language="", speaker_count=0, word_count=0
            )
            self.completed.emit(result)

    def _start_transcription_phase(self, wav_path, mp3_path):
        self.transcription_worker = TranscriptionWorker(wav_path, self.settings, mp3_path)
        self.transcription_worker.progress_updated.connect(self.progress_updated.emit)
        self.transcription_worker.error_occurred.connect(self.error_occurred.emit)
        self.transcription_worker.completed.connect(self._on_transcription_completed)
        self.transcription_worker.start()

    def _on_transcription_completed(self, data):
        mp3_path = data.get("mp3_path")
        transcript_data = data.get("transcript_data")
        self._start_export_phase(transcript_data, mp3_path)
        
    def _start_export_phase(self, transcript_data, mp3_path):
        self.export_worker = ExportWorker(transcript_data, self.settings, mp3_path)
        self.export_worker.progress_updated.connect(self.progress_updated.emit)
        self.export_worker.error_occurred.connect(self.error_occurred.emit)
        self.export_worker.completed.connect(self.completed.emit)
        self.export_worker.start()
""",

    "workers/media_worker.py": """
from PySide6.QtCore import QThread, Signal
import time
from core.models import ProgressEvent
from pathlib import Path
from services.media.ffmpeg_service import FFmpegService

class MediaWorker(QThread):
    progress_updated = Signal(ProgressEvent)
    completed = Signal(object)
    error_occurred = Signal(Exception)
    
    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self.ffmpeg = FFmpegService()
        
    def run(self):
        try:
            start_time = time.time()
            source = self.settings.source_file_path
            
            self.progress_updated.emit(ProgressEvent("audio_extraction", "Analyzing Media...", 5, time.time() - start_time, None))
            
            mp3_path = None
            if self.settings.export_mp3:
                self.progress_updated.emit(ProgressEvent("audio_extraction", "Extracting MP3...", 15, time.time() - start_time, None))
                mp3_path = source.with_name(source.stem + "_voxa.mp3")
                self.ffmpeg.run_command(["ffmpeg", "-y", "-i", str(source), "-q:a", "0", "-map", "a", str(mp3_path)])
                
            wav_path = None
            if self.settings.export_transcript:
                self.progress_updated.emit(ProgressEvent("audio_preprocessing", "Preparing Audio for AI...", 25, time.time() - start_time, None))
                wav_path = source.with_name(source.stem + "_voxa_temp.wav")
                self.ffmpeg.run_command(["ffmpeg", "-y", "-i", str(source), "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(wav_path)])
                
            self.completed.emit({"wav_path": wav_path, "mp3_path": mp3_path})
        except Exception as e:
            self.error_occurred.emit(e)
""",

    "services/media/ffmpeg_service.py": """
import subprocess
from core.errors import FFmpegNotFoundError

class FFmpegService:
    def run_command(self, args: list[str]) -> subprocess.CompletedProcess:
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            return subprocess.run(
                args, 
                check=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                startupinfo=startupinfo
            )
        except FileNotFoundError:
            raise FFmpegNotFoundError("FFmpeg not found", "It is not installed or not in PATH", "Install FFmpeg and add to PATH.")
        except subprocess.CalledProcessError as e:
            raise Exception(f"FFmpeg failed: {e.stderr.decode()}")
""",

    "workers/transcription_worker.py": """
from PySide6.QtCore import QThread, Signal
import time
from core.models import ProgressEvent, TranscriptData, TranscriptSegment
from services.transcription.faster_whisper_service import FasterWhisperService
from pathlib import Path

class TranscriptionWorker(QThread):
    progress_updated = Signal(ProgressEvent)
    completed = Signal(object)
    error_occurred = Signal(Exception)
    
    def __init__(self, wav_path, settings, mp3_path):
        super().__init__()
        self.wav_path = wav_path
        self.settings = settings
        self.mp3_path = mp3_path
        self.whisper = FasterWhisperService()
        
    def run(self):
        try:
            start_time = time.time()
            self.progress_updated.emit(ProgressEvent("transcribing", "Loading AI Model into Memory...", 30, time.time() - start_time, None))
            
            model_size = "base" if self.settings.accuracy_mode == "quick" else "small"
            self.whisper.load_model(model_size)
            
            self.progress_updated.emit(ProgressEvent("transcribing", "Transcribing Audio (this may take a while)...", 40, time.time() - start_time, None))
            
            raw_segments, info = self.whisper.transcribe(self.wav_path)
            
            segments = []
            for i, seg in enumerate(raw_segments):
                prog = min(85, 40 + int((i / max(1, info.duration)) * 45))
                self.progress_updated.emit(ProgressEvent("transcribing", f"Transcribing Audio... ({int(seg.end)}s / {int(info.duration)}s)", prog, time.time() - start_time, None))
                
                segments.append(TranscriptSegment(
                    start=seg.start, end=seg.end, text=seg.text, 
                    speaker=None, words=None, confidence=None
                ))
                
            t_data = TranscriptData(
                segments=segments,
                detected_language=info.language,
                duration_seconds=info.duration,
                speaker_count=1,
                plain_text=" ".join([s.text for s in segments]),
                formatted_srt=""
            )
            
            try:
                Path(self.wav_path).unlink(missing_ok=True)
            except: pass
            
            self.completed.emit({"transcript_data": t_data, "mp3_path": self.mp3_path})
        except Exception as e:
            self.error_occurred.emit(e)
""",

    "services/transcription/faster_whisper_service.py": """
from pathlib import Path
from core.errors import TranscriptionError

class FasterWhisperService:
    def __init__(self):
        self.model = None
        
    def load_model(self, size: str, device="cpu", compute_type="int8") -> None:
        try:
            from faster_whisper import WhisperModel
            self.model = WhisperModel(size, device=device, compute_type=compute_type)
        except ImportError:
            raise TranscriptionError("faster-whisper not installed", "Library missing", "pip install faster-whisper")
            
    def transcribe(self, audio_path: Path, language=None, task="transcribe"):
        if not self.model:
            raise Exception("Model not loaded")
        segments, info = self.model.transcribe(str(audio_path), beam_size=5)
        return list(segments), info
""",

    "workers/export_worker.py": """
from PySide6.QtCore import QThread, Signal
import time
from core.models import ProgressEvent, JobResult
from services.export.txt_exporter import TxtExporter
from services.export.srt_exporter import SrtExporter

class ExportWorker(QThread):
    progress_updated = Signal(ProgressEvent)
    completed = Signal(JobResult)
    error_occurred = Signal(Exception)
    
    def __init__(self, transcript_data, settings, mp3_path):
        super().__init__()
        self.transcript_data = transcript_data
        self.settings = settings
        self.mp3_path = mp3_path
        
    def run(self):
        try:
            start_time = time.time()
            self.progress_updated.emit(ProgressEvent("export_writing", "Writing Final Files...", 90, 0, None))
            
            base_path = self.settings.source_file_path
            txt_path = None
            srt_path = None
            
            if "txt" in self.settings.transcript_formats:
                txt_path = base_path.with_name(base_path.stem + "_transcript.txt")
                TxtExporter().write(self.transcript_data, txt_path, self.settings)
                
            if "srt" in self.settings.transcript_formats:
                srt_path = base_path.with_name(base_path.stem + "_subtitles.srt")
                SrtExporter().write(self.transcript_data, srt_path)
                
            self.progress_updated.emit(ProgressEvent("export_writing", "All Done!", 100, time.time() - start_time, None))
            
            result = JobResult(
                mp3_path=self.mp3_path,
                txt_path=txt_path, docx_path=None, srt_path=srt_path,
                transcript_preview_text=self.transcript_data.plain_text[:500],
                processing_time_seconds=time.time() - start_time,
                detected_language=self.transcript_data.detected_language,
                speaker_count=1, word_count=len(self.transcript_data.plain_text.split())
            )
            self.completed.emit(result)
        except Exception as e:
            self.error_occurred.emit(e)
""",

    "services/export/txt_exporter.py": """
from pathlib import Path

class TxtExporter:
    def write(self, transcript, path: Path, settings):
        lines = []
        for seg in transcript.segments:
            text = seg.text.strip()
            if settings.include_timestamps:
                start = self._format_time(seg.start)
                end = self._format_time(seg.end)
                lines.append(f"[{start} --> {end}] {text}")
            else:
                lines.append(text)
        path.write_text("\\n".join(lines), encoding="utf-8")
        
    def _format_time(self, seconds: float) -> str:
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
""",

    "services/export/srt_exporter.py": """
from pathlib import Path

class SrtExporter:
    def write(self, transcript, path: Path):
        blocks = []
        for i, seg in enumerate(transcript.segments, 1):
            blocks.append(str(i))
            blocks.append(f"{self._srt_time(seg.start)} --> {self._srt_time(seg.end)}")
            blocks.append(seg.text.strip())
            blocks.append("")
        path.write_text("\\n".join(blocks), encoding="utf-8")
        
    def _srt_time(self, seconds: float) -> str:
        m, s = divmod(seconds, 60)
        h, m = divmod(int(m), 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02d}:{m:02d}:{int(s):02d},{ms:03d}"
""",

    "ui/main_window.py": """
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QStackedWidget, QMessageBox
from PySide6.QtCore import Qt

from ui.upload_panel import UploadPanel
from ui.options_panel import OptionsPanel
from ui.progress_panel import ProgressPanel
from ui.results_area import ResultsArea
from core.job_manager import JobManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voxa")
        self.setMinimumSize(900, 650)
        
        self.job_manager = JobManager()
        self.job_manager.progress_updated.connect(self._on_progress)
        self.job_manager.completed.connect(self._on_completed)
        self.job_manager.error_occurred.connect(self._on_error)
        
        self._setup_ui()
        
    def _setup_ui(self):
        central_widget = QWidget()
        central_widget.setObjectName("central_widget")
        self.setCentralWidget(central_widget)
        
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setAlignment(Qt.AlignTop)
        self.main_layout.setContentsMargins(50, 50, 50, 50)
        self.main_layout.setSpacing(20)
        
        self._setup_header()
        
        self.state_stack = QStackedWidget()
        self.main_layout.addWidget(self.state_stack)
        
        self.upload_panel = UploadPanel()
        self.options_panel = OptionsPanel()
        self.progress_panel = ProgressPanel()
        self.results_area = ResultsArea()
        
        self.state_stack.addWidget(self.upload_panel)
        self.state_stack.addWidget(self.options_panel)
        self.state_stack.addWidget(self.progress_panel)
        self.state_stack.addWidget(self.results_area)
        
        self.upload_panel.file_dropped.connect(self._on_file_dropped)
        self.options_panel.cancel_job.connect(self._reset_to_upload)
        self.options_panel.start_job.connect(self._start_processing)
        self.results_area.reset_app.connect(self._reset_to_upload)

    def _setup_header(self):
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 20)
        header_layout.setSpacing(5)
        
        title_label = QLabel("Voxa")
        title_label.setStyleSheet("font-size: 42px; font-weight: 900; letter-spacing: 2px;")
        
        subtitle_label = QLabel("Local Media Extraction & Transcription Pipeline")
        subtitle_label.setStyleSheet("font-size: 16px; color: #1DE9B6; font-weight: bold;")
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        self.main_layout.addWidget(header_widget)

    def _on_file_dropped(self, file_path: str):
        self.options_panel.load_file(file_path)
        self.state_stack.setCurrentWidget(self.options_panel)
        
    def _start_processing(self, settings):
        self.state_stack.setCurrentWidget(self.progress_panel)
        self.job_manager.start_job(settings)
        
    def _on_progress(self, event):
        self.progress_panel.update_progress(event)
        
    def _on_completed(self, result):
        self.results_area.display_results(result)
        self.state_stack.setCurrentWidget(self.results_area)
        
    def _on_error(self, error):
        QMessageBox.critical(self, "Error", str(error))
        self._reset_to_upload()
        
    def _reset_to_upload(self):
        self.state_stack.setCurrentWidget(self.upload_panel)
"""
}

def build_full():
    base_dir = r"d:\VOXA"
    for filepath, content in files.items():
        full_path = os.path.join(base_dir, filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")

if __name__ == "__main__":
    build_full()
    print("Full application written successfully.")
