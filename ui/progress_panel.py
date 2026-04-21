from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar
from PySide6.QtCore import Qt

class ProgressPanel(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(25)
        
        self.stage_label = QLabel("Initializing pipeline...")
        self.stage_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #E0E0E0;")
        self.stage_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.stage_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumWidth(500)
        layout.addWidget(self.progress_bar)
        
        self.detail_label = QLabel("Please wait. Intensive AI operations may take a while.")
        self.detail_label.setStyleSheet("color: #888; font-size: 14px;")
        self.detail_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.detail_label)

    def update_progress(self, event):
        self.stage_label.setText(event.stage_label)
        self.progress_bar.setValue(event.percent)
        self.detail_label.setText(f"Elapsed: {int(event.elapsed_seconds)}s")
