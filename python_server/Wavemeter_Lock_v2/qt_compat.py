try:
    from PyQt6.QtWidgets import (
            QApplication,
            QMainWindow,
            QWidget,
            QHBoxLayout,
            QVBoxLayout,
            QGridLayout,
            QLabel,
            QLineEdit,
            QPushButton,
            QGroupBox,
            QRadioButton,
            QButtonGroup,
            QCheckBox,
            QTabWidget,
            QPlainTextEdit,
            )

    from PyQt6.QtCore import QTimer
    from PyQt6.QtGui import QFont, QDoubleValidator, QColor, QTextCharFormat

    QT_VERSION = 6

except ImportError:

    from PyQt5.QtWidgets import (
            QApplication,
            QMainWindow,
            QWidget,
            QHBoxLayout,
            QVBoxLayout,
            QGridLayout,
            QLineEdit,
            QLabel,
            QPushButton,
            QGroupBox,
            QRadioButton,
            QButtonGroup,
            QCheckBox,
            QTabWidget,
            QPlainTextEdit,
                        )

    from PyQt5.QtCore import QTimer
    from PyQt5.QtGui import QFont, QDoubleValidator, QColor, QTextCharFormat


    QT_VERSION = 5


