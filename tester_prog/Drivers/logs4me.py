import pathlib
import time
from datetime import datetime
import logging
import os

from TesterGUI.TesterHiSGui import BASE_DIR
from Tests.commFunctions import get_params_path


class MyLog:
    def __init__(self):
        dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
        filename = pathlib.Path(BASE_DIR / get_params_path()['logs4me'])
        try:
            if not pathlib.Path.is_dir(filename.parent):
                filename.parent.mkdir(exist_ok=True)
        except OSError:
            print("Creation of the directory %s failed" % os.path)
        filename = str(filename).replace('{dt}', dt)
        logging.basicConfig(filename=filename, level=logging.DEBUG)


    def write_debug_log(self, msg):
        logging.debug(msg)

    def write_info_log(self, msg):
        logging.info(msg)

    def write_warning(self, msg):
        logging.warning(msg)

if __name__ == "__main__":
    myLog =MyLog()
    myLog.write_debug_log("this is my debug")
    myLog.write_warning("this is my warning")
    myLog.write_info_log("this is my info")


