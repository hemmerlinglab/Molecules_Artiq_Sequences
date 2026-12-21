
try:
    from PyQt6.QtWidgets import (
        QApplication,
        QMainWindow,
        QWidget,
        QHBoxLayout,
        QVBoxLayout,
        QLabel,
        QPushButton,
        QGroupBox,
        QRadioButton,
        QButtonGroup
    )

    QT_VERSION = 6

except ImportError:

    from PyQt5.QtWidgets import (
        QApplication,
        QMainWindow,
        QWidget,
        QHBoxLayout,
        QVBoxLayout,
        QLabel,
        QPushButton,
        QGroupBox,
        QRadioButton,
        QButtonGroup
    )

    QT_VERSION = 5



