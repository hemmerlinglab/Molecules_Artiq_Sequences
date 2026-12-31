import serial
import numpy as np



############################################################################
# Base Instrument: Arduino
############################################################################

def Base_Arduino():
    
    def __init__(self, com_port, zero_init_output = False):
        
        self.com_port  = com_port
        self.connected = False

    def connect(self):
        raise NotImplementedError

    def disconnect(self):
        raise NotImplementedError

    ##########################################
    # Device specific functions
    ##########################################

    def send_arduino_control(self, value, channel, max_output = 4095.0):

        self.write_voltage(channel, value, max_output = max_output)
        
        return


###################################################################
# Arduino Control Functions
###################################################################

class My_Arduino(Base_Arduino):

    def connect(self, port):
    
        ser_connections = {}
        for port in com_ports.keys():

            serial_port = com_ports[port] 

            baud_rate = 115200 

            try:
                self.instr = serial.Serial(serial_port, baud_rate, 
                                    bytesize=serial.SEVENBITS, 
                                    parity=serial.PARITY_ODD, 
                                    stopbits=serial.STOPBITS_ONE, 
                                    timeout=1)
            except:
                try:
                    self.instr.close()
                except:
                    print ("Serial port already closed" )
                self.instr = serial.Serial(serial_port, baud_rate, 
                                    bytesize=serial.SEVENBITS, 
                                    parity=serial.PARITY_ODD, 
                                    stopbits=serial.STOPBITS_ONE, 
                                    timeout=1)
        
            if zero_init_output:
                self.write_voltage(1, 0.0)
                self.write_voltage(2, 0.0)
        
            ser_connections[port] = ser

        self.connected = True
 
    def disconnect(self):
        self.instr.close()
        self.connected = False

    def write_voltage(self, channel, value, max_output = 4095.0):
        
        mystr = '{:05d}'.format(int(max_output/20.0 * value + max_output/2.0)*10 + channel).encode('utf-8')
    
        self.instr.write(mystr) # converts from unicode to bytes        

        return


