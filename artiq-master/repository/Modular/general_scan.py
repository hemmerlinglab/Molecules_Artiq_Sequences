# use 'artiq-run' command
from artiq.experiment import *

import os
import sys
import time

sys.path.append("/home/molecules/software/Molecules_Artiq_Sequences/artiq-master/repository/helper_functions")

import numpy as np

from my_build_functions   import my_build
from my_prepare_functions import my_prepare
from my_analyze_functions import my_analyze
from my_run_functions     import my_run
from my_build_functions   import my_setattr
from my_instrument_functions import set_single_laser

###################################################################################
# Experiment
###################################################################################

class General_Scan(EnvExperiment):


    ##############################################################

    def build(self):

        my_build(self, which_instruments = ['spectrum_analyzer', 'BK4053'])#, 'frequency_comb']) #, 'scope_transfer_cavity'])
        self.sequence_filename = os.path.abspath(__file__)

        return


    ##############################################################
    
    def prepare(self):

        self.configurations = [0]
        
        self.configuration_descriptions = ['Laser on']

        my_prepare(self)
                
        return

    
    ##############################################################
    
    def analyze(self):

        my_analyze(self)
    
        return


    ##############################################################
    
    def switch_configurations(self):

        # define what happens for the two different sets of configurations
        
        # add a note in config to say what happened

        if self.current_configuration == 0:
            # laser on
            pass
            
        else:
            print('Configuration not defined.')
            asd
        

        # Push Davos back into place

        hlp_wait_time = self.relock_wait_time

        set_single_laser(self, 'Davos', self.offset_laser_Davos, do_switch = True, wait_time = hlp_wait_time)
        
        set_single_laser(self, 'Hodor', self.current_abs_setpoint_hodor, do_switch = True, wait_time = hlp_wait_time)

        return


    ##############################################################

    def run(self):

        channel = 2
        self.bk4053.on(channel = channel)
        my_run(self)
        self.bk4053.off(channel = channel)

        return




