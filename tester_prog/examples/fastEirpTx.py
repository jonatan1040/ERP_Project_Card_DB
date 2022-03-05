from Drivers.Spectrum_bb60c import *
from Drivers.StepEngineCtrl import *

def fastEirp():
    mybb60csa = bb60c_scpi()
    my_eng = MyStepEngine("azimuth")  # / elevation
    my_eng.check_communication()
    my_eng.set_speed("10")
    ang = "-90"
    my_eng.rotate_absolute(ang)
    time.sleep(1)

    mybb60csa.chPwrSwp()
    mybb60csa.rbw(3 * 1e6)
    ang = "90"
    my_eng.rotate_absolute(ang)
    while float(my_eng.location) < 85:
        time.sleep(0.001)
        print(mybb60csa.read_chpwr())
        my_eng.get_location()
    mybb60csa.close_device()
    my_eng.close_engine()

    print('\nDone')