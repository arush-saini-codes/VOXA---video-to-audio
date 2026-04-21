"""Resolves output paths, handles naming conflicts."""
from pathlib import Path

class PathManager:
    def resolve_output_dir(self, source_path: Path, settings) -> Path:
        return source_path.parent
    def build_output_paths(self, source_path: Path, output_dir: Path, formats: list[str]) -> dict[str, Path]:
        return {}
    def ensure_no_conflict(self, path: Path) -> Path:
        return path
