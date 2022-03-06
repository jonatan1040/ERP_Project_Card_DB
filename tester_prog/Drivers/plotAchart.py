import pathlib

import numpy as np
import matplotlib.pyplot as plt
from pylab import show, arange, sin, plot, pi, savefig
import time
import json
import os
from datetime import datetime



class pltAchart():
    # formats of diffrent date and time to determine the Excel file name:
    # my_date = datetime.now().date()
    # t = time.localtime()
    # current_time = time.strftime("%H_%M_%S", t)

    def plotChart(self, xVals, yVals):
        self.x_vals = xVals
        self.y_vals = yVals
        plot(self.x_vals, self.y_vals)

    def plotChartWithP(self, xVals, yVals, point=10):
        self.x_vals = xVals
        self.y_vals = yVals
        plot(self.x_vals, self.y_vals, '-go', markevery=[point])

    def setSerialno(self, serN):
        self.serNo = serN

    def saveTheChart(self, pltName, parameters_file_path):
        from TesterGUI.TesterHiSGui import BASE_DIR
        from Tests.commFunctions import get_params_path
        from Tests.commFunctions import get_params_file

        self.parameters = get_params_file()
        self.setSerialno(self.parameters["cells"][0]["general_parameters"]["unit_serial_number"])

        # if main unit directory doesn't exist
        dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
        filename = pathlib.Path(BASE_DIR / get_params_path()['plotAchart'])
        filename.parent.mkdir(exist_ok=True)
        filename = str(filename).replace('{sn}', self.serNo)
        filename = str(filename).replace('{dt}', dt)

        unitPath = filename
        self.mkDir(unitPath)
        snPlotPath = pathlib.Path(filename/'plots')
        self.mkDir(snPlotPath)

        self._NewFileName = f'{snPlotPath}/SN_{self.serNo}_plot_{pltName}_test_{self.my_date}_{self.current_time}.jpeg'
        savefig(self._NewFileName)

    def refreshPlot(self):
        plt.cla()
        plt.clf()

    def showChart(self):
        show()

    def mkDir(self, dirpath):
        try:
            os.mkdir(dirpath)
        except FileNotFoundError:
            print(f"FileNotFoundError ! Directory {dirpath} couldn't be created !")
        except OSError:
            print("OSError. Directory %s already exist" % dirpath)
        else:
            print("Successfully created the directory %s " % dirpath)


if __name__ == "__main__":
    t = arange(0.0, 2.0, 0.01)
    s = sin(2 * pi * t)
    pltC = pltAchart()
    pltC.plotChart(t, s)
    pltC.saveTheChart("ex1")
    pltC.showChart()

    # pltC.refreshPlot()
    # x = np.arange(0, 20, 0.1)
    # y = 30 * np.sin(x)
    # pltC.plotChart(x, y)
    # pltC.saveTheChart("ex2")
    # pltC.showChart()
    print("Done !")

