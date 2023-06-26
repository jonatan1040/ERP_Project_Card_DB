from Drivers.DigAtt64bit import DigAtt64
from Drivers.ExcelCtrl import *
from Drivers.Terminal.ReadEth import *
from Drivers.plotAchart import *


class allInitDefinitions():
    log = logging.getLogger('start_receiving')
    iCD = Drivers.Terminal.iCDs

    # Excel
    me = MyExcel()

    # Digital attenuator
    myAtt = DigAtt64()
    # plot
    pltC = pltAchart()