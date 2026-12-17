from artiq.experiment import *

import numpy as np

from my_instrument_functions    import *
from scan_functions             import get_scannable_parameters


#######################################################################################################

def my_build(self, which_instruments = [], raster_scan = False):

    #################################
    # Load all instruments
    #################################

    self.which_instruments = which_instruments
    load_instruments(self)

    #################################
    # Load all variables
    #################################

    load_variables(self)

    #################################
    # Load all attributes
    #################################

    load_attributes(self)

    #################################
    # Load all parameters
    #################################

    load_parameters(self, raster_scan = raster_scan)

    return


#######################################################################################################

def my_setattr(self, arg, val, scannable = True, group = None):

    # define the attribute
    self.setattr_argument(arg, val, group = group)

    # add each attribute to the config array of dictionaries
    if hasattr(val, 'unit'):
        
        exec("self.config_dict.append({'par' : arg, 'val' : self." + arg + ", 'unit' : '" + str(val.unit) + "', 'scannable' : " + str(scannable) + "})")

    else:
        
        exec("self.config_dict.append({'par' : arg, 'val' : self." + arg + ", 'scannable' : " + str(scannable) + "})")

    self.config_dict_no[arg] = len(self.config_dict) - 1

    return

#######################################################################################################

def load_variables(self):
 
    ###########################################################
    # Base parameters all sequences have in common
    ###########################################################

    self.config_dict            = []
    self.config_dict_no         = {}
    self.wavemeter_frequencies  = []
    self.EOM_frequency          = 0.0
    self.comb_frep              = None
    self.beat_node_fft          = None
    self.transfer_lock_trace    = None

    return


#######################################################################################################

def load_attributes(self):

    self.setattr_device('core') # Core Artiq Device (required)

    # load TTLs
    self.setattr_device('ttl3') # trigger in, sync to pulse tube
    self.setattr_device('ttl4') # flash-lamp
    self.setattr_device('ttl6') # q-switch
    self.setattr_device('ttl5') # uv ccd trigger
    self.setattr_device('ttl8') # slowing shutter
    self.setattr_device('ttl9') # experimental start
    self.setattr_device('ttl7') # uniblitz shutter control
    self.setattr_device('ttl10')
    
    self.setattr_device('ttl11') # cavity scan
    
    self.setattr_device('ttl13') # relay 

    # load sampler
    self.setattr_device('sampler0') # adc voltage sampler
    self.setattr_device('sampler1') # adc voltage sampler
    self.setattr_device('scheduler') # scheduler used
    
    # load dc out
    self.setattr_device('zotino0') # for analog output voltages

    # load dds
    self.dds = self.get_device("urukul0_ch0")   # for DDS ch0

    return


#######################################################################################################

def load_parameters_sequence_settings(self):

    _group = "Sequence settings"

    # number of time steps
    my_setattr(self, 'scope_count',     NumberValue(default=400,unit='reads per shot',scale=1,ndecimals=0,step=1), group = _group)

    my_setattr(self, 'time_step_size',  NumberValue(default=100,unit='us',scale=1,ndecimals=0,step=1), group = _group)
    
    my_setattr(self, 'incell_ch0_int_min', NumberValue(default=6,unit='ms',scale=1,ndecimals=1,step=0.1), group = _group)
    my_setattr(self, 'incell_ch0_int_max', NumberValue(default=7,unit='ms',scale=1,ndecimals=1,step=0.1), group = _group)
    
    my_setattr(self, 'pmt_ch2_int_min',    NumberValue(default=5.5,unit='ms',scale=1,ndecimals=1,step=0.1), group = _group)
    my_setattr(self, 'pmt_ch2_int_max',    NumberValue(default=7,unit='ms',scale=1,ndecimals=1,step=0.1), group = _group)

    my_setattr(self, 'pmt_ch6_int_min',    NumberValue(default=5.5,unit='ms',scale=1,ndecimals=1,step=0.1), group = _group)
    my_setattr(self, 'pmt_ch6_int_max',    NumberValue(default=7,unit='ms',scale=1,ndecimals=1,step=0.1), group = _group)

    my_setattr(self, 'relock_wait_time',    NumberValue(default=100,unit='ms',scale=1,ndecimals=1,step=1), group = _group)
    my_setattr(self, 'lock_wait_time',      NumberValue(default=100,unit='ms',scale=1,ndecimals=1,step=1), group = _group)
    my_setattr(self, 'relock_laser_steps',  NumberValue(default=3000,unit='',scale=1,ndecimals=0,step=1), group = _group)

    return

#######################################################################################################

def load_parameters_booleans(self):

    ####################################################################
    # Booleans
    ####################################################################
    
    _group_booleans = "Switches"
    my_setattr(self, 'yag_on',              BooleanValue(default=False), group = _group_booleans)
    my_setattr(self, 'yag_check',           BooleanValue(default=True), group = _group_booleans)
    my_setattr(self, 'blue_check',          BooleanValue(default=True), group = _group_booleans)
    my_setattr(self, 'uniblitz_on',         BooleanValue(default=False), group = _group_booleans)
    my_setattr(self, 'wavemeter_lock_check',BooleanValue(default=False), group = _group_booleans)
    
    my_setattr(self, 'randomize_scan',           BooleanValue(default=False), group = _group_booleans)
    
    return

def load_parameters_yag_and_helium(self):

    _group = "Yag and Helium flow"
    my_setattr(self, 'yag_fire_time',     NumberValue(default=30,unit='ms',scale=1,ndecimals=0,step=1), group = _group)
    my_setattr(self, 'sampler_delay_time',NumberValue(default=25,unit='ms',scale=1,ndecimals=0,step=1), group = _group)

    my_setattr(self, 'repetition_time',NumberValue(default=0.5,unit='s',scale=1,ndecimals=1,step=0.1), group = _group)
    my_setattr(self, 'yag_power',      NumberValue(default=13,unit='',scale=1,ndecimals=1,step=0.1), group = _group)
    my_setattr(self, 'he_flow',        NumberValue(default=0,unit='sccm',scale=1,ndecimals=1,step=0.1), group = _group)
    my_setattr(self, 'he_flow_wait',   NumberValue(default=2,unit='s',scale=1,ndecimals=1,step=0.1), group = _group)

    return

def load_parameters_misc(self):

    _group = "Misc"

    # High voltage
    my_setattr(self, 'plate_voltage',       NumberValue(default=0,unit='V',type='int',scale=1,ndecimals=0,step=1,min=0,max=30.0e3), group = _group)

    return

def load_parameters_slowing_laser(self):
    
    ####################################################################
    # Slowing laser
    ####################################################################

    _group = "Slowing laser"

    # BK4053 parameters
    my_setattr(self, 'slowing_laser_on',          BooleanValue(default=False), group = _group)
    my_setattr(self, 'slowing_laser_start_time',  NumberValue(default=1.0,unit='ms',min=0.001,scale=1,ndecimals=3,step=0.1), group = _group)
    my_setattr(self, 'slowing_laser_duration',    NumberValue(default=1.0,unit='ms',min=0.001,scale=1,ndecimals=3,step=0.1), group = _group)
   
    my_setattr(self, 'dds_attenuation', NumberValue(default =   10.0,unit='dB', min=0.0, max=31.5, scale=1,ndecimals=1,step=1), group = _group)
    my_setattr(self, 'dds_amplitude_dBm', NumberValue(default = -100.0, unit='', min = -100.0, max = 11.0, scale=1,ndecimals=3,step=1), group = _group)
    
    my_setattr(self, 'slowing_vel_high', NumberValue(default = 100.0, unit='m/s', min = 0.0, max = 1000.0, scale=1,ndecimals=3,step=1), group = _group)
    my_setattr(self, 'slowing_vel_low', NumberValue(default =   0.0, unit='m/s', min = 0.0, max = 1000.0, scale=1,ndecimals=3,step=1), group = _group)
    
    my_setattr(self, 'velocity', NumberValue(default =   0.0, unit='m/s', min = 0.0, max = 1000.0, scale=1,ndecimals=3,step=1), group = _group)
    
    my_setattr(self, 'bk4053_dc_voltage_level', NumberValue(default = 0.0, unit='V', min = 0.0, max = 1.0, scale=1, ndecimals=3,step=1), group = _group)

    return

def load_parameters_lasers(self):
 
    ####################################################################
    # Laser and Microwave Frequencies
    ####################################################################

    _group = "Laser offsets"

    my_setattr(self, 'offset_laser_Davos',      NumberValue(default=371.778571,unit='THz',scale=1,ndecimals=6,step=.000001), group = _group)
    my_setattr(self, 'offset_laser_Hodor',      NumberValue(default=393.654034,unit='THz',scale=1,ndecimals=6,step=.000001), group = _group)
    my_setattr(self, 'offset_laser_Daenerys',   NumberValue(default=286.860000,unit='THz',scale=1,ndecimals=6,step=.000001), group = _group)

    return

def load_parameters_scanning(self):

    _group = "Scanning parameters"

    # get all parameters
    #list_of_parameters = [x['par'] for x in self.config_dict if x['scannable']]
    list_of_parameters = get_scannable_parameters()

    my_setattr(self, 'min_scan_value', NumberValue(default=100,unit='',scale=1,ndecimals=3,step=.001), group = _group)
    my_setattr(self, 'max_scan_value', NumberValue(default=200,unit='',scale=1,ndecimals=3,step=.001), group = _group)

    # general scanning parameter 
    my_setattr(self, 'scanning_parameter', EnumerationValue(list_of_parameters, default = list_of_parameters[0]), group = _group)    

    # number of scan points
    my_setattr(self, 'setpoint_count', NumberValue(default=3,unit='steps to scan',scale=1,ndecimals=0,step=1,min=1), group = _group)

    # number of averages
    my_setattr(self, 'no_of_averages',  NumberValue(default=1,unit='averages',scale=1,ndecimals=0,step=1), group = _group)

    return

#######################################################################################################

def load_parameters(self, raster_scan = False):

    load_parameters_sequence_settings(self)

    load_parameters_misc(self)

    load_parameters_yag_and_helium(self)

    load_parameters_booleans(self)

    load_parameters_slowing_laser(self)

    load_parameters_lasers(self)

    ##############################
    # General Scanning Parameter
    ##############################
    
    if not raster_scan:

        load_parameters_scanning(self)

    else:        

        my_setattr(self, 'min_scan_value', NumberValue(default=1,unit='',scale=1,ndecimals=3,step=.001))
        my_setattr(self, 'max_scan_value', NumberValue(default=2,unit='',scale=1,ndecimals=3,step=.001))

        my_setattr(self, 'scanning_parameter', EnumerationValue(['dummy'], default = 'dummy'))

        # x
        my_setattr(self, 'min_x',NumberValue(default=3.5,unit='',scale=1,ndecimals=3,step=0.001))
        my_setattr(self, 'max_x',NumberValue(default=4.6,unit='',scale=1,ndecimals=3,step=0.001))
        my_setattr(self, 'steps_x',NumberValue(default=3,unit='',scale=1,ndecimals=0,step=1))
        
        # y
        my_setattr(self, 'min_y',NumberValue(default=3.25,unit='',scale=1,ndecimals=3,step=0.001))
        my_setattr(self, 'max_y',NumberValue(default=5.50,unit='',scale=1,ndecimals=3,step=0.001))
        my_setattr(self, 'steps_y',NumberValue(default=3,unit='',scale=1,ndecimals=0,step=1))
        
        my_setattr(self, 'setpoint_count', NumberValue(default=2,unit='steps to scan',scale=1,ndecimals=0,step=1, min = 1))


        # number of averages
        my_setattr(self, 'no_of_averages',  NumberValue(default=1,unit='averages',scale=1,ndecimals=0,step=1))

    return


