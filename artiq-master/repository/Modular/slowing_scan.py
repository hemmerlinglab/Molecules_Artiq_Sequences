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
from my_run_functions     import my_run_slowing_Siglent, my_run_slowing_DDS

from base_dds_sequences   import dds_on, dds_off

from my_build_functions   import my_setattr
from my_instrument_functions import set_single_laser


###################################################################################
# Experiment
###################################################################################

class Slowing_Scan(EnvExperiment):


    ##############################################################

    def build(self):

        my_build(self, which_instruments = ['BK4053', 'siglent_awg'])#, 'frequency_comb']) #, 'scope_transfer_cavity'])
        #my_build(self, which_instruments = ['frequency_comb'])
        self.sequence_filename = os.path.abspath(__file__)

        return


    ##############################################################
    
    def prepare(self):

        self.configurations = [0, 1]
        
        self.configuration_descriptions = ['Slowing on', 'Slowing off']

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
            # slowing laser on
            # dds_on(self)
            self.bk4053.on(channel = 1) # AOM pulsed on
            self.awg.on(channel = 2) # AOM always on

        elif self.current_configuration == 1:
            # slowing laser off
            # dds_off(self)
            self.bk4053.off(channel = 1) # AOM always off
            self.awg.off(channel = 2) # AOM always off
            hlp_wait_time = self.relock_wait_time

            set_single_laser(self, 'Davos', self.offset_laser_Davos, do_switch = True, wait_time = hlp_wait_time)
        
            set_single_laser(self, 'Hodor', self.current_abs_setpoint_hodor, do_switch = True, wait_time = hlp_wait_time)

            

        else:
            print('Configuration not defined.')
            asd
            
        
         

        return


    ##############################################################

    def run(self):

        # my_run_slowing_DDS(self)
        my_run_slowing_Siglent(self)

        return




