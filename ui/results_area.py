from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QPushButton, QTextEdit
from PySide6.QtCore import Qt, Signal
import os

class ResultsArea(QWidget):
    reset_app = Signal()
    
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.header = QLabel("Processing Complete ✨")
        self.header.setStyleSheet("font-size: 28px; font-weight: bold; color: #1DE9B6;")
        layout.addWidget(self.header)
        
        self.tabs = QTabWidget()
        self.transcript_tab = QWidget()
        self.audio_tab = QWidget()
        
        # Transcript viewer
        t_layout = QVBoxLayout(self.transcript_tab)
        self.transcript_text = QTextEdit()
        self.transcript_text.setReadOnly(True)
        self.transcript_text.setPlaceholderText("No transcript generated.")
        t_layout.addWidget(self.transcript_text)
        
        # Audio tab
        a_layout = QVBoxLayout(self.audio_tab)
        self.audio_text = QLabel("MP3 extracted successfully.\nCheck your output folder.")
        self.audio_text.setStyleSheet("font-size: 16px; color: #ccc;")
        self.audio_text.setAlignment(Qt.AlignCenter)
        a_layout.addWidget(self.audio_text)
        
        self.tabs.addTab(self.transcript_tab, "Transcript")
        self.tabs.addTab(self.audio_tab, "Audio")
        layout.addWidget(self.tabs)
        
        # Action row
        action_layout = QHBoxLayout()
        self.btn_open_folder = QPushButton("Open Output Folder")
        self.btn_open_folder.clicked.connect(self._open_folder)
        
        self.btn_new = QPushButton("Process Another File")
        self.btn_new.setStyleSheet("background: #2a2a35; color: white;")
        self.btn_new.clicked.connect(self.reset_app.emit)
        
        action_layout.addWidget(self.btn_open_folder)
        action_layout.addWidget(self.btn_new)
        layout.addLayout(action_layout)
        
        self.output_dir = None

    def display_results(self, result):
        if result.txt_path:
            with open(result.txt_path, 'r', encoding='utf-8') as f:
                self.transcript_text.setText(f.read())
            self.output_dir = str(result.txt_path.parent)
        elif result.mp3_path:
            self.output_dir = str(result.mp3_path.parent)
            
    def _open_folder(self):
        if self.output_dir and os.path.exists(self.output_dir):
            os.startfile(self.output_dir)
