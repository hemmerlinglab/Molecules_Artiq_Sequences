import struct
import numpy as np

def int_to_two_byte_small_endian(n):

    return struct.pack('<h', n)
   

def send_binary_awg_data(data, channel, duration, wave_name):

    ###################################################
    # convert data to binary and send to AWG
    ###################################################

    # numpify and normalize data to 2**15

    print(data)
    
    data   = 32767 * data/np.max(np.abs(data))

    print(data)
    print([int(n) for n in data])

    b_data = [int_to_two_byte_small_endian(int(num)) for num in data]

    print(b_data)

    final_byte_data = b''.join(b_data) + b'\n'
    
    print(final_byte_data)

    print()

    freq = 1.0/duration

    cmd = 'C{0}:WVDT WVNM,{1},AMPL,0.64,OFST,0.0,FREQ,{2},WAVEDATA,'.format(
            channel,
            wave_name,
            freq
            )

    cmd = bytes(cmd, 'utf-8') + final_byte_data


    return cmd


send_binary_awg_data(np.array([281.2311887832064, 256.41923429300156874]), 1, 2, 'blah')

print(struct.pack('<h', +1))
print(struct.pack('<h', -1))
print(struct.pack('<h', 32767))
print(struct.pack('<h', -32767))

print(struct.pack('<h', 32767))
print(struct.pack('<h', -32767))


