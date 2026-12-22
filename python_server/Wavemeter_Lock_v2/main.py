import sys

from qt_compat import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout


# simulators
from modules.fiber_switcher_gui import Fiber_Switcher_GUI

from modules.pid_gui import PID_GUI

class MainGUI(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Main Application")
        self.resize(800, 600)

        # Store GUI instances by unique ID
        self.guis = {}
        
        # Central widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        #self.central_widget.setStyleSheet(
        #    "background-color: lightblue;"
        #)
        

        # Main vertical layout
        self.main_layout = QVBoxLayout(self.central_widget)
       
        ###########################
        # Simulator mode
        ###########################

        self.simulator = True
        
        ###########################
        # Load GUIs
        ###########################

        self.add_gui(Fiber_Switcher_GUI, 'fiber_switcher', 'Fiber Switcher')
        self.add_gui(PID_GUI, 'pid0', 'PID 0')
        self.add_gui(PID_GUI, 'pid1', 'PID 1')

        # layout
        
        self.bottom_layout = QHBoxLayout()

        self.main_layout.addWidget(self.guis['fiber_switcher'])

        #self.main_layout.addWidget(self.pid_layout)

        self.bottom_layout.addWidget(self.guis['pid0'])
        
        self.bottom_layout.addWidget(self.guis['pid1'])

        self.main_layout.addLayout(self.bottom_layout)

        return

    #############################################################

    def add_gui(self, gui_type, gui_id, gui_title):

        gui = gui_type(gui_id, gui_title, simulator = self.simulator)

        self.guis[gui_id] = gui

        #self.main_layout.addWidget(gui)

        return
    
    #############################################################


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainGUI()
    window.show()

    sys.exit(app.exec())

