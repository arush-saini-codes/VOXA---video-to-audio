"""Defines pipeline stages and weights."""
from enum import Enum

class PipelineStage(Enum):
    FILE_VALIDATION = "file_validation"
    AUDIO_EXTRACTION = "audio_extraction"
    AUDIO_PREPROCESSING = "audio_preprocessing"
    TRANSCRIBING = "transcribing"
    ALIGNMENT = "alignment"
    SPEAKER_LABELING = "speaker_labeling"
    EXPORT_WRITING = "export_writing"

STAGE_WEIGHTS = {
    PipelineStage.FILE_VALIDATION:     5,
    PipelineStage.AUDIO_EXTRACTION:   20,
    PipelineStage.AUDIO_PREPROCESSING: 10,
    PipelineStage.TRANSCRIBING:        40,
    PipelineStage.ALIGNMENT:           10,
    PipelineStage.SPEAKER_LABELING:     5,
    PipelineStage.EXPORT_WRITING:       10,
}
