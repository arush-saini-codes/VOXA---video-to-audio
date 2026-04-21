import os
from faster_whisper import WhisperModel

def test_transcription():
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    
    mp3_path = r"C:\Users\arush\Videos\2026-03-24 22-38-26(1)_voxa.mp3"
    
    if not os.path.exists(mp3_path):
        print(f"File not found: {mp3_path}")
        # Try local folder
        mp3_path = r"D:\VOXA\2026-03-24 22-38-26(1)_voxa.mp3"
        if not os.path.exists(mp3_path):
            print("No test file found.")
            return

    print("Transcribing with large-v3 and Hinglish prompt...")
    segments, info = model.transcribe(
        mp3_path, 
        beam_size=5,
        initial_prompt="The following is a meeting conversation in Hinglish (a mixture of Hindi and English words).",
        condition_on_previous_text=False,
        vad_filter=True
    )
    
    with open("test_transcript.txt", "w", encoding="utf-8") as f:
        for seg in segments:
            line = f"[{seg.start:.2f} - {seg.end:.2f}] {seg.text}"
            print(line)
            f.write(line + "\n")
            
if __name__ == "__main__":
    test_transcription()
