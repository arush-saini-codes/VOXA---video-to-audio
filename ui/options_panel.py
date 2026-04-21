from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QCheckBox, QComboBox
from PySide6.QtCore import Qt, Signal
from core.models import JobSettings
from pathlib import Path

class OptionsPanel(QWidget):
    start_job = Signal(JobSettings)
    cancel_job = Signal()
    
    def __init__(self):
        super().__init__()
        self.file_path = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(30)
        
        self.title_label = QLabel("File loaded: None")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #1DE9B6;")
        self.title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_label)
        
        # Cards container
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        # MP3 Card
        self.mp3_card = QWidget()
        self.mp3_card.setObjectName("card")
        mp3_layout = QVBoxLayout(self.mp3_card)
        self.cb_mp3 = QCheckBox("Extract MP3")
        self.cb_mp3.setChecked(True)
        self.cb_mp3.setStyleSheet("font-size: 18px; font-weight: bold;")
        mp3_desc = QLabel("Save a clean audio copy of the media")
        mp3_desc.setStyleSheet("color: #888; font-size: 13px;")
        mp3_layout.addWidget(self.cb_mp3)
        mp3_layout.addWidget(mp3_desc)
        cards_layout.addWidget(self.mp3_card)
        
        # Transcript Card
        self.txt_card = QWidget()
        self.txt_card.setObjectName("card")
        txt_layout = QVBoxLayout(self.txt_card)
        self.cb_txt = QCheckBox("Generate Transcript")
        self.cb_txt.setChecked(True)
        self.cb_txt.setStyleSheet("font-size: 18px; font-weight: bold;")
        txt_desc = QLabel("AI-powered speech to text (TXT & SRT)")
        txt_desc.setStyleSheet("color: #888; font-size: 13px;")
        
        self.accuracy_combo = QComboBox()
        self.accuracy_combo.addItems(["Quick (Base Model)", "Balanced (Small Model)", "High (Large-v3 Model)"])
        self.accuracy_combo.setCurrentIndex(1) # Balanced default
        self.accuracy_combo.setStyleSheet("padding: 5px; background-color: #2a2a35; border-radius: 4px; color: white;")
        
        self.cb_hinglish = QCheckBox("Optimize for Hinglish (Hindi + English)")
        self.cb_hinglish.setStyleSheet("font-size: 14px; color: #ccc;")
        
        txt_layout.addWidget(self.cb_txt)
        txt_layout.addWidget(txt_desc)
        txt_layout.addSpacing(10)
        txt_layout.addWidget(QLabel("Accuracy:"))
        txt_layout.addWidget(self.accuracy_combo)
        txt_layout.addSpacing(5)
        txt_layout.addWidget(self.cb_hinglish)
        cards_layout.addWidget(self.txt_card)
        
        layout.addLayout(cards_layout)
        
        # Actions
        action_layout = QHBoxLayout()
        self.btn_back = QPushButton("Go Back")
        self.btn_back.setStyleSheet("background: #2a2a35; color: white;")
        self.btn_back.clicked.connect(self.cancel_job.emit)
        
        self.btn_start = QPushButton("Start Processing")
        self.btn_start.clicked.connect(self._on_start)
        
        action_layout.addWidget(self.btn_back)
        action_layout.addWidget(self.btn_start)
        layout.addLayout(action_layout)

    def load_file(self, file_path: str):
        self.file_path = Path(file_path)
        self.title_label.setText(f"Loaded: {self.file_path.name}")

    def _on_start(self):
        accuracy_mapping = {
            "Quick (Base Model)": "quick",
            "Balanced (Small Model)": "balanced",
            "High (Large-v3 Model)": "high"
        }
        accuracy = accuracy_mapping.get(self.accuracy_combo.currentText(), "balanced")
        
        initial_prompt = None
        if self.cb_hinglish.isChecked():
            initial_prompt = "The following is a meeting conversation in Hinglish (a mixture of Hindi and English words)."
            
        settings = JobSettings(
            source_file_path=self.file_path,
            output_directory=self.file_path.parent,
            export_mp3=self.cb_mp3.isChecked(),
            export_transcript=self.cb_txt.isChecked(),
            transcript_formats=["txt", "srt"],
            include_timestamps=True,
            include_speakers=False,
            language_mode="auto",
            accuracy_mode=accuracy,
            initial_prompt=initial_prompt
        )
        self.start_job.emit(settings)
