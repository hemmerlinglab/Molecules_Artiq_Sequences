import time

# Commands: (for query)
#   ID?     Gets the switch's ID string
#   CF?     Gets the input/output dimensions
#   EO      Sets the echo option
#   ER?     Gets the system's error state
#       +0      All is well
#       001
#       002
#       003
#   I1 (n)  Sets the output channel (n within range of dimensions)
#   I1?     Gets the current output channel
#   PK      Sets the switch to parking state


############################################################################
# Base Instrument: Fiber Switcher
############################################################################

class Base_Fiber_Switcher():

    def __init__(self, address):
        
        self.address   = address
        self.connected = False

    def connect(self):
        raise NotImplementedError

    def disconnect(self):
        raise NotImplementedError

    def write(self, command):
        raise NotImplementedError

    def query(self, command):
        raise NotImplementedError

    def connection_error(self):
        raise ConnectionError("Not connected")
    
    ##########################################
    # Device specific functions
    ##########################################

    def id(self):                   return self.query('ID?')

    def get_output_channel(self):   return self.query('I1?')
    
    def setchan(self,channel):      self.write('I1 ' + str(channel))
    
    def getchan(self):              return self.query('I1?')

    def close(self):                self.setchan(1)


############################################################################
# Fiber Switcher
############################################################################

class Fiber_Switcher(Base_Fiber_Switcher):
    
    def connect(self, port):
        
        import serial
        
        self.connected = True

        # Serial config
        
        self.query_delay = 0.005
        
        self.bps    = 115200 # bits per second (baud rate)
        self.dbs    = 8 # data bits per baud
        self.sbs    = 1 # stop bits
        self.term   = b'\r' # terminator
        self.port   = port # serial com port for motor
        
        self.instr  = serial.Serial(
                            self.port,
                            baudrate = self.bps,
                            timeout  = 1.0,
                            parity   = serial.PARITY_NONE,
                            stopbits = serial.STOPBITS_ONE,
                            bytesize = serial.EIGHTBITS
                            )

    ################################
    
    def disconnect(self):
        self.instr.close()
        self.connected = False

    ################################
    
    def write(self, command):
        
        self.instr.write(command.encode('ascii') + self.term)
        
        time.sleep(self.query_delay)

    ################################
    
    def query(self, command):
    
        command = str(command)

        self.instr.write(command.encode('ascii') + self.term)
        
        time.sleep(self.query_delay)

        return self.listen()

    ################################
    
    def listen(self):
        
        try:
            ret = self.instr.read(4).decode()
            listening = True
            while listening:
                if '\r\n>' in ret:
                    listening = False
                    return ret.split('\r\n>')[0][-1]
                else:
                    newret = self.ser.read(4).decode()
                    ret = ret + newret
        except:
            print('Issue with recv.')


############################################################################
# Simulated Fiber Switcher
############################################################################

class Fiber_Switcher_Simu(Base_Fiber_Switcher):
    
    def __init__(self, address="sim"):
        super().__init__(address)
        
        self.channel = 1

    def connect(self):
        self.connected = True
        
        print('Simulated fiber switcher connected.')

    def disconnect(self):
        self.connected = False

    def write(self, command):
        
        if not self.connected: self.connection_error()

        if command.startswith("I1 "):
            self.channel = int(command.split()[1])
            print('Fiber switcher (simu) changing channel to {0}'.format(self.channel))

    def query(self, command):
        
        if not self.connected: self.connection_error()

        if command == "ID?":
            return 'Fiber Switcher 1.0 (simu)'
        




