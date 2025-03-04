import logging
import tkinter.messagebox
from Drivers.RUDAT_USB import *
import TesterGUI.init_gui as im
from Tests.commFunctions import get_file_debugger


class DigAtt64:
    def __init__(self):
        try:
            self.U1 = USBDAT()
            # get_file_debugger().debug(f"RUDAT digital attenuator is connected")
        except ValueError:
            print(f"Device not found {ValueError}")
            print("RUDAT digital attenuator is disconnected. please connect and press yes.")
            im.logger.log(logging.INFO, "RUDAT digital attenuator is disconnected. please connect and press yes.")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="RUDAT digital attenuator is disconnected. please connect and press yes.")
            # get_file_debugger().debug(f"RUDAT digital attenuator is disconnected. please connect and press yes. ")
            if ans:
                self.__init__()
        sn = self.read_sn()

    def reconnect(self):
        time.sleep(5)
        try:
            self.U1 = USBDAT()
            # get_file_debugger().debug(f"RUDAT digital attenuator is reconnected")
        except:
            # get_file_debugger().debug(f"RUDAT digital attenuator is disconnected. please reconnect and press yes.")
            print("RUDAT digital attenuator is disconnected. please reconnect and press yes.")
            im.logger.log(logging.INFO, "RUDAT digital attenuator is disconnected. please reconnect and press yes.")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="RUDAT digital attenuator is disconnected. please connect and press yes.")
            if ans:
                self.__init__()

    def read_sn(self):
        s1 = self.U1.ReadSN()
        return s1

    def read_model(self):
        s1 = self.U1.Send_SCPI(":MN?")
        return s1

    def set_attenuation(self, atten=12.5):
        try:
            s1 = self.U1.Send_SCPI(f":SETATT:{atten}")
            # get_file_debugger().debug(f":SETATT:{s1}")
        except:
            # get_file_debugger().debug(f"trying to reconnect to digital attenuator ...")
            print("trying to reconnect to digital attenuator ...")
            self.reconnect()
            s1 = self.U1.Send_SCPI(f":SETATT:{atten}")
            # get_file_debugger().debug(f":SETATT1:{s1}")
        return s1

    def get_att(self):
        try:
            s1 = self.U1.Send_SCPI(":ATT?")
            # get_file_debugger().debug(f":ATT?:{s1}")
            return s1
        except usb.core.USBError:
            logging.log(logging.DEBUG, f"usb error, trying again...")
            # get_file_debugger().debug(f"usb error, trying again...")
            print("usb error, trying again...")
            time.sleep(0.5)
            self.get_att()


if __name__ == "__main__":
    myAtt = DigAtt64()
    print(f"sn is: {myAtt.read_sn()}")
    myAtt.set_attenuation(60.0)
    import pdb
    pdb.set_trace()
    # print(f"att value is: {myAtt.get_att()} with type {type(myAtt.get_att())}")
    # print(f"model is: {myAtt.read_model()}")
    # at = random.uniform(10.5, 60)
    # print(f"at: {at}")
    # myAtt.set_attenuation(15)
    # myAtt.get_att()
    # myAtt.reconnect()
    # a=float(myAtt.get_att())
    # print(f"att value is: {a}")
    # print(f"att type is: {type(a)}")
    # print('Done')
