"""Reads duration, codec, bitrate via ffprobe."""
from pathlib import Path

class MediaInfo:
    pass

class MediaProbe:
    def probe(self, file_path: Path) -> MediaInfo:
        return MediaInfo()
