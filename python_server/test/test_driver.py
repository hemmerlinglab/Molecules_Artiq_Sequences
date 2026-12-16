import os
import select
import time

import pyvisa


class SDG6052X:

    def __init__(self, visa_address = "USB0::62700::4353::SDG6XFCQA00884::0::INSTR"):

        self.rm = pyvisa.ResourceManager("@py")
        self.inst = self.rm.open_resource(visa_address)

        self.inst.timeout = 5000
        self.inst.write_termination = '\n'
        self.inst.read_termination = '\n'

        print("Connected:", self.inst.query("*IDN?"))

    def set_sine(self, channel, frequency, amplitude, offset=0):

        command = (
            f"C{channel}:BSWV "
            f"WVTP,SINE,"
            f"FRQ,{frequency},"
            f"AMP,{amplitude},"
            f"OFST,{offset}"
        )

        self.inst.write(command)

    def output_on(self, channel):

        self.inst.write(f"C{channel}:OUTP ON")

    def output_off(self, channel):

        self.inst.write(f"C{channel}:OUTP OFF")

    def get_waveform(self, channel):

        return self.inst.query(f"C{channel}:BSWV?")

    def close(self):

        self.inst.close()
        self.rm.close()


class SDG6052X_TCP:

    def __init__(self, visa_address = "TCPIP::192.168.42.87::INSTR"):

        self.rm = pyvisa.ResourceManager("@py")
        self.inst = self.rm.open_resource(visa_address)

        self.inst.timeout = 5000
        self.inst.write_termination = '\n'
        self.inst.read_termination = '\n'

        print("Connected:", self.inst.query("*IDN?"))

    def set_sine(self, channel, frequency, amplitude, offset=0):

        command = (
            f"C{channel}:BSWV "
            f"WVTP,SINE,"
            f"FRQ,{frequency},"
            f"AMP,{amplitude},"
            f"OFST,{offset}"
        )

        self.inst.write(command)

    def output_on(self, channel):

        self.inst.write(f"C{channel}:OUTP ON")

    def output_off(self, channel):

        self.inst.write(f"C{channel}:OUTP OFF")

    def get_waveform(self, channel):

        return self.inst.query(f"C{channel}:BSWV?")

    def close(self):

        self.inst.close()
        self.rm.close()


# Example usage

sdg = SDG6052X_TCP()

sdg.set_sine(
    channel=1,
    frequency=10000,
    amplitude=2,
    offset=0
)

sdg.output_on(1)

print(sdg.get_waveform(1))

sdg.output_off(1)

sdg.close()


asd

sdg = SDG6052X()

sdg.set_sine(
    channel=1,
    frequency=10000,
    amplitude=2,
    offset=0
)

sdg.output_on(1)

print(sdg.get_waveform(1))

sdg.output_off(1)

sdg.close()

