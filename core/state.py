"""AppState enum + StateManager (observable)."""
from enum import Enum

class AppState(Enum):
    IDLE         = "idle"
    FILE_LOADED  = "file_loaded"
    PROCESSING   = "processing"
    COMPLETED    = "completed"
    ERROR        = "error"
    CANCELLED    = "cancelled"
