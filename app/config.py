"""Runtime config object."""
from dataclasses import dataclass
from pathlib import Path

@dataclass
class AppConfig:
    ffmpeg_path: str
    model_size: str
    temp_dir: Path
    default_output_mode: str
    theme: str
    language: str
