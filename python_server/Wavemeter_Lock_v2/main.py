import sys

from qt_compat import QApplication, QMainWindow, QWidget, QVBoxLayout

from modules.fiber_switcher_gui import Fiber_Switcher_GUI

# simulators
from modules.fiber_switcher_gui import Fiber_Switcher_GUI

class MainGUI(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Main Application")
        self.resize(800, 600)

        # Store GUI instances by unique ID
        self.guis = {}
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main vertical layout
        self.main_layout = QVBoxLayout(central_widget)

       
        ###########################
        # Simulator mode
        ###########################

        self.simulator = True
        

        # Load GUIs        
        self.add_gui(Fiber_Switcher_GUI, 'fiber_switcher', 'Fiber Switcher')

        # Add GUIs vertically
        #main_layout.addWidget(self.fiber_switcher_gui)

        # ADD SIMULATION MODE

        return

    #############################################################

    def add_gui(self, gui_type, gui_id, gui_title):

        gui = gui_type(gui_id, gui_title, simulator = self.simulator)

        self.guis[gui_id] = gui

        self.main_layout.addWidget(gui)

        return
    
    #############################################################


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainGUI()
    window.show()

    sys.exit(app.exec())

