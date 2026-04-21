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
