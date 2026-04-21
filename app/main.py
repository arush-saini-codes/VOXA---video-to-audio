"""
Entry point for Voxa application.
"""
import sys
import os
from pathlib import Path
from PySide6.QtWidgets import QApplication

# Adjust path so we can import from core, ui, etc.
sys.path.append(str(Path(__file__).parent.parent))

from ui.main_window import MainWindow

def apply_stylesheet(app: QApplication):
    theme_path = Path(__file__).parent.parent / "assets" / "themes" / "dark.qss"
    if theme_path.exists():
        with open(theme_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())

def main():
    app = QApplication(sys.argv)
    
    # Optional: apply stylesheet
    apply_stylesheet(app)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
