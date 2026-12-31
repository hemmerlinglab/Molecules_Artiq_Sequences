
import sys
import time
import numpy as np
import pyqtgraph as pg

from qt_compat import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QGroupBox,
    QTimer,
    QDoubleValidator,
    QCheckBox
)

class PID_GUI(QWidget):

    def __init__(self, gui_id, title, simulator = False):

        super().__init__()

        self.gui_id = gui_id
        self.title  = title
        self.setWindowTitle(title)
        self.resize(850, 550)

        # PID parameters
        self.setpoint   = 0.0
        self.P          = 1.0
        self.I          = 0.0
        self.sign       = 1
        self.status     = 0

        # Plot data
        self.time_data      = []
        self.output_data    = []
        self.error_data     = []

        self.start_time = time.monotonic()

        self.max_points = 500


        self.create_gui()

        #######################################
        # Update timer
        #######################################
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_plot)
        self.timer.start(50)  # 20 Hz

    # --------------------------------------------------
    # GUI construction
    # --------------------------------------------------

    def create_gui(self):

        main_layout = QVBoxLayout(self)
        
        main_layout.addWidget(QLabel(self.title))

       
        # ----------------------------------------------
        # PID settings
        # ----------------------------------------------

        settings_group  = QGroupBox("PID Settings")
        settings_layout = QGridLayout()

        validator = QDoubleValidator(0.0, 1000.0, 2)

        # Setpoint
        settings_layout.addWidget(QLabel("Setpoint:"), 0, 0)

        self.setpoint_input = QLineEdit("0.0")
        self.setpoint_input.setValidator(validator)
        settings_layout.addWidget(self.setpoint_input, 0, 1)

        # Proportional gain
        settings_layout.addWidget(QLabel("P Gain:"), 1, 0)

        self.p_input = QLineEdit("1.0")
        self.p_input.setValidator(validator)
        settings_layout.addWidget(self.p_input, 1, 1)

        # Integral gain
        settings_layout.addWidget(QLabel("I Gain:"), 2, 0)

        self.i_input = QLineEdit("0.0")
        self.i_input.setValidator(validator)
        settings_layout.addWidget(self.i_input, 2, 1)

        # PID on/off
        settings_layout.addWidget(QLabel("PID On"), 0, 3)
        self.pid_status = QCheckBox()
        settings_layout.addWidget(self.pid_status, 0, 4)
       
        # PID sign
        settings_layout.addWidget(QLabel("Sign"), 1, 3)
        self.pid_sign = QCheckBox()
        settings_layout.addWidget(self.pid_sign, 1, 4)

        ## Apply button
        #self.apply_button = QPushButton("Apply Settings")
        
        # Connect all changes to the same callback

        self.pid_sign.toggled.connect(self.apply_settings)
        self.pid_status.toggled.connect(self.apply_settings)
        self.setpoint_input.editingFinished.connect(self.apply_settings)
        self.p_input.editingFinished.connect(self.apply_settings)
        self.i_input.editingFinished.connect(self.apply_settings)

        #settings_layout.addWidget(self.apply_button, 3, 0, 1, 2)

        settings_group.setLayout(settings_layout)

        main_layout.addWidget(settings_group)

        # ----------------------------------------------
        # Output display
        # ----------------------------------------------

        output_layout = QHBoxLayout()

        output_layout.addWidget(QLabel("PID Output:"))

        self.output_display = QLineEdit("0.000")
        self.output_display.setReadOnly(True)
        self.output_display.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        output_layout.addWidget(self.output_display)

        main_layout.addLayout(output_layout)

        ## ----------------------------------------------
        ## Plot
        ## ----------------------------------------------
        #
        #self.plot = pg.PlotWidget()
        #
        #self.plot.setBackground("w")
        #self.plot.setTitle("PID Response", color="k", size="14pt")
        #
        #self.plot.setLabel("left", "Value")
        #self.plot.setLabel("bottom", "Time", units="s")
        #
        #self.plot.showGrid(x=True, y=True, alpha=0.3)
        #
        ## Current measured value (blue solid line)
        #self.current_curve = self.plot.plot(
        #    pen  = pg.mkPen(color="b", width=2),
        #    name = "Current Value"
        #)
        #
        ## Setpoint (red dashed horizontal line)
        #self.setpoint_line = pg.InfiniteLine(
        #    pos=self.setpoint,
        #    angle=0,
        #    pen=pg.mkPen(color="r", width=2, style=pg.QtCore.Qt.PenStyle.DashLine),
        #    labelOpts={
        #        "position": 0.9,
        #        "color": "r",
        #        "fill": (255, 255, 255, 150)
        #    }
        #)
        #
        #self.plot.addItem(self.setpoint_line)
        #
        #main_layout.addWidget(self.plot)

        # ----------------------------------------------
        # Plot with two Y axes
        # ----------------------------------------------
        
        self.plot = pg.PlotWidget()
        
        self.plot.setBackground("w")
        #self.plot.setTitle("PID Response", color="k", size="14pt")
        
        # Main (left) axis
        self.plot.setLabel("left", "PID Output", units="")
        self.plot.setLabel("bottom", "Time", units="s")
        
        self.plot.showGrid(x=True, y=True, alpha=0.3)
        
        # PID output curve (left axis)
        self.output_curve = self.plot.plot(
            pen=pg.mkPen(color="b", width=2),
            name="PID Output"
        )
        
        # Setpoint line (left axis)
        self.setpoint_line = pg.InfiniteLine(
            pos=self.setpoint,
            angle=0,
            pen=pg.mkPen(
                color="b",
                width=1,
                style=pg.QtCore.Qt.PenStyle.DashLine
            )
        )
        
        self.plot.addItem(self.setpoint_line)
        
        # ----------------------------------------------
        # Secondary Y axis (right)
        # ----------------------------------------------
        
        self.plot.showAxis("right")
        
        self.plot.setLabel(
            "right",
            "PID Error",
            color="r"
        )
        
        # Create secondary ViewBox
        self.error_view = pg.ViewBox()
        
        # Add secondary ViewBox to the graphics layout
        self.plot.scene().addItem(self.error_view)
        
        # Link X axis to main plot
        self.error_view.setXLink(self.plot)
        
        # Link secondary ViewBox geometry to main ViewBox
        self.plot.getPlotItem().getViewBox().sigResized.connect(
            self.update_error_view
        )
        
        # Error curve (right axis)
        self.error_curve = pg.PlotCurveItem(
            pen=pg.mkPen(color="r", width=2)
        )
        
        self.error_view.addItem(self.error_curve)
        
        # Add plot to layout
        main_layout.addWidget(self.plot)

    def update_error_view(self):
    
        self.error_view.setGeometry(
            self.plot.getPlotItem().getViewBox().sceneBoundingRect()
        )
    
        self.error_view.linkedViewChanged(
            self.plot.getPlotItem().getViewBox(),
            self.error_view.XAxis
        )

    # --------------------------------------------------
    # Apply PID settings
    # --------------------------------------------------

    def apply_settings(self):

        self.setpoint = float(self.setpoint_input.text())
        self.P = float(self.p_input.text())
        self.I = float(self.i_input.text())
        self.sign = 1 if self.pid_sign.isChecked() == True else -1
        self.status = float(self.pid_status.isChecked()) 
    
        # Update setpoint line
        self.setpoint_line.setValue(self.setpoint)
    
        #print("PID settings updated:")
        #print("Setpoint:", self.setpoint)
        #print("P:", self.P)
        #print("I:", self.I)

#        def apply_settings(self):
#
#    self.setpoint = float(self.setpoint_input.text())
#    self.P = float(self.p_input.text())
#    self.I = float(self.i_input.text())
#
#    self.pid_controller.set_setpoint(self.setpoint)
#    self.pid_controller.set_kp(self.P)
#    self.pid_controller.set_ki(self.I)

    # --------------------------------------------------
    # Get PID output
    # --------------------------------------------------

    def get_output(self):

        # Replace this function with your actual PID
        # controller output.
        # replace with  return self.pid_controller.output

        t = time.monotonic() - self.start_time

        output = (
            self.setpoint
            + self.P * np.sin(t)
            + self.I * np.cos(t * 0.5)
        )

        return self.sign * output * self.status

    def get_output(self):
    
        t = time.monotonic() - self.start_time
    
        # Simulated process variable
        measured_value = 0.5 * np.sin(t * 0.5)
    
        # PID error
        error = self.setpoint - measured_value
    
        # Simulated PID output
        output = (
            self.P * error
            + self.I * np.cos(t * 0.5)
        )
    
        return self.sign * output * self.status, error
    
    # --------------------------------------------------
    # Update GUI and plot
    # --------------------------------------------------

    def update_plot(self):

        # Get PID output and error
        output, error = self.get_output()

        # Update numerical display
        self.output_display.setText(f"{output:.3f}")

        # Store data
        t = time.monotonic() - self.start_time

        self.time_data.append(t)
        self.output_data.append(output)
        self.error_data.append(error)

        # Limit stored data
        if len(self.time_data) > self.max_points:

            self.time_data.pop(0)
            self.output_data.pop(0)
            self.error_data.pop(0)

        # Update PID output (left axis)
        self.output_curve.setData(
            self.time_data,
            self.output_data
        )

        # Update PID error (right axis)
        self.error_curve.setData(
            self.time_data,
            self.error_data
        )

        # Scroll graph
        if self.time_data:

            self.plot.setXRange(
                max(0, t - 10),
                t,
                padding=0
            )

# ------------------------------------------------------
# Run application
# ------------------------------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = PID_GUI()
    window.show()

    sys.exit(app.exec())

