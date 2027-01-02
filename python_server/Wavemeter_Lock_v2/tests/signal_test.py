from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import *

class SubGUI(QWidget):
    value_changed = pyqtSignal(int)

    def __init__(self):
        super().__init__()

        self.button = QPushButton("Send Value")
        self.button.clicked.connect(self.send_value)

    def send_value(self):
        self.value_changed.emit(42)


class MainGUI(QMainWindow):
    def __init__(self):
        super().__init__()

        self.sub_gui = SubGUI()

        self.sub_gui.value_changed.connect(self.receive_value)

    def receive_value(self, value):
        print("Received:", value)
