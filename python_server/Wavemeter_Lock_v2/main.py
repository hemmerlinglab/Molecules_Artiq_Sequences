import sys

from qt_compat import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QTabWidget, QPlainTextEdit

# logger
from modules.logger import Logger

# simulators
from modules.fiber_switcher_gui import Fiber_Switcher_GUI

from modules.pid_gui import PID_GUI

from simulators.laser import LaserSimulator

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
        self.tab_logs       = QWidget()

        # Add tabs
        self.tabs.addTab(self.tab_laser_lock, "Laser locks")
        self.tabs.addTab(self.tab_settings, "Settings")
        self.tabs.addTab(self.tab_logs, "Logs")

        ###########################
        # Simulator mode
        ###########################

        self.simulator = True
 
        ###########################
        # Load Logger
        ###########################

        self.logger = Logger()

        ###########################
        # Load GUIs
        ###########################

        self.load_gui(Fiber_Switcher_GUI, 'fiber_switcher', 'Fiber Switcher')
        self.load_gui(PID_GUI, 'pid0', 'PID 0')
        self.load_gui(PID_GUI, 'pid1', 'PID 1')

        ############################################
        # Loading drivers
        ############################################

        if self.simulator:
            self.logger.info('Running in simulator mode ...')

            self.laser0 = LaserSimulator(
                        f0=2000,
                        sampling_rate=100,
                        white_noise_std=1e6,
                        random_walk_std=1e4,
                        linear_drift=1e4,
                        sin_drift_amplitude=5e6,
                        sin_drift_frequency=0.01
                    )

            self.laser0.start()

            self.laser1 = LaserSimulator(
                        f0=3000,
                        sampling_rate=100,
                        white_noise_std=10e6,
                        random_walk_std=10e4,
                        linear_drift=1e4,
                        sin_drift_amplitude=5e6,
                        sin_drift_frequency=0.01
                    )

            self.laser1.start()

            self.guis['pid0'].add_laser_simu(self.laser0)
            self.guis['pid1'].add_laser_simu(self.laser1)

        ############################################
        # Tab layout
        ############################################

        self.main_layout.addWidget(self.tabs)
        
        ############################################
        # Laser Lock Tab Layout
        ############################################

        self.layout_laser_lock = QVBoxLayout(self.tab_laser_lock)

        self.layout_laser_lock.addWidget(self.guis['fiber_switcher'])
        
        self.layout_laser_lock_bottom = QHBoxLayout()
        
        self.layout_laser_lock_bottom.addWidget(self.guis['pid0'])
        self.layout_laser_lock_bottom.addWidget(self.guis['pid1'])

        self.layout_laser_lock.addLayout(self.layout_laser_lock_bottom)

        ############################################
        # Logger Layout
        ############################################

        self.layout_logger = QVBoxLayout(self.tab_logs)

        self.layout_logger.addWidget(self.logger.widget())
       
        return

    #############################################################

    def load_gui(self, gui_type, gui_id, gui_title, extra = None):

        gui = gui_type(gui_id, gui_title, simulator = self.simulator)

        self.guis[gui_id] = gui

        return
    
    #############################################################


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainGUI()
    window.show()

    sys.exit(app.exec())

