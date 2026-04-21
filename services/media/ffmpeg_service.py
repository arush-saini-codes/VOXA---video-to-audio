import subprocess
from core.errors import FFmpegNotFoundError

class FFmpegService:
    def run_command(self, args: list[str]) -> subprocess.CompletedProcess:
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            
            return subprocess.run(
                args, 
                check=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                startupinfo=startupinfo
            )
        except FileNotFoundError:
            raise FFmpegNotFoundError("FFmpeg not found", "It is not installed or not in PATH", "Install FFmpeg and add to PATH.")
        except subprocess.CalledProcessError as e:
            raise Exception(f"FFmpeg failed: {e.stderr.decode()}")
