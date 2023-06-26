from Drivers.DigAtt64bit import DigAtt64
from Drivers.ExcelCtrl import *
from Drivers.Terminal.ReadEth import *
from Drivers.plotAchart import *
import Drivers.testerCardDriver as tstC


class allInitDefinitions():
    log = logging.getLogger('start_receiving')
    iCD = Drivers.Terminal.iCDs

    # Excel
    me = MyExcel()

    # tester card
    mytestercard = tstC.TestCard()

    # Digital attenuator
    myAtt = DigAtt64()
    # plot
    pltC = pltAchart()

    # db
    from bb_series.examples.python.bb60c import bb60c_scpi2
    bb60c = bb60c_scpi2()

