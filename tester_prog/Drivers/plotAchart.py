import pathlib
import matplotlib.pyplot as plt
from pylab import show, arange, sin, plot, pi, savefig
import time
import os
import pdb
from datetime import datetime
import numpy as np


class pltAchart():
    # formats of diffrent date and time to determine the Excel file name:
    my_date = datetime.now().date()
    t = time.localtime()
    test_time = time.strftime("%H_%M_%S", t)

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

    def saveTheChart(self, pltName):
        from Tests.commFunctions import get_params_file, get_base_dir,get_serial_number
        self.setSerialno(get_serial_number())

        # if main unit directory doesn't exist
        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['plotAchart'])
        filename = str(filename).replace('{sn}', self.serNo)
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.mkdir(exist_ok=True,parents=True)
        current_time = time.strftime("%H_%M_%S", time.localtime())

        self._NewFileName = f'{filename}/SN_{self.serNo}_plot_{pltName}_test_{self.my_date}__{self.test_time}__{current_time}.jpeg'
        savefig(self._NewFileName)
        # pdb.set_trace()

    def saveTheChart_for_eirp_bandwidth_only(self, pltName,data_array,xyAxis,maxima_indices,first_min_before,first_min_after,closest_before_index,closest_before_value,closest_after_index,closest_after_value):
        # Plotting
        plt.plot(xyAxis, data_array, label='Data')

        # Plot local maxima
        plt.plot(np.array(xyAxis)[maxima_indices], data_array[maxima_indices], 'ro', label='Local Maxima')

        # Plot first local minimum before max point
        # if first_min_before is not None:
        #     plt.plot(xyAxis[first_min_before], data_array[first_min_before], 'go',
        #              label='First Local Minimum Before Max')

        # Plot first local minimum after max point
        # if first_min_after is not None:
        #     plt.plot(xyAxis[first_min_after], data_array[first_min_after], 'bo', label='First Local Minimum After Max')

        # Plot closest value to (max point - 3) before max point
        if closest_before_index is not None:
            plt.plot(xyAxis[closest_before_index], closest_before_value, 'mo', label='Closest to (Max - 3) Before Max')

        # Plot closest value to (max point - 3) after max point
        if closest_after_index is not None:
            plt.plot(xyAxis[closest_after_index], closest_after_value, 'co', label='Closest to (Max - 3) After Max')

        plt.legend()
        plt.xlabel('Engine degree')
        plt.ylabel('Pout')
        plt.title('Local Minima, Maxima, and bandwidth')

        from Tests.commFunctions import get_params_file, get_base_dir,get_serial_number
        self.setSerialno(get_serial_number())

        # if main unit directory doesn't exist
        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['plotAchart'])
        filename = str(filename).replace('{sn}', self.serNo)
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.mkdir(exist_ok=True,parents=True)
        current_time = time.strftime("%H_%M_%S", time.localtime())

        self._NewFileName = f'{filename}/SN_{self.serNo}_plot_{pltName}_test_{self.my_date}__{self.test_time}__{current_time}.jpeg'
        savefig(self._NewFileName)

    def saveTheChart_for_eirp_sidelobes_only(self, pltName,data_array,xyAxis,maxima_indices,first_min_before,first_min_after,first_max_before,first_max_after,
                                             closest_before_index,closest_before_value,closest_after_index,closest_after_value):
        # Plotting
        plt.plot(xyAxis, data_array, label='Data')

        # Plot local maxima
        plt.plot(np.array(xyAxis)[maxima_indices], data_array[maxima_indices], 'ro', label='Local Maxima')

        # Plot first local minimum before max point
        # if first_min_before is not None:
        #     plt.plot(xyAxis[first_min_before], data_array[first_min_before], 'go',
        #              label='First Local Minimum Before Max')

        # Plot first local minimum after max point
        # if first_min_after is not None:
        #     plt.plot(xyAxis[first_min_after], data_array[first_min_after], 'bo', label='First Local Minimum After Max')

        # Plot first local maximum before max point
        if first_max_before is not None:
            plt.plot(xyAxis[first_max_before], data_array[first_max_before], 'yo',
                     label='First Local Maximum Before Max')

        # Plot first local maximum after max point
        if first_max_after is not None:
            plt.plot(xyAxis[first_max_after], data_array[first_max_after], 'co', label='First Local Maximum After Max')

        # Plot closest value to (max point - 3) before max point
        # if closest_before_index is not None:
        #     plt.plot(xyAxis[closest_before_index], closest_before_value, 'mo', label='Closest to (Max - 3) Before Max')

        # Plot closest value to (max point - 3) after max point
        # if closest_after_index is not None:
        #     plt.plot(xyAxis[closest_after_index], closest_after_value, 'co', label='Closest to (Max - 3) After Max')

        plt.legend()
        plt.xlabel('Engine degree')
        plt.ylabel('Pout')
        plt.title('Local Minima, Maxima, and sidelobes')

        from Tests.commFunctions import get_params_file, get_base_dir, get_serial_number
        self.setSerialno(get_serial_number())

        # if main unit directory doesn't exist
        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['plotAchart'])
        filename = str(filename).replace('{sn}', self.serNo)
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.mkdir(exist_ok=True, parents=True)
        current_time = time.strftime("%H_%M_%S", time.localtime())

        self._NewFileName = f'{filename}/SN_{self.serNo}_plot_{pltName}_test_{self.my_date}__{self.test_time}__{current_time}.jpeg'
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

