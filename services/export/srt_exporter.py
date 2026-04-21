from pathlib import Path

class SrtExporter:
    def write(self, transcript, path: Path):
        blocks = []
        for i, seg in enumerate(transcript.segments, 1):
            blocks.append(str(i))
            blocks.append(f"{self._srt_time(seg.start)} --> {self._srt_time(seg.end)}")
            blocks.append(seg.text.strip())
            blocks.append("")
        path.write_text("\n".join(blocks), encoding="utf-8")
        
    def _srt_time(self, seconds: float) -> str:
        m, s = divmod(seconds, 60)
        h, m = divmod(int(m), 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02d}:{m:02d}:{int(s):02d},{ms:03d}"
