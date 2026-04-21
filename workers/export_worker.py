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
