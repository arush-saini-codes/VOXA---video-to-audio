"""Pydantic/dataclass models."""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

@dataclass
class JobSettings:
    source_file_path: Path
    output_directory: Path
    export_mp3: bool
    export_transcript: bool
    transcript_formats: list[str]
    include_timestamps: bool
    include_speakers: bool
    language_mode: str
    accuracy_mode: str
    initial_prompt: Optional[str] = None

@dataclass
class JobResult:
    mp3_path: Optional[Path]
    txt_path: Optional[Path]
    docx_path: Optional[Path]
    srt_path: Optional[Path]
    transcript_preview_text: str
    processing_time_seconds: float
    detected_language: str
    speaker_count: int
    word_count: int

@dataclass
class WordToken:
    word: str
    start: float
    end: float
    probability: float

@dataclass
class TranscriptSegment:
    start: float
    end: float
    text: str
    speaker: Optional[str]
    words: Optional[list[WordToken]]
    confidence: Optional[float]

@dataclass
class TranscriptData:
    segments: list[TranscriptSegment]
    detected_language: str
    duration_seconds: float
    speaker_count: int
    plain_text: str
    formatted_srt: str

@dataclass
class ProgressEvent:
    stage: str # Enum reference
    stage_label: str
    percent: int
    elapsed_seconds: float
    estimated_remaining: Optional[float]
