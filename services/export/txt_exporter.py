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
        path.write_text("\n".join(lines), encoding="utf-8")
        
    def _format_time(self, seconds: float) -> str:
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
