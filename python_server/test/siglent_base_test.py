import sys
import numpy as np

sys.path.append("/home/molecules/software/Molecules_Artiq_Sequences/python_server")

from SDG_6052X import SDG_6052X


awg = SDG_6052X()

awg.on(channel = 2)
awg.off(channel = 2)

awg.start_awg(2)
awg.close()


