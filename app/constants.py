"""All string literals, stage names, format lists."""
SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".mp3", ".wav", ".m4a"}
TRANSCRIPT_FORMATS   = ["txt", "docx", "srt"]
WHISPER_MODELS       = ["tiny", "base", "small", "medium", "large-v2", "large-v3"]
LANGUAGES            = {"auto": "Auto Detect", "en": "English", "hi": "Hindi", "fr": "French"}
ACCURACY_MODES       = ["quick", "accurate"]
WAV_SAMPLE_RATE      = 16000
WAV_CHANNELS         = 1
MP3_BITRATE          = "192k"
MAX_FILE_SIZE_GB     = 10
MIN_FREE_DISK_GB     = 2
TEMP_DIR_NAME        = "voxa_temp"
APP_VERSION          = "1.0.0"
