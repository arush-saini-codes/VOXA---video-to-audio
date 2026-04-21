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
