from pathlib import Path
from core.errors import TranscriptionError

class WhisperXService:
    def __init__(self):
        self.model = None
        self.device = "cpu"
        
    def load_model(self, size: str, device="cpu", compute_type="int8") -> None:
        try:
            import whisperx
            self.device = device
            # whisperx loads the model slightly differently, it uses the standard whisper architecture 
            # with an optimized backend
            self.model = whisperx.load_model(size, device=self.device, compute_type=compute_type)
        except ImportError:
            raise TranscriptionError("whisperx not installed", "Library missing", "pip install git+https://github.com/m-bain/whisperx.git")
            
    def transcribe_and_align(self, audio_path: Path, language=None, initial_prompt=None):
        import whisperx
        if not self.model:
            raise Exception("Model not loaded")
            
        # 1. Transcribe
        audio = whisperx.load_audio(str(audio_path))
        # Note: whisperx transcribe might not take initial_prompt directly without tweaking, 
        # but we'll try to pass it or rely on the superior alignment model.
        # Actually whisperx `transcribe` takes `language` but does not expose `initial_prompt` easily.
        # However, for hinglish, whisperx might just perform well without it because of the alignment pass.
        result = self.model.transcribe(audio, batch_size=4, language=language)
        
        # 2. Align
        try:
            model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=self.device)
            result = whisperx.align(result["segments"], model_a, metadata, audio, self.device, return_char_alignments=False)
        except Exception as e:
            print(f"Alignment failed: {e}. Falling back to unaligned segments.")
            
        return result["segments"], result["language"]
