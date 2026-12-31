import sys

from qt_compat import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QTabWidget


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
       
        # Create tab widget
        self.tabs = QTabWidget()

        # Create tabs
        self.tab_laser_lock = QWidget()
        self.tab_settings   = QWidget()

        # Add tabs
        self.tabs.addTab(self.tab_laser_lock, "Laser locks")
        self.tabs.addTab(self.tab_settings, "Settings")
        

        ###########################
        # Simulator mode
        ###########################

        self.simulator = True
        
        ###########################
        # Load GUIs
        ###########################

        self.load_gui(Fiber_Switcher_GUI, 'fiber_switcher', 'Fiber Switcher')
        self.load_gui(PID_GUI, 'pid0', 'PID 0')
        self.load_gui(PID_GUI, 'pid1', 'PID 1')

        # layout

        self.main_layout.addWidget(self.tabs)
        

        self.layout_laser_lock = QVBoxLayout(self.tab_laser_lock)

        self.layout_laser_lock.addWidget(self.guis['fiber_switcher'])
        
        self.layout_laser_lock_bottom = QHBoxLayout()
        
        self.layout_laser_lock_bottom.addWidget(self.guis['pid0'])
        self.layout_laser_lock_bottom.addWidget(self.guis['pid1'])

        #self.main_layout.addLayout(self.bottom_layout)

        return

    #############################################################

    def load_gui(self, gui_type, gui_id, gui_title):

        gui = gui_type(gui_id, gui_title, simulator = self.simulator)

        self.guis[gui_id] = gui

        return
    
    #############################################################


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainGUI()
    window.show()

    sys.exit(app.exec())

