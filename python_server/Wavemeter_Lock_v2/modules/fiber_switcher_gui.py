from qt_compat import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QGroupBox,
    QRadioButton,
    QButtonGroup

)

from drivers.fiber_switcher import Fiber_Switcher, Fiber_Switcher_Simu



class Fiber_Switcher_GUI(QWidget):

    def __init__(self, gui_id, title, simulator = False):
        super().__init__()

        self.gui_id = gui_id

        layout = QHBoxLayout(self)

        layout.addWidget(QLabel("Channel"))
       
        # Exclusive radio button group
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        # Create 8 radio buttons
        self.radio_buttons = {}

        for i in range(1, 9):

            radio = QRadioButton(f"{i}")

            self.button_group.addButton(radio, i)

            layout.addWidget(radio)

            self.radio_buttons[i] = radio

        # Connect selection signal
        self.button_group.buttonClicked.connect(
            self.selection_changed
        )

        ##############################
        # Simulator
        ##############################

        if simulator:

            self.simulator = True

            self.fiber_switcher = Fiber_Switcher_Simu()
            
        else:

            self.fiber_switcher = Fiber_Switcher()

        # init fiber switcher
        self.fiber_switcher.connect()
        
        print(self.fiber_switcher.id())
        
        # init

        self.set_selection(1)
        self.fiber_switcher.setchan(1)

        return


    ######################################################

    def selection_changed(self, button):

        selected_id = self.button_group.id(button)

        #self.result.setText(
        #    f"Selected Option: {selected_id}"
        #)
        
        self.fiber_switcher.setchan(selected_id)
        
        return


    ######################################################
    
    def get_selection(self):

        return self.button_group.checkedId()


    ######################################################
    
    def set_selection(self, option_id):

        button = self.button_group.button(option_id)

        if button:
            button.setChecked(True)


