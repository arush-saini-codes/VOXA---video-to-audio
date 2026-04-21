from PySide6.QtCore import QThread, Signal
import time
from core.models import ProgressEvent, TranscriptData, TranscriptSegment
from services.transcription.whisperx_service import WhisperXService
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
        self.whisperx = WhisperXService()
        
    def run(self):
        try:
            start_time = time.time()
            self.progress_updated.emit(ProgressEvent("transcribing", "Loading AI Model into Memory...", 30, time.time() - start_time, None))
            
            model_map = {
                "quick": "base",
                "balanced": "small",
                "high": "large-v3"
            }
            model_size = model_map.get(self.settings.accuracy_mode, "small")
            self.whisperx.load_model(model_size)
            
            self.progress_updated.emit(ProgressEvent("transcribing", "Transcribing and Aligning Audio...", 40, time.time() - start_time, None))
            
            # Transcribe and Align
            raw_segments, language = self.whisperx.transcribe_and_align(
                self.wav_path,
                initial_prompt=self.settings.initial_prompt
            )
            
            segments = []
            for i, seg in enumerate(raw_segments):
                # Fake progress based on a fixed ratio since duration isn't cleanly returned
                prog = min(90, 40 + int((i / max(1, len(raw_segments))) * 50))
                self.progress_updated.emit(ProgressEvent("transcribing", f"Processing Segments... ({i}/{len(raw_segments)})", prog, time.time() - start_time, None))
                
                segments.append(TranscriptSegment(
                    start=seg.get("start", 0.0), 
                    end=seg.get("end", 0.0), 
                    text=seg.get("text", ""), 
                    speaker=None, words=None, confidence=None
                ))
                
            t_data = TranscriptData(
                segments=segments,
                detected_language=language,
                duration_seconds=segments[-1].end if segments else 0,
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
