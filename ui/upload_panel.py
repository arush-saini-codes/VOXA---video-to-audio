"""Drop zone + browse button."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog
from PySide6.QtCore import Qt, Signal

from ui.widgets.file_drop_widget import FileDropWidget
from app.constants import SUPPORTED_EXTENSIONS

class UploadPanel(QWidget):
    file_dropped = Signal(str)

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(20)

        # Custom Drop Widget
        self.drop_widget = FileDropWidget()
        self.drop_widget.file_dropped.connect(self._handle_file_dropped)
        layout.addWidget(self.drop_widget)

        # OR label
        self.or_label = QLabel("— OR —")
        self.or_label.setAlignment(Qt.AlignCenter)
        self.or_label.setStyleSheet("color: #888;")
        layout.addWidget(self.or_label)

        # Browse button
        self.browse_btn = QPushButton("Browse Files")
        self.browse_btn.setFixedWidth(150)
        self.browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d7;
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
        """)
        self.browse_btn.clicked.connect(self._browse_files)
        # Center the button
        btn_layout = QVBoxLayout()
        btn_layout.setAlignment(Qt.AlignCenter)
        btn_layout.addWidget(self.browse_btn)
        layout.addLayout(btn_layout)

    def _handle_file_dropped(self, file_path: str):
        # Basic validation
        if any(file_path.lower().endswith(ext) for ext in SUPPORTED_EXTENSIONS):
            self.file_dropped.emit(file_path)
        else:
            print(f"Unsupported file type: {file_path}")

    def _browse_files(self):
        # Create file filter from SUPPORTED_EXTENSIONS
        exts = " ".join([f"*{ext}" for ext in SUPPORTED_EXTENSIONS])
        file_filter = f"Media Files ({exts});;All Files (*)"
        
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Audio/Video File", "", file_filter)
        if file_path:
            self._handle_file_dropped(file_path)
