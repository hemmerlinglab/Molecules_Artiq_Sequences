from datetime import datetime

from qt_compat import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QGroupBox,
    QRadioButton,
    QButtonGroup,
    QPlainTextEdit,
    QFont,
    QColor,
    QTextCharFormat
)

class Logger:

    def __init__(self, parent=None):

        self.log_box = QPlainTextEdit(parent)

        self.log_box.setReadOnly(True)
        self.log_box.setMaximumBlockCount(5000)

        self.log_box.setFont(
            QFont("Consolas", 10)
        )

        self.log_box.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: white;
                border: 1px solid #555555;
            }
        """)

    def log(self, message, level="INFO"):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        colors = {
            "INFO": "#00ccff",
            "WARNING": "#ffaa00",
            "ERROR": "#ff4444",
            "SUCCESS": "#00dd77",
            "DEBUG": "#aaaaaa"
        }

        color = colors.get(level.upper(), "white")

        text = f"[{timestamp}] [{level.upper()}] {message}"

        cursor = self.log_box.textCursor()
        cursor.movePosition(cursor.End)

        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))

        cursor.insertText(text + "\n", fmt)

        self.log_box.setTextCursor(cursor)
        self.log_box.ensureCursorVisible()

    def info(self, message):
        self.log(message, "INFO")

    def warning(self, message):
        self.log(message, "WARNING")

    def error(self, message):
        self.log(message, "ERROR")

    def success(self, message):
        self.log(message, "SUCCESS")

    def debug(self, message):
        self.log(message, "DEBUG")

    def clear(self):
        self.log_box.clear()

    def widget(self):
        return self.log_box



