from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QStackedWidget, QMessageBox
from PySide6.QtCore import Qt

from ui.upload_panel import UploadPanel
from ui.options_panel import OptionsPanel
from ui.progress_panel import ProgressPanel
from ui.results_area import ResultsArea
from core.job_manager import JobManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voxa")
        self.setMinimumSize(900, 650)
        
        self.job_manager = JobManager()
        self.job_manager.progress_updated.connect(self._on_progress)
        self.job_manager.completed.connect(self._on_completed)
        self.job_manager.error_occurred.connect(self._on_error)
        
        self._setup_ui()
        
    def _setup_ui(self):
        central_widget = QWidget()
        central_widget.setObjectName("central_widget")
        self.setCentralWidget(central_widget)
        
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setAlignment(Qt.AlignTop)
        self.main_layout.setContentsMargins(50, 50, 50, 50)
        self.main_layout.setSpacing(20)
        
        self._setup_header()
        
        self.state_stack = QStackedWidget()
        self.main_layout.addWidget(self.state_stack)
        
        self.upload_panel = UploadPanel()
        self.options_panel = OptionsPanel()
        self.progress_panel = ProgressPanel()
        self.results_area = ResultsArea()
        
        self.state_stack.addWidget(self.upload_panel)
        self.state_stack.addWidget(self.options_panel)
        self.state_stack.addWidget(self.progress_panel)
        self.state_stack.addWidget(self.results_area)
        
        self.upload_panel.file_dropped.connect(self._on_file_dropped)
        self.options_panel.cancel_job.connect(self._reset_to_upload)
        self.options_panel.start_job.connect(self._start_processing)
        self.results_area.reset_app.connect(self._reset_to_upload)

    def _setup_header(self):
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 20)
        header_layout.setSpacing(5)
        
        title_label = QLabel("Voxa")
        title_label.setStyleSheet("font-size: 42px; font-weight: 900; letter-spacing: 2px;")
        
        subtitle_label = QLabel("Local Media Extraction & Transcription Pipeline")
        subtitle_label.setStyleSheet("font-size: 16px; color: #1DE9B6; font-weight: bold;")
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        self.main_layout.addWidget(header_widget)

    def _on_file_dropped(self, file_path: str):
        self.options_panel.load_file(file_path)
        self.state_stack.setCurrentWidget(self.options_panel)
        
    def _start_processing(self, settings):
        self.state_stack.setCurrentWidget(self.progress_panel)
        self.job_manager.start_job(settings)
        
    def _on_progress(self, event):
        self.progress_panel.update_progress(event)
        
    def _on_completed(self, result):
        self.results_area.display_results(result)
        self.state_stack.setCurrentWidget(self.results_area)
        
    def _on_error(self, error):
        QMessageBox.critical(self, "Error", str(error))
        self._reset_to_upload()
        
    def _reset_to_upload(self):
        self.state_stack.setCurrentWidget(self.upload_panel)
