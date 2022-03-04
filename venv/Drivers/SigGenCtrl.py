import tkinter

import pyvisa
import time
import json




class MySignalGenerator():
    def __init__(self, TestType="tx"):
        from Tests.commFunctions import get_params_file
        self.parameters = get_params_file()
        tx_sigG_ip = self.parameters["cells"][0]["general_parameters"]["tx_sigG_ip"] # 192.168.1.111
        rx_sigG_ip = self.parameters["cells"][0]["general_parameters"]["rx_sigG_ip"] # 192.168.1.112

        self.isOpen = False
        self.rm = pyvisa.ResourceManager(r'C:\WINDOWS\system32\visa64.dll')
        if TestType == "tx":
            self.inst = 'TCPIP0::' + tx_sigG_ip + '::inst0::INSTR'
            # print(f"tx_sigG_ip is {tx_sigG_ip}")
        if TestType == "rx":
            self.inst = 'TCPIP0::' + rx_sigG_ip + '::inst0::INSTR'
            # print(f"rx_sigG_ip is {rx_sigG_ip}")
        try:
            self.N5183B = self.rm.open_resource(self.inst)
            self.isOpen = True
        except:
            print("Signal Generator was off, please turn it on.")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="turn tx signal generator on... and press Retry")
            if ans:
                self.N5183B = self.rm.open_resource(self.inst)
            else:
                self.__init__(TestType)

    def changeFreq(self, newFreq = 1.0):
        self.N5183B.write('SOURce:FREQuency:CW %G GHz' % (newFreq))

    def changeAmp(self, newAmp = 0.0):
        self.N5183B.write(':SOURce:POWer:LEVel:IMMediate:AMPLitude %G' % (newAmp))

    def turnRfOn(self):
        self.N5183B.write(':OUTPut:STATe %d' % (1))

    def turnRFOff(self):
        self.N5183B.write(':OUTPut:STATe %d' % (0))

    def turnModOff(self):
        self.N5183B.write(':OUTPut:MODulation:STATe %d' % (0))

    def closeConnection(self):
        try:
            if self.isOpen:
                self.turnRFOff()
                self.N5183B.close()
                self.rm.close()
            else:
                print("resource was already closed...")
        except:
            print("exception in signal close connection")


if __name__ == "__main__":
    mySig = MySignalGenerator()
    mySig.changeFreq()
    mySig.changeAmp()
    mySig.turnRfOn()
    mySig.turnModOff()
    time.sleep(2)
    mySig.turnRFOff()
    mySig.closeConnection()

    print ('Done')

