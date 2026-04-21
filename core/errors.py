"""All custom exception types."""

class VoxaError(Exception):
    def __init__(self, message: str, reason: str, suggestion: str):
        self.message = message
        self.reason = reason
        self.suggestion = suggestion
        super().__init__(self.message)

class FFmpegNotFoundError(VoxaError): pass
class UnsupportedFormatError(VoxaError): pass
class ModelLoadError(VoxaError): pass
class TranscriptionError(VoxaError): pass
class InsufficientDiskSpaceError(VoxaError): pass
class ExportPermissionError(VoxaError): pass
class UserCancelledError(VoxaError): pass
